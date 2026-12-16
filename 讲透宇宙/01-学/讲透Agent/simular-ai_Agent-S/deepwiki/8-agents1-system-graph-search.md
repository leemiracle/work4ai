<!-- source: DeepWiki mcp.deepwiki.com · repo simular-ai/Agent-S · page 8 AgentS1 System (Graph Search) · fetched 2026-11-13 -->

# AgentS1 System (Graph Search)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gui_agents/s1/aci/LinuxOSACI.py](gui_agents/s1/aci/LinuxOSACI.py)
- [gui_agents/s1/core/AgentS.py](gui_agents/s1/core/AgentS.py)
- [gui_agents/s1/core/Knowledge.py](gui_agents/s1/core/Knowledge.py)
- [gui_agents/s1/core/Manager.py](gui_agents/s1/core/Manager.py)
- [gui_agents/s1/core/Worker.py](gui_agents/s1/core/Worker.py)

</details>



## Purpose and Scope

This document describes the AgentS1 implementation, which uses hierarchical planning with graph search and platform-specific Agent-Computer Interfaces (ACIs) for GUI automation. AgentS1 employs a Manager-Worker architecture where the Manager generates high-level plans translated into directed acyclic graphs (DAGs), and the Worker executes individual subtasks with support from episodic and narrative memory systems.

For the current minimalist architecture without hierarchical planning, see [AgentS3 System (Current)](#3). For DAG planning with unified OSWorld ACI, see [AgentS2 System (Hierarchical)](#6). For flat architecture without hierarchical planning, see [AgentS2.5 System](#7).

**Sources:** [gui_agents/s1/README.md:1-242](), [gui_agents/s1/core/AgentS.py:1-383]()

---

## Architecture Overview

AgentS1 implements a hierarchical planning system where tasks are decomposed into subtasks through DAG modeling and executed using graph search algorithms. The system uses platform-specific ACIs to interact with different operating systems.

### System Architecture

```mermaid
graph TB
    subgraph "AgentS1 Core"
        GraphSearchAgent["GraphSearchAgent"]
        UIAgent["UIAgent<br/>(Base Class)"]
        
        GraphSearchAgent --> UIAgent
    end
    
    subgraph "Planning Layer"
        Manager["Manager"]
        
        subgraph "Manager Components"
            GeneratorAgent["generator_agent<br/>(Plan Generation)"]
            DAGTranslator["dag_translator_agent<br/>(DAG Translation)"]
            NarrativeSumm["narrative_summarization_agent"]
            EpisodeSumm["episode_summarization_agent"]
        end
        
        Manager --> GeneratorAgent
        Manager --> DAGTranslator
        Manager --> NarrativeSumm
        Manager --> EpisodeSumm
    end
    
    subgraph "Execution Layer"
        Worker["Worker"]
        
        subgraph "Worker Components"
            WorkerGen["generator_agent<br/>(Action Generation)"]
            Reflection["reflection_agent<br/>(Trajectory Reflection)"]
        end
        
        Worker --> WorkerGen
        Worker --> Reflection
    end
    
    subgraph "Memory System"
        KnowledgeBase["KnowledgeBase"]
        
        subgraph "Memory Types"
            Episodic["episodic_memory.json<br/>(Subtask Experience)"]
            Narrative["narrative_memory.json<br/>(Task Experience)"]
            Embeddings["embeddings.pkl<br/>(Similarity Search)"]
        end
        
        KnowledgeBase --> Episodic
        KnowledgeBase --> Narrative
        KnowledgeBase --> Embeddings
    end
    
    subgraph "Platform ACIs"
        MacOSACI["MacOSACI"]
        WindowsACI["WindowsACI"]
        LinuxACI["LinuxACI"]
    end
    
    GraphSearchAgent --> Manager
    GraphSearchAgent --> Worker
    
    Manager --> KnowledgeBase
    Worker --> KnowledgeBase
    
    GraphSearchAgent -.-> MacOSACI
    GraphSearchAgent -.-> WindowsACI
    GraphSearchAgent -.-> LinuxACI
    
    Manager -.-> MacOSACI
    Manager -.-> WindowsACI
    Manager -.-> LinuxACI
    
    Worker -.-> MacOSACI
    Worker -.-> WindowsACI
    Worker -.-> LinuxACI
```

**Sources:** [gui_agents/s1/core/AgentS.py:16-81](), [gui_agents/s1/core/Manager.py:23-60](), [gui_agents/s1/core/Worker.py:17-51](), [gui_agents/s1/core/Knowledge.py:19-61]()

---

## GraphSearchAgent

The `GraphSearchAgent` class is the main entry point for AgentS1, coordinating hierarchical planning and execution. For details, see [GraphSearchAgent Architecture](#8.1).

### Class Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `planner` | `Manager` | Generates high-level plans and DAGs |
| `executor` | `Worker` | Executes individual subtasks |
| `grounding_agent` | `ACI` | Platform-specific UI interaction |
| `local_kb_path` | `str` | Path to knowledge base directory |
| `subtasks` | `List[Node]` | Queue of subtasks from topological sort |
| `completed_tasks` | `List[Node]` | List of completed subtasks |
| `current_subtask` | `Node` | Currently executing subtask |

### Initialization

```mermaid
graph TD
    Init["GraphSearchAgent.__init__"]
    
    Init --> CheckKB{"Knowledge Base<br/>Exists?"}
    
    CheckKB -->|No| DownloadKB["download_kb_data()<br/>version=s1"]
    CheckKB -->|Yes| SkipDownload["Skip Download"]
    
    DownloadKB --> CreateManager
    SkipDownload --> CreateManager
    
    CreateManager["Create Manager<br/>planner = Manager()"]
    CreateWorker["Create Worker<br/>executor = Worker()"]
    InitState["Initialize State Variables<br/>requires_replan=True<br/>needs_next_subtask=True"]
    
    CreateManager --> CreateWorker
    CreateWorker --> InitState
```

The initialization downloads the knowledge base if it doesn't exist at `local_kb_path`. Knowledge base assets are stored under GitHub Releases and are platform-specific (darwin, windows, linux).

**Sources:** [gui_agents/s1/core/AgentS.py:85-150](), [gui_agents/utils/__init__.py:10-49]()

---

## Hierarchical Planning with Manager

The `Manager` class generates high-level plans and translates them into DAGs for graph search execution.

### Manager Components

```mermaid
graph LR
    subgraph "Manager Agents"
        GenAgent["generator_agent<br/>MANAGER_PROMPT"]
        DAGAgent["dag_translator_agent<br/>DAG_TRANSLATOR_PROMPT"]
        NarrAgent["narrative_summarization_agent<br/>TASK_SUMMARIZATION_PROMPT"]
        EpisAgent["episode_summarization_agent<br/>SUBTASK_SUMMARIZATION_PROMPT"]
    end
    
    subgraph "Knowledge Retrieval"
        KB["KnowledgeBase"]
        FormQuery["formulate_query()"]
        RetrieveNarr["retrieve_narrative_experience()"]
        RetrieveKnow["retrieve_knowledge()<br/>via Perplexica or LLM"]
        FuseKnow["knowledge_fusion()"]
    end
    
    GenAgent --> KB
    KB --> FormQuery
    KB --> RetrieveNarr
    KB --> RetrieveKnow
    KB --> FuseKnow
```

### Planning Flow

```mermaid
sequenceDiagram
    participant GS as GraphSearchAgent
    participant M as Manager
    participant KB as KnowledgeBase
    participant GA as generator_agent
    participant DA as dag_translator_agent
    
    GS->>M: get_action_queue(instruction, obs)
    
    M->>M: _generate_step_by_step_plan()
    
    alt turn_count == 0
        M->>KB: formulate_query(instruction, obs)
        KB-->>M: search_query
        
        M->>KB: retrieve_narrative_experience(instruction)
        KB-->>M: similar_task, experience
        
        opt search_engine provided
            M->>KB: retrieve_knowledge(search_query)
            KB-->>M: retrieved_knowledge
            
            M->>KB: knowledge_fusion(obs, instruction, knowledge, experience)
            KB-->>M: integrated_knowledge
        end
        
        M->>GA: add_system_prompt(with integrated_knowledge)
    end
    
    M->>GA: add_message(accessibility_tree, screenshot)
    GA-->>M: high_level_plan
    
    M->>M: _generate_dag(instruction, plan)
    M->>DA: add_message(instruction, plan)
    DA-->>M: dag_raw
    
    M->>M: parse_dag(dag_raw)
    M->>M: _topological_sort(dag)
    
    M-->>GS: planner_info, action_queue
```

**Sources:** [gui_agents/s1/core/Manager.py:86-280](), [gui_agents/s1/core/Knowledge.py:63-153]()

---

## DAG Generation and Graph Search

AgentS1 translates natural language plans into directed acyclic graphs (DAGs) and performs topological sorting to determine execution order.

### DAG Data Structures

| Class | Location | Purpose |
|-------|----------|---------|
| `Node` | [gui_agents/s1/utils/common_utils.py]() | Represents a subtask with name and info |
| `Dag` | [gui_agents/s1/utils/common_utils.py]() | Contains nodes and edges |
| `parse_dag()` | [gui_agents/s1/utils/common_utils.py]() | Parses DAG from LLM output |

### Topological Sort Algorithm

```mermaid
graph TD
    Start["_topological_sort(dag)"]
    
    Start --> BuildAdj["Build Adjacency List<br/>adj_list = defaultdict(list)"]
    BuildAdj --> InitVisited["Initialize Visited<br/>visited = {node: False}"]
    InitVisited --> DFSLoop["For each unvisited node"]
    
    DFSLoop --> DFS["DFS(node)"]
    
    subgraph "DFS Function"
        MarkVisited["Mark node as visited"]
        VisitNeighbors["Visit all neighbors"]
        AppendStack["Append to stack"]
        
        MarkVisited --> VisitNeighbors
        VisitNeighbors --> AppendStack
    end
    
    DFS --> MarkVisited
    
    DFSLoop --> CheckComplete{"All nodes<br/>visited?"}
    CheckComplete -->|No| DFSLoop
    CheckComplete -->|Yes| Reverse["Reverse stack<br/>to get topological order"]
    
    Reverse --> Return["Return sorted_nodes"]
```

The topological sort ensures dependencies between subtasks are respected during execution.

**Sources:** [gui_agents/s1/core/Manager.py:228-256](), [gui_agents/s1/utils/common_utils.py]()

---

## Worker Execution

The `Worker` class executes individual subtasks from the topologically sorted queue, generating concrete actions using accessibility trees and screenshots.

### Worker Architecture

| Component | Purpose |
|-----------|---------|
| `generator_agent` | Generates action plans from observations |
| `reflection_agent` | Creates reflections on trajectory |
| `knowledge_base` | Retrieves episodic experience |
| `grounding_agent` | Platform-specific UI interaction |

### Action Generation Flow

```mermaid
graph TB
    Start["generate_next_action()"]
    
    Start --> CheckFirst{"turn_count == 0?"}
    
    CheckFirst -->|Yes| RetrieveExp["Retrieve Episodic Experience<br/>retrieve_episodic_experience()"]
    CheckFirst -->|No| SkipExp["Skip Experience Retrieval"]
    
    RetrieveExp --> UpdateSysPrompt["Update System Prompt<br/>with experience"]
    SkipExp --> CheckRefl
    UpdateSysPrompt --> CheckRefl
    
    CheckRefl{"enable_reflection<br/>and turn_count > 0?"}
    
    CheckRefl -->|Yes| GenRefl["Generate Reflection<br/>reflection_agent"]
    CheckRefl -->|No| SkipRefl["Skip Reflection"]
    
    GenRefl --> Linearize
    SkipRefl --> Linearize
    
    Linearize["Linearize Accessibility Tree<br/>linearize_and_annotate_tree()"]
    
    Linearize --> RemoveIDs["remove_ids_from_history()"]
    RemoveIDs --> BuildMsg["Build Generator Message<br/>tree + reflection + buffer"]
    
    BuildMsg --> AddMsg["generator_agent.add_message()<br/>with screenshot"]
    AddMsg --> GetPlan["generator_agent.get_response()"]
    
    GetPlan --> ParseCode["parse_single_code_from_string()"]
    ParseCode --> SanitizeCode["sanitize_code()"]
    SanitizeCode --> ExtractFunc["extract_first_agent_function()"]
    
    ExtractFunc --> EvalCode["eval(plan_code)"]
    
    EvalCode --> CheckOOR{"index_out_of_range_flag?"}
    
    CheckOOR -->|Yes| WaitAction["Set plan_code = agent.wait(1.0)"]
    CheckOOR -->|No| ReturnCode
    
    WaitAction --> ReturnCode["Return executor_info, exec_code"]
```

**Sources:** [gui_agents/s1/core/Worker.py:107-256]()

---

## Knowledge Base System

The `KnowledgeBase` class manages episodic memory (subtask experiences), narrative memory (task experiences), and web knowledge retrieval via `OpenAIEmbeddingEngine` and `query_to_perplexica`.

### Memory Storage Structure

```
kb_s1/
├── {platform}/
│   ├── episodic_memory.json       # Subtask experiences
│   ├── narrative_memory.json      # Task summaries
│   ├── embeddings.pkl             # Cached embeddings
│   ├── formulate_query.json       # Cached search queries
│   ├── perplexica_rag_knowledge.json  # Web search results
│   └── llm_rag_knowledge.json     # LLM internal knowledge
```

### Knowledge Retrieval Pipeline

```mermaid
sequenceDiagram
    participant M as Manager/Worker
    participant KB as KnowledgeBase
    participant Embed as OpenAIEmbeddingEngine
    participant Perp as Perplexica
    
    M->>KB: retrieve_knowledge(instruction, search_query)
    
    KB->>KB: Check cache in {engine}_rag_knowledge.json
    
    alt Cache hit
        KB-->>M: cached_results
    else Cache miss
        alt search_engine == "perplexica"
            KB->>Perp: query_to_perplexica(search_query)
            Perp-->>KB: search_results
        else search_engine == "llm"
            KB->>KB: llm_search_agent.get_response()
        end
        
        KB->>KB: Save to cache
        KB-->>M: search_results
    end
    
    M->>KB: retrieve_narrative_experience(instruction)
    
    KB->>Embed: get_embeddings(instruction)
    Embed-->>KB: instruction_embedding
    
    loop For each experience in narrative_memory.json
        KB->>Embed: get_embeddings(experience_key)
        Embed-->>KB: experience_embedding
    end
    
    KB->>KB: cosine_similarity(instruction_embedding, all_embeddings)
    KB->>KB: Find most similar (not exact match)
    
    KB-->>M: similar_task, experience
```

**Sources:** [gui_agents/s1/core/Knowledge.py:19-251](), [gui_agents/s1/utils/query_perplexica.py:1-42]()

---

## Prediction Loop

The main prediction loop coordinates Manager planning and Worker execution with graph search control flow.

### Control Flow States

| State Variable | Type | Purpose |
|----------------|------|---------|
| `requires_replan` | `bool` | Triggers Manager replanning |
| `needs_next_subtask` | `bool` | Pops next subtask from queue |
| `should_send_action` | `bool` | Controls action return to environment |
| `current_subtask` | `Node` | Active subtask being executed |
| `subtasks` | `List[Node]` | Remaining subtasks (queue) |
| `completed_tasks` | `List[Node]` | Finished subtasks |

### Prediction Loop Flow

```mermaid
graph TB
    Start["predict(instruction, observation)"]
    
    Start --> InitLoop["should_send_action = False"]
    InitLoop --> LoopStart{"should_send_action<br/>== False?"}
    
    LoopStart -->|Yes| CheckReplan{"requires_replan<br/>== True?"}
    LoopStart -->|No| ResetFlag
    
    CheckReplan -->|Yes| CallManager["Manager.get_action_queue()<br/>Generate plan and DAG"]
    CheckReplan -->|No| CheckNext
    
    CallManager --> SetReplan["requires_replan = False"]
    SetReplan --> CheckNext
    
    CheckNext{"needs_next_subtask<br/>== True?"}
    
    CheckNext -->|Yes| PopSubtask["current_subtask = subtasks.pop(0)"]
    CheckNext -->|No| CallWorker
    
    PopSubtask --> SetNext["needs_next_subtask = False<br/>subtask_status = 'Start'"]
    SetNext --> CallWorker
    
    CallWorker["Worker.generate_next_action()<br/>Execute current subtask"]
    
    CallWorker --> SetSend["should_send_action = True"]
    SetSend --> CheckAction{"Action type?"}
    
    CheckAction -->|FAIL| HandleFail["requires_replan = True<br/>needs_next_subtask = True<br/>reset_executor_state()"]
    CheckAction -->|DONE| HandleDone["completed_tasks.append()<br/>needs_next_subtask = True<br/>reset_executor_state()"]
    CheckAction -->|Normal| LoopStart
    
    HandleFail --> CheckMoreTasks{"More subtasks<br/>in queue?"}
    HandleDone --> CheckMoreTasks
    
    CheckMoreTasks -->|Yes| ContinueLoop["should_send_action = False"]
    CheckMoreTasks -->|No| LoopStart
    
    ContinueLoop --> LoopStart
    
    ResetFlag["should_send_action = False"]
    ResetFlag --> ReturnAction["Return info, actions"]
```

The loop continues executing subtasks internally until an action needs to be sent to the environment. FAIL triggers replanning, DONE moves to next subtask, and normal actions are returned for execution.

**Sources:** [gui_agents/s1/core/AgentS.py:187-294]()

---

## Memory Updates

AgentS1 maintains two types of memory that are updated after task execution.

### Narrative Memory Update

Narrative memory stores task-level summaries for high-level experience retrieval.

```mermaid
graph LR
    UpdateNarr["update_narrative_memory(trajectory)"]
    
    UpdateNarr --> LoadNarr["Load narrative_memory.json"]
    LoadNarr --> CheckExists{"search_query<br/>in reflections?"}
    
    CheckExists -->|No| Summarize["planner.summarize_narrative(trajectory)"]
    CheckExists -->|Yes| Skip["Skip Summarization"]
    
    Summarize --> AddRefl["reflections[search_query] = reflection"]
    Skip --> Save
    AddRefl --> Save["Save to narrative_memory.json"]
```

### Episodic Memory Update

Episodic memory stores subtask-level trajectories for fine-grained experience retrieval.

```mermaid
graph TB
    UpdateEpi["update_episodic_memory(meta_data, subtask_trajectory)"]
    
    UpdateEpi --> CheckStatus{"subtask_status?"}
    
    CheckStatus -->|Start or Done| CheckExists{"Existing<br/>trajectory?"}
    CheckStatus -->|In| AppendTraj["Append to trajectory"]
    
    CheckExists -->|Yes| Finalize["Add 'Subtask Completed'"]
    CheckExists -->|No| StartNew
    
    Finalize --> BuildKey["subtask_key = trajectory.split()"]
    BuildKey --> LoadEpi["Load episodic_memory.json"]
    
    LoadEpi --> CheckKB{"subtask_key<br/>in kb?"}
    
    CheckKB -->|No| SummarizeEpi["planner.summarize_episode(trajectory)"]
    CheckKB -->|Yes| UseExisting["Use existing summarization"]
    
    SummarizeEpi --> SaveEpi["Save to episodic_memory.json"]
    UseExisting --> SaveEpi
    
    SaveEpi --> StartNew["Start new trajectory<br/>with Task, Subtask, Plan"]
    
    AppendTraj --> ReturnTraj["Return updated trajectory"]
    StartNew --> ReturnTraj
```

**Sources:** [gui_agents/s1/core/AgentS.py:296-383](), [gui_agents/s1/core/Manager.py:62-84]()

---

## Platform-Specific ACIs

AgentS1 uses platform-specific ACI implementations rather than the unified OSWorldACI used in later versions. For details, see [Platform-Specific ACI Implementations](#8.2).

### ACI Selection

| Platform | Class | Location |
|----------|-------|----------|
| macOS | `MacOSACI` | [gui_agents/s1/aci/MacOSACI.py]() |
| Windows | `WindowsACI` | [gui_agents/s1/aci/WindowsOSACI.py]() |
| Linux | `LinuxACI` | [gui_agents/s1/aci/LinuxOSACI.py]() |

### SDK Usage Example

```mermaid
graph LR
    Import["Import platform module"]
    
    Import --> Detect["Detect platform.system()"]
    
    Detect --> CreateACI{"Platform?"}
    
    CreateACI -->|Darwin| MacACI["MacOSACI()"]
    CreateACI -->|Windows| WinACI["WindowsACI()"]
    CreateACI -->|Linux| LinuxACI["LinuxACI()"]
    
    MacACI --> InitAgent
    WinACI --> InitAgent
    LinuxACI --> InitAgent
    
    InitAgent["GraphSearchAgent(<br/>engine_params,<br/>grounding_agent,<br/>platform<br/>)"]
```

Each ACI provides platform-specific implementations of:
- `linearize_and_annotate_tree()` - Accessibility tree processing
- `get_active_apps()` - Application enumeration
- `get_top_app()` - Active application detection
- Action execution methods (click, type, etc.)

**Sources:** [gui_agents/s1/README.md:147-166](), [gui_agents/s1/aci/LinuxOSACI.py:53-109]()

---

## CLI Usage

The `agent_s1` command provides an interactive interface for AgentS1.

### Command Structure

```bash
agent_s1 --model <model_name> [options]
```

### Execution Flow

```mermaid
graph TB
    CLI["agent_s1 CLI Entry Point"]
    
    CLI --> LoadEnv["Load Environment Variables<br/>OPENAI_API_KEY<br/>PERPLEXICA_URL<br/>OCR_SERVER_ADDRESS"]
    
    LoadEnv --> InitEngine["Initialize engine_params<br/>{engine_type, model, ...}"]
    
    InitEngine --> DetectPlatform["Detect Platform<br/>platform.system()"]
    
    DetectPlatform --> CreateACI["Create Platform-Specific ACI<br/>MacOSACI/WindowsACI/LinuxACI"]
    
    CreateACI --> CreateAgent["GraphSearchAgent(<br/>engine_params,<br/>grounding_agent,<br/>platform,<br/>observation_type='mixed',<br/>search_engine='Perplexica'<br/>)"]
    
    CreateAgent --> QueryLoop["Interactive Query Loop"]
    
    QueryLoop --> GetScreenshot["pyautogui.screenshot()"]
    GetScreenshot --> GetA11yTree["UIElement.systemWideElement()"]
    
    GetA11yTree --> BuildObs["observation = {<br/>'screenshot': bytes,<br/>'accessibility_tree': tree<br/>}"]
    
    BuildObs --> Predict["agent.predict(instruction, observation)"]
    
    Predict --> ExecAction["exec(action[0])"]
    
    ExecAction --> CheckDone{"Action == 'DONE'?"}
    
    CheckDone -->|No| GetScreenshot
    CheckDone -->|Yes| UpdateMemory["Update Memories<br/>update_narrative_memory()<br/>update_episodic_memory()"]
    
    UpdateMemory --> QueryLoop
```

**Sources:** [gui_agents/s1/README.md:135-202]()

---

## Key Differences from Later Versions

AgentS1 has several architectural differences compared to AgentS2, S2.5, and S3:

| Feature | AgentS1 | AgentS2+ |
|---------|---------|----------|
| ACI | Platform-specific (MacOSACI, WindowsACI, LinuxACI) | Unified OSWorldACI |
| Planning | DAG + Graph Search | S2: DAG + Topo Sort<br/>S2.5/S3: Flat (no hierarchy) |
| Memory | Episodic + Narrative | S2: ProceduralMemory class<br/>S2.5/S3: Same |
| Observation | Screenshot + Accessibility Tree | Screenshot only |
| CLI Command | `agent_s1` | `agent_s2`, `agent_s2_5`, `agent_s` |

**Sources:** [gui_agents/s1/core/AgentS.py:1-383](), [gui_agents/s1/README.md:1-242]()

---

