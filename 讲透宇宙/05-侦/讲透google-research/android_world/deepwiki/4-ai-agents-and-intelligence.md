<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 4 AI Agents and Intelligence · fetched 2026-11-24 -->

# AI Agents and Intelligence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/agents/base_agent.py](android_world/agents/base_agent.py)
- [android_world/agents/infer.py](android_world/agents/infer.py)
- [android_world/agents/infer_test.py](android_world/agents/infer_test.py)
- [android_world/agents/m3a.py](android_world/agents/m3a.py)
- [android_world/agents/m3a_utils.py](android_world/agents/m3a_utils.py)
- [android_world/agents/random_agent.py](android_world/agents/random_agent.py)
- [android_world/agents/random_agent_test.py](android_world/agents/random_agent_test.py)
- [android_world/agents/t3a.py](android_world/agents/t3a.py)

</details>



This document covers the autonomous agent system in AndroidWorld that enables AI models to interact with Android devices through natural language goals. The system provides a flexible framework for building agents that can perceive device state, reason about actions, and execute tasks step-by-step.

For information about the environment interface that agents interact with, see [Environment and Device Control](#2.2). For details on the JSON action system that agents use to control devices, see [JSON Actions and Actuation System](#3.2). For guidance on creating custom agents, see [Creating Custom Agents](#4.3).

## Agent Architecture Overview

The AndroidWorld agent system is built around a flexible base class architecture that supports different types of AI agents with varying capabilities and modalities.

```mermaid
classDiagram
    class EnvironmentInteractingAgent {
        <<abstract>>
        +env: AsyncEnv
        +name: str
        +transition_pause: float
        +step(goal: str) AgentInteractionResult*
        +reset(go_home: bool)
        +get_post_transition_state() State
    }
    
    class AgentInteractionResult {
        +done: bool
        +data: dict[str, Any]
    }
    
    class M3A {
        +llm: MultimodalLlmWrapper
        +history: list[dict]
        +additional_guidelines: list[str]
        +step(goal: str) AgentInteractionResult
        +set_task_guidelines(guidelines: list[str])
    }
    
    class T3A {
        +llm: LlmWrapper
        +history: list[dict]
        +additional_guidelines: list[str]
        +step(goal: str) AgentInteractionResult
        +set_task_guidelines(guidelines: list[str])
    }
    
    class RandomAgent {
        +verbose: bool
        +step(goal: str) AgentInteractionResult
    }
    
    EnvironmentInteractingAgent <|-- M3A
    EnvironmentInteractingAgent <|-- T3A
    EnvironmentInteractingAgent <|-- RandomAgent
    EnvironmentInteractingAgent --> AgentInteractionResult
```

**Sources:** [android_world/agents/base_agent.py:40-136](), [android_world/agents/m3a.py:334-609](), [android_world/agents/t3a.py:272-487](), [android_world/agents/random_agent.py:79-114]()

The base `EnvironmentInteractingAgent` class defines the core interface that all agents must implement. Each agent has a `step()` method that receives a natural language goal and returns an `AgentInteractionResult` indicating whether the session is complete and providing data about the interaction.

| Agent Type | Modality | LLM Requirement | Primary Use Case |
|------------|----------|-----------------|------------------|
| M3A | Multimodal | Vision + Text | Full autonomous operation with visual understanding |
| T3A | Text-only | Text-only | Operation with accessibility descriptions |
| RandomAgent | None | None | Testing and baseline comparisons |

## LLM Integration Architecture

The system abstracts LLM interactions through wrapper interfaces that support both text-only and multimodal language models.

```mermaid
graph TB
    subgraph "LLM Wrapper Interface"
        LlmWrapper["LlmWrapper (Abstract)"]
        MultimodalLlmWrapper["MultimodalLlmWrapper (Abstract)"]
    end
    
    subgraph "Concrete Implementations"
        GeminiGcpWrapper["GeminiGcpWrapper"]
        Gpt4Wrapper["Gpt4Wrapper"]
    end
    
    subgraph "Agent Integration"
        M3A["M3A Agent"]
        T3A["T3A Agent"]
    end
    
    subgraph "External Services"
        GeminiAPI["Gemini API (GCP_API_KEY)"]
        OpenAIAPI["OpenAI API (OPENAI_API_KEY)"]
    end
    
    LlmWrapper --> GeminiGcpWrapper
    LlmWrapper --> Gpt4Wrapper
    MultimodalLlmWrapper --> GeminiGcpWrapper
    MultimodalLlmWrapper --> Gpt4Wrapper
    
    M3A --> MultimodalLlmWrapper
    T3A --> LlmWrapper
    
    GeminiGcpWrapper --> GeminiAPI
    Gpt4Wrapper --> OpenAIAPI
```

**Sources:** [android_world/agents/infer.py:52-342](), [android_world/agents/m3a.py:340-341](), [android_world/agents/t3a.py:278]()

### LLM Wrapper Classes

The `LlmWrapper` abstract class [android_world/agents/infer.py:52-68]() defines the interface for text-only LLMs with a `predict()` method that returns a tuple of `(text_output, is_safe, raw_response)`. The `MultimodalLlmWrapper` [android_world/agents/infer.py:70-86]() extends this with a `predict_mm()` method that accepts both text prompts and image arrays.

Both `GeminiGcpWrapper` [android_world/agents/infer.py:104-242]() and `Gpt4Wrapper` [android_world/agents/infer.py:244-342]() implement both interfaces, supporting retry logic, safety filtering, and error handling. The wrappers handle API key management through environment variables (`GCP_API_KEY` and `OPENAI_API_KEY`).

## M3A: Multimodal Autonomous Agent

The M3A (Multimodal Autonomous Agent for Android) represents the flagship agent implementation that uses vision-language models to interact with Android devices through visual understanding.

### Action Selection and Execution Flow

```mermaid
flowchart TD
    A["step(goal: str)"] --> B["get_post_transition_state()"]
    B --> C["Generate UI Element Descriptions"]
    C --> D["Create Screenshot with SOM Marks"]
    D --> E["Build Action Selection Prompt"]
    E --> F["llm.predict_mm(prompt, [screenshot, marked_screenshot])"]
    F --> G["parse_reason_action_output()"]
    G --> H{"Valid Action?"}
    H -->|No| I["Return Error in AgentInteractionResult"]
    H -->|Yes| J["Convert to JSONAction"]
    J --> K{"Status Action?"}
    K -->|Yes| L["Return Done=True"]
    K -->|No| M["env.execute_action()"]
    M --> N["Wait and Get New State"]
    N --> O["Generate Summary Prompt"]
    O --> P["llm.predict_mm(summary_prompt, [before, after])"]
    P --> Q["Add to History"]
    Q --> R["Return AgentInteractionResult"]
```

**Sources:** [android_world/agents/m3a.py:368-609](), [android_world/agents/m3a_utils.py:253-279]()

### Prompt Engineering System

M3A uses sophisticated prompt templates that provide comprehensive instructions for Android device interaction. The system includes two main prompt types:

1. **Action Selection Prompt** [android_world/agents/m3a.py:151-169](): Combines the base prompt prefix with current goal, action history, UI element descriptions, and task-specific guidelines.

2. **Summarization Prompt** [android_world/agents/m3a.py:172-201](): Used to generate concise summaries of each step for inclusion in future action history.

The prompts include detailed guidance on:
- Available action types (click, input_text, scroll, navigate_home, etc.)
- UI element interaction using numeric indices
- Text manipulation operations
- Error handling and task completion criteria

### Visual Processing with SOM

M3A implements Set-of-Mark (SOM) visual processing [android_world/agents/m3a_utils.py:142-217]() by adding numbered bounding boxes to UI elements in screenshots. The `add_ui_element_mark()` function overlays green rectangles with white-background numeric labels at the top-left corner of each interactable element.

## T3A: Text-Only Autonomous Agent

The T3A (Text-only Autonomous Agent for Android) provides equivalent functionality to M3A but operates using only textual descriptions of the UI state, making it suitable for text-only language models.

### Text-Based UI Understanding

```mermaid
graph LR
    A["UI Elements"] --> B["validate_ui_element()"]
    B --> C["_generate_ui_elements_description_list_full()"]
    C --> D["Text Descriptions"]
    D --> E["Action Selection Prompt"]
    E --> F["llm.predict()"]
    F --> G["Action Execution"]
```

**Sources:** [android_world/agents/t3a.py:186-203](), [android_world/agents/m3a_utils.py:529-557]()

T3A converts UI elements into detailed text descriptions [android_world/agents/t3a.py:200-202]() that include all relevant properties (text, content_description, hint_text, clickability, etc.). This approach allows text-only models to understand the interface structure without visual processing.

### Prompt Structure Differences

While T3A uses similar prompt templates to M3A, key differences include:
- No visual screenshots in LLM calls
- UI elements referenced by textual descriptions rather than visual marks
- Simplified summarization that compares before/after text descriptions

The action execution flow [android_world/agents/t3a.py:301-486]() follows the same pattern as M3A but relies entirely on textual state representations.

## Supporting Utilities and Infrastructure

### JSON Action Parsing

The `m3a_utils.py` module provides critical utilities for parsing LLM outputs into structured actions:

- `parse_reason_action_output()` [android_world/agents/m3a_utils.py:253-279](): Extracts reason and action from LLM responses using regex patterns
- `extract_json()` [android_world/agents/m3a_utils.py:281-302](): Safely parses JSON objects from text using `ast.literal_eval()`

### Result Analysis and Debugging

The system includes comprehensive tools for analyzing agent performance:

- `generate_eval_html_report()` [android_world/agents/m3a_utils.py:415-476](): Creates detailed HTML reports with screenshots and step-by-step analysis
- `encode_image_for_html()` [android_world/agents/m3a_utils.py:239-251](): Converts screenshot arrays to base64-encoded HTML-embeddable format

### Testing Infrastructure

The `RandomAgent` [android_world/agents/random_agent.py:79-114]() provides a baseline for testing and comparison:

- Generates random actions weighted toward click interactions
- Useful for stress testing the environment and measuring random baseline performance
- Implements the same `EnvironmentInteractingAgent` interface for consistent evaluation

**Sources:** [android_world/agents/random_agent.py:24-77](), [android_world/agents/m3a_utils.py:415-527](), [android_world/agents/m3a_utils.py:239-251]()

---

