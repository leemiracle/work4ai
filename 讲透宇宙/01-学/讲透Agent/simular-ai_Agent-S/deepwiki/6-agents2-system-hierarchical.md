<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 6 AgentS2 System (Hierarchical) · fetched 2026-11-13 -->

# AgentS2 System (Hierarchical)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s2/agents/agent_s.py](gui_agents/s2/agents/agent_s.py)
- [gui_agents/s2/agents/manager.py](gui_agents/s2/agents/manager.py)

</details>



## Purpose and Scope

This document describes the AgentS2 system, a hierarchical GUI automation agent that separates planning from execution through a Manager-Worker architecture. AgentS2 implements task decomposition via DAG (Directed Acyclic Graph) planning and maintains both task-level (narrative) and subtask-level (episodic) memory for experience-based learning.

For the latest Agent-S version with code execution capabilities, see [AgentS3 System (Current)](#3). For the OSWorld-optimized variant, see [AgentS2.5 System](#7). For information on the grounding layer shared across agent versions, see [OSWorldACI Implementation](#4.1) and [Agent Action Primitives](#4.3).

Sources: [gui_agents/s2/agents/agent_s.py:87-426](), [gui_agents/s2/agents/manager.py:1-322](), [gui_agents/s2/agents/worker.py:1-257]()

---

## Architecture Overview

AgentS2 implements a two-tier hierarchical architecture where the `Manager` agent generates high-level plans and converts them into DAG structures, while the `Worker` agent executes individual subtasks. Both components share access to a unified `KnowledgeBase` that provides memory retrieval and external knowledge integration.

```mermaid
graph TB
    subgraph "AgentS2 Core"
        AS2["AgentS2 (agent_s.py)"]
        Manager["Manager (manager.py)"]
        Worker["Worker (worker.py)"]
    end
    
    subgraph "Knowledge System"
        KB["KnowledgeBase (knowledge.py)"]
        NarrativeMem["narrative_memory.json (Task-level)"]
        EpisodicMem["episodic_memory.json (Subtask-level)"]
        Embeddings["embeddings.pkl (Cosine Similarity)"]
    end
    
    subgraph "Grounding Layer"
        ACI["OSWorldACI (grounding.py)"]
        GenModel["Generation LLM (GPT-4/Claude)"]
        GroundModel["Grounding LLM (Coordinate Generation)"]
    end
    
    subgraph "External Services"
        Perplexica["Perplexica (Web Search)"]
        EmbedEngine["Embedding Engine (OpenAI/Gemini/Azure)"]
    end
    
    AS2 -->|"reset()"| Manager
    AS2 -->|"reset()"| Worker
    AS2 -->|"predict()"| Manager
    AS2 -->|"predict()"| Worker
    
    Manager -->|"get_action_queue()"| KB
    Worker -->|"generate_next_action()"| KB
    
    Manager -->|"_generate_step_by_step_plan()"| GenModel
    Manager -->|"_generate_dag()"| GenModel
    
    Worker -->|"generate_next_action()"| ACI
    ACI -->|"generate_coords()"| GroundModel
    
    KB -->|"retrieve_narrative_experience()"| NarrativeMem
    KB -->|"retrieve_episodic_experience()"| EpisodicMem
    KB -->|"cosine_similarity()"| Embeddings
    KB -->|"retrieve_knowledge()"| Perplexica
    
    KB -->|"get_embeddings()"| EmbedEngine
```

**Architecture Diagram: AgentS2 Component Hierarchy**

The diagram shows how `AgentS2` orchestrates the `Manager` and `Worker` agents, both of which access the shared `KnowledgeBase`. The grounding layer (`OSWorldACI`) translates natural language descriptions into executable actions, while external services provide embedding and search capabilities.

Sources: [gui_agents/s2/agents/agent_s.py:87-172](), [gui_agents/s2/agents/manager.py:25-72](), [gui_agents/s2/agents/worker.py:23-88](), [gui_agents/s2/core/knowledge.py:19-67]()

---

## Core Components

### AgentS2 Class

The `AgentS2` class (defined in [gui_agents/s2/agents/agent_s.py:87-426]()) serves as the main orchestrator. It inherits from `UIAgent` and implements the hierarchical planning-execution loop.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `planner` | `Manager` | Generates high-level plans and DAG structures |
| `executor` | `Worker` | Executes individual subtasks |
| `requires_replan` | `bool` | Triggers replanning after failures or completions |
| `needs_next_subtask` | `bool` | Signals need for next subtask from queue |
| `current_subtask` | `Node` | Active subtask being executed |
| `subtasks` | `List[Node]` | Queue of pending subtasks (topologically sorted) |
| `completed_tasks` | `List[Node]` | List of successfully completed subtasks |
| `failure_subtask` | `Node` | Failed subtask that triggered replanning |

**Initialization Parameters:**

```python
AgentS2(
    engine_params: Dict,              # LLM configuration
    grounding_agent: ACI,             # OSWorldACI instance
    platform: str,                    # OS platform (darwin/linux/windows)
    action_space: str,                # Action type (pyautogui)
    observation_type: str,            # Observation type (mixed)
    search_engine: Optional[str],     # Search engine (perplexica/LLM)
    memory_root_path: str,            # KB storage location
    use_default_kb: bool,             # Download default KB
    memory_folder_name: str,          # KB folder name (kb_s2)
    kb_release_tag: str,              # KB release version
    embedding_engine_type: str,       # openai/gemini/azure
    embedding_engine_params: Dict     # Embedding engine config
)
```

Sources: [gui_agents/s2/agents/agent_s.py:90-172]()

### Predict Loop State Machine

The `predict()` method implements a state machine that coordinates planning and execution:

```mermaid
stateDiagram-v2
    [*] --> CheckReplan
    
    CheckReplan --> GeneratePlan: "requires_replan==True"
    CheckReplan --> GetNextSubtask: "requires_replan==False"
    
    GeneratePlan --> GetNextSubtask: "Plan generated"
    
    GetNextSubtask --> CheckSubtaskQueue: "needs_next_subtask==True"
    GetNextSubtask --> ExecuteAction: "needs_next_subtask==False"
    
    CheckSubtaskQueue --> TaskDone: "subtasks.empty()"
    CheckSubtaskQueue --> PopSubtask: "subtasks not empty"
    
    PopSubtask --> ExecuteAction
    
    ExecuteAction --> CheckActionResult
    
    CheckActionResult --> HandleFail: "action==FAIL"
    CheckActionResult --> HandleDone: "action==DONE"
    CheckActionResult --> SendAction: "normal action"
    
    HandleFail --> SetReplanFlags: "Failure detected"
    HandleDone --> SetReplanFlags: "Subtask complete"
    
    SetReplanFlags --> CheckRemainingSubtasks
    
    CheckRemainingSubtasks --> CheckReplan: "subtasks remaining"
    CheckRemainingSubtasks --> SendAction: "no subtasks"
    
    SendAction --> [*]
    TaskDone --> [*]
```

**Predict Loop State Machine**

This state machine shows how `AgentS2.predict()` navigates between planning, subtask selection, and action execution. The loop continues internally (`should_send_action=False`) when switching between subtasks, only returning to the environment when an executable action is ready.

Sources: [gui_agents/s2/agents/agent_s.py:210-337]()

---

## Manager Agent (Planning System)

The `Manager` class ([gui_agents/s2/agents/manager.py:25-322]()) is responsible for high-level task decomposition. It generates natural language plans, translates them into DAG structures, and performs topological sorting to create an action queue.

For details, see [Manager and Planning System](#6.2).

```mermaid
graph LR
    subgraph "Manager Internal Agents"
        GenAgent["generator_agent (COMBINED_MANAGER_PROMPT)"]
        DAGAgent["dag_translator_agent (DAG_TRANSLATOR_PROMPT)"]
        NarrAgent["narrative_summarization_agent (TASK_SUMMARIZATION_PROMPT)"]
        EpisAgent["episode_summarization_agent (SUBTASK_SUMMARIZATION_PROMPT)"]
    end
    
    subgraph "Manager Methods"
        GetQueue["get_action_queue"]
        GenPlan["_generate_step_by_step_plan"]
        GenDAG["_generate_dag"]
        TopoSort["_topological_sort"]
    end
    
    subgraph "Knowledge Integration"
        KB["KnowledgeBase"]
        FormQuery["formulate_query"]
        RetrieveNarr["retrieve_narrative_experience"]
        RetrieveKnow["retrieve_knowledge"]
        FuseKnow["knowledge_fusion"]
    end
    
    GetQueue --> GenPlan
    GetQueue --> GenDAG
    GetQueue --> TopoSort
    
    GenPlan --> GenAgent
    GenPlan --> KB
    GenDAG --> DAGAgent
    
    KB --> FormQuery
    KB --> RetrieveNarr
    KB --> RetrieveKnow
    KB --> FuseKnow
    
    TopoSort --> ActionQueue["List of Node objects"]
```

**Manager Component Diagram**

Sources: [gui_agents/s2/agents/manager.py:25-322]()

---

## Worker Agent (Execution System)

The `Worker` class ([gui_agents/s2/agents/worker.py:23-257]()) executes individual subtasks by generating actions through interaction with the grounding agent.

For details, see [Worker and Subtask Execution](#6.3).

```mermaid
graph TB
    subgraph "Worker Internal Agents"
        GenAgent2["generator_agent (construct_worker_procedural_memory)"]
        RefAgent["reflection_agent (REFLECTION_ON_TRAJECTORY)"]
    end
    
    subgraph "Worker Core Methods"
        GenNext["generate_next_action"]
        Flush["flush_messages"]
        CleanGen["clean_worker_generation_for_reflection"]
    end
    
    subgraph "Retrieval at t=0"
        KB2["KnowledgeBase"]
        RetrieveEpi["retrieve_episodic_experience"]
    end
    
    subgraph "Action Generation Pipeline"
        Reflect["Generate Reflection (Optional)"]
        GenMsg["Build Generator Message"]
        CallLLM["call_llm_safe"]
        Parse["parse_single_code_from_string"]
        Assign["assign_coordinates"]
        Eval["eval and exec"]
    end
    
    GenNext --> Reflect
    GenNext --> RetrieveEpi
    
    Reflect --> RefAgent
    Reflect --> GenMsg
    
    RetrieveEpi --> KB2
    KB2 --> GenMsg
    
    GenMsg --> GenAgent2
    GenAgent2 --> CallLLM
    CallLLM --> Parse
    Parse --> Assign
    Assign --> Eval
    
    Eval --> FlushCheck{"max_trajectory_length exceeded?"}
    FlushCheck -->|Yes| Flush
    FlushCheck -->|No| Return["Return executor_info, actions"]
    Flush --> Return
```

**Worker Action Generation Pipeline**

Sources: [gui_agents/s2/agents/worker.py:98-246]()

---

## Memory Systems and Knowledge Base

The `KnowledgeBase` class ([gui_agents/s2/core/knowledge.py:19-421]()) provides a unified interface for memory storage, retrieval, and knowledge fusion. It maintains two types of memory: **Narrative Memory** (task-level) and **Episodic Memory** (subtask-level).

For details, see [Memory Systems and Knowledge Base](#6.4).

```mermaid
graph TB
    subgraph "KnowledgeBase Class"
        KB3["KnowledgeBase (knowledge.py)"]
        
        FormQ["formulate_query"]
        RetrieveNarr2["retrieve_narrative_experience"]
        RetrieveEpi2["retrieve_episodic_experience"]
        RetrieveKnow2["retrieve_knowledge"]
        KnowFuse2["knowledge_fusion"]
        SaveNarr["save_narrative_memory"]
        SaveEpi["save_episodic_memory"]
    end
    
    subgraph "Storage Files"
        NarrFile["narrative_memory.json"]
        EpiFile["episodic_memory.json"]
        EmbedFile["embeddings.pkl"]
    end
    
    KB3 --> FormQ
    KB3 --> RetrieveNarr2
    KB3 --> RetrieveEpi2
    KB3 --> RetrieveKnow2
    KB3 --> KnowFuse2
    KB3 --> SaveNarr
    KB3 --> SaveEpi
    
    RetrieveNarr2 --> NarrFile
    RetrieveNarr2 --> EmbedFile
    
    RetrieveEpi2 --> EpiFile
    RetrieveEpi2 --> EmbedFile
```

**KnowledgeBase Component Structure**

Sources: [gui_agents/s2/core/knowledge.py:19-421]()

---

## Procedural Memory and Prompts

AgentS2 relies on a structured set of prompt templates stored in `PROCEDURAL_MEMORY` to guide its internal agents (Manager, Worker, DAG Translator, etc.).

For details, see [Procedural Memory and Prompts](#6.5).

Sources: [gui_agents/s2/memory/procedural_memory.py]()

---

## CLI and Evaluation Framework

AgentS2 can be run locally via a CLI application or benchmarked using the OSWorld evaluation framework.

For details, see [CLI and Evaluation Framework](#6.6).

Sources: [gui_agents/s2/cli_app.py:1-383](), [osworld_setup/s2/run.py:1-408]()

---

