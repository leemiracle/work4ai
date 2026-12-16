<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 3 AgentS3 System (Current) · fetched 2026-11-13 -->

# AgentS3 System (Current)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s3/agents/agent_s.py](gui_agents/s3/agents/agent_s.py)
- [gui_agents/s3/agents/worker.py](gui_agents/s3/agents/worker.py)
- [images/s3_results_new.png](images/s3_results_new.png)

</details>



## Purpose and Scope

AgentS3 is the current state-of-the-art agent implementation in the Agent-S framework, achieving 72.60% on OSWorld benchmark (first to surpass human-level performance). It implements a flat architecture without hierarchical planning, designed for faster inference and reduced complexity. The system executes GUI automation tasks through a `Worker` class enhanced with reflection capabilities and a dedicated `CodeAgent` for programmatic task execution. [gui_agents/s3/agents/agent_s.py:48-57]()

For earlier agent versions, see [AgentS2 System (Hierarchical)](#6), [AgentS2.5 System](#7), and [AgentS1 System (Graph Search)](#8). For shared LMM infrastructure, see [Core Infrastructure](#2).

---

## Architecture Overview

AgentS3 eliminates the Manager-Worker hierarchy used in S1 and S2, implementing a **direct execution model** where the Worker component handles all planning and action generation. [gui_agents/s3/agents/agent_s.py:48-57]() This flat architecture reduces inference overhead while maintaining sophisticated capabilities through reflection and code execution features.

### Component Hierarchy

**AgentS3 System Architecture**

```mermaid
graph TB
    subgraph "AgentS3 [gui_agents/s3/agents/agent_s.py]"
        AgentS3Class["AgentS3"]
        executor["self.executor: Worker"]
        predict["predict(instruction, observation)"]
        
        AgentS3Class --> executor
        AgentS3Class --> predict
    end
    
    subgraph "Worker [gui_agents/s3/agents/worker.py]"
        WorkerClass["Worker"]
        generator_agent["self.generator_agent: LMMAgent"]
        reflection_agent["self.reflection_agent: LMMAgent"]
        worker_history["self.worker_history: List[str]"]
        turn_count["self.turn_count: int"]
        generate_next_action["generate_next_action()"]
        flush_messages["flush_messages()"]
        
        WorkerClass --> generator_agent
        WorkerClass --> reflection_agent
        WorkerClass --> generate_next_action
    end
    
    subgraph "OSWorldACI [gui_agents/s3/agents/grounding.py]"
        ACIClass["OSWorldACI"]
        grounding_model["self.grounding_model: LMMAgent"]
        text_span_agent["self.text_span_agent: LMMAgent"]
        code_agent_obj["self.code_agent: CodeAgent"]
        env["self.env: LocalEnv"]
        notes["self.notes: List[str]"]
        
        ACIClass --> grounding_model
        ACIClass --> text_span_agent
        ACIClass --> code_agent_obj
        ACIClass --> env
        
        click["@agent_action click()"]
        type_action["@agent_action type()"]
        scroll["@agent_action scroll()"]
        call_code_agent["@agent_action call_code_agent()"]
        save_to_knowledge["@agent_action save_to_knowledge()"]
        
        ACIClass --> click
        ACIClass --> type_action
        ACIClass --> scroll
        ACIClass --> call_code_agent
        ACIClass --> save_to_knowledge
    end
    
    executor --> WorkerClass
    generate_next_action --> ACIClass
```

**Sources:** [gui_agents/s3/agents/agent_s.py:48-94](), [gui_agents/s3/agents/worker.py:24-88](), [gui_agents/s3/agents/grounding.py:6-28]()

---

## Core Components

### AgentS3 Class

The `AgentS3` class (defined in [gui_agents/s3/agents/agent_s.py:48-94]()) is the top-level orchestrator, implementing a minimal wrapper around the `Worker` component.

**Class Attributes**

| Attribute | Type | Description |
|----------|------|-------------|
| `worker_engine_params` | `Dict` | LMM engine configuration (provider, model, API keys) |
| `grounding_agent` | `ACI` | Instance of `OSWorldACI` for GUI interaction |
| `platform` | `str` | OS platform: `"darwin"`, `"linux"`, or `"windows"` |
| `max_trajectory_length` | `int` | Maximum image turns to retain (default: 8) |
| `enable_reflection` | `bool` | Enable reflection agent (default: `True`) |
| `executor` | `Worker` | Worker instance handling action generation |

**Key Methods**

**`AgentS3.__init__()` Flow**

```mermaid
flowchart TD
    init["__init__(worker_engine_params, grounding_agent, platform, max_trajectory_length, enable_reflection)"]
    store_params["Store parameters as instance variables"]
    create_worker["self.executor = Worker(...)"]
    
    init --> store_params
    store_params --> create_worker
```

**`AgentS3.predict()` Signature**
```python
def predict(self, instruction: str, observation: Dict) -> Tuple[Dict, List[str]]:
    """
    Returns:
        executor_info: Dict containing plan, plan_code, exec_code, reflection, reflection_thoughts
        actions: List[str] containing executable PyAutoGUI command strings
    """
```
The method delegates to `self.executor.generate_next_action()` and returns `(executor_info, actions)`. [gui_agents/s3/agents/agent_s.py:85-94]()

**Sources:** [gui_agents/s3/agents/agent_s.py:48-94]()

---

### Worker Component

The `Worker` class implements the core action generation pipeline, managing LMM interactions, reflection, trajectory history, and code execution integration. [gui_agents/s3/agents/worker.py:24-61]()

#### Worker State and Agents

```mermaid
graph TB
    subgraph "Worker Class Attributes"
        generator["self.generator_agent: LMMAgent<br/>Main action generation"]
        reflector["self.reflection_agent: LMMAgent<br/>Trajectory analysis"]
        turnCount["self.turn_count: int = 0"]
        history["self.worker_history: List[str] = []"]
        reflections["self.reflections: List[str] = []"]
        screenshots["self.screenshot_inputs: List[bytes] = []"]
    end
    
    subgraph "Configuration"
        temperature["self.temperature: float"]
        useThinking["self.use_thinking: bool"]
        maxTraj["self.max_trajectory_length: int"]
        enableRefl["self.enable_reflection: bool"]
    end
```

**Sources:** [gui_agents/s3/agents/worker.py:24-88]()

#### Action Generation Pipeline

The `Worker.generate_next_action()` method orchestrates the action generation cycle, incorporating reflections and task instructions into the generator prompt. [gui_agents/s3/agents/worker.py:178-180]()

**`generate_next_action()` Sequence**

```mermaid
sequenceDiagram
    participant Worker as "Worker"
    participant Grounding as "OSWorldACI"
    participant Reflector as "ReflectionAgent"
    participant Generator as "GeneratorAgent"
    
    Worker->>Grounding: assign_screenshot(obs)
    Worker->>Grounding: set_task_instruction(instruction)
    
    alt "enable_reflection and turn_count > 0"
        Worker->>Worker: _generate_reflection()
        Worker->>Reflector: call_llm_safe()
    end
    
    Worker->>Generator: add_message(content, screenshot)
    Generator->>Worker: plan (action code)
    
    Worker->>Worker: create_pyautogui_code()
    Worker->>Worker: flush_messages()
```

**Sources:** [gui_agents/s3/agents/worker.py:125-176](), [gui_agents/s3/agents/worker.py:178-180]()

#### Message Flushing Strategy

The `flush_messages()` method maintains context window limits by removing old images while retaining text history based on the provider type (e.g., Anthropic, OpenAI, Gemini). [gui_agents/s3/agents/worker.py:90-117]()

**Sources:** [gui_agents/s3/agents/worker.py:90-117]()

---

### OSWorldACI (Grounding Agent)

The `OSWorldACI` class provides the Agent-Computer Interface, translating high-level action descriptions into executable PyAutoGUI commands through visual and text grounding.

**Grounding Methods**

| Method | Description |
|--------|-------------|
| `generate_coords()` | Visual grounding via LMM to find element coordinates. |
| `generate_text_coords()` | Text grounding via OCR + LMM for precise text selection. |
| `resize_coordinates()` | Scales coordinates from grounding resolution to actual screen resolution. |

**Sources:** [gui_agents/s3/agents/grounding.py:6-28]()

---

### CodeAgent

The `CodeAgent` class executes Python and Bash code with a budget-based step limit, enabling programmatic task completion for complex operations like data processing.

**CodeAgent Flow**

```mermaid
flowchart TD
    start["CodeAgent.execute(task)"]
    loop["Step Loop (up to budget)"]
    llm["LLM generates code block"]
    exec["env_controller.run_python/bash()"]
    check{"DONE or FAIL?"}
    
    start --> loop
    loop --> llm
    llm --> exec
    exec --> check
    check -->|"No"| loop
    check -->|"Yes"| finish["Generate Summary"]
```

**Sources:** [gui_agents/s3/agents/worker.py:69-73]()

---

## Advanced Features

### Reflection System

The reflection agent analyzes trajectory history to provide feedback for action generation, identifying errors or stalled progress. [gui_agents/s3/agents/worker.py:125-139]()

**Reflection Generation**
- **Turn 0**: Initializes reflection agent with the task and initial screenshot. [gui_agents/s3/agents/worker.py:144-157]()
- **Turn 1+**: Passes the last action and current screenshot to the LLM to generate a critique. [gui_agents/s3/agents/worker.py:160-176]()

**Sources:** [gui_agents/s3/agents/worker.py:125-176]()

### Thinking Mode Support

AgentS3 detects Claude 3.7 and subsequent "thinking" models to enable extended reasoning capabilities. [gui_agents/s3/agents/worker.py:50-56]()

```python
self.use_thinking = worker_engine_params.get("model", "") in [
    "claude-opus-4-20250514",
    "claude-sonnet-4-20250514",
    "claude-3-7-sonnet-20250219",
    "claude-sonnet-4-5-20250929",
    "claude-opus-4-5-20251101",
]
```

**Sources:** [gui_agents/s3/agents/worker.py:50-56]()

---

## Child Pages

For deep dives into specific subsystems, see the following:
- [AgentS3 Architecture](#3.1) — Detailed orchestration and trajectory management.
- [Worker and Reflection System](#3.2) — Action generation loops and self-correction.
- [CodeAgent for Programmatic Execution](#3.3) — Python/Bash execution for complex tasks.
- [Behavior Best-of-N (bBoN)](#3.4) — Fact captioning and trajectory evaluation.
- [Local Coding Environment](#3.5) — Security and usage of `LocalEnv`.
- [Procedural Memory and Prompts](#3.6) — System prompts and memory templates.

---

