<!-- source: DeepWiki mcp.deepwiki.com · repo BAI-LAB/MemoryOS · page 4 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/docs.html](docs/docs.html)
- [docs/memoryos.png](docs/memoryos.png)

</details>



This document provides a comprehensive overview of MemoryOS's core architectural design, focusing on the hierarchical memory management system and central orchestration patterns. It covers the main `Memoryos` class, the three-tier memory hierarchy, and the processing modules that enable intelligent memory transitions and context retrieval.

For specific implementation details of individual memory components, see [Memory Components](#4). For utility functions and external integrations, see [Supporting Systems](#5).

## System Overview

MemoryOS implements a sophisticated memory operating system architecture inspired by traditional OS memory management principles. The system is orchestrated by a central `Memoryos` class that coordinates between three memory tiers and specialized processing modules.

### Core System Components

```mermaid
graph TB
    subgraph "External Interface"
        UserInput["User Input"]
        OpenAIAPI["OpenAI API<br/>gpt-4o-mini"]
    end
    
    subgraph "Central Orchestration"
        Memoryos["Memoryos Class<br/>memoryos.py"]
        OpenAIClient["OpenAIClient<br/>utils.py"]
    end
    
    subgraph "Processing Modules"
        Updater["Updater<br/>updater.py<br/>process_short_term_to_mid_term()"]
        Retriever["Retriever<br/>retriever.py<br/>retrieve_context()"]
    end
    
    subgraph "Memory Hierarchy"
        ShortTermMemory["ShortTermMemory<br/>short_term.py<br/>max_capacity=10"]
        MidTermMemory["MidTermMemory<br/>mid_term.py<br/>FAISS vector search"]
        UserLongTermMemory["LongTermMemory<br/>long_term.py<br/>User profile + knowledge"]
        AssistantLongTermMemory["LongTermMemory<br/>long_term.py<br/>Assistant knowledge"]
    end
    
    subgraph "Storage Layer"
        UserDataDir["./users/{user_id}/<br/>short_term.json<br/>mid_term.json<br/>long_term_user.json"]
        AssistantDataDir["./assistants/{assistant_id}/<br/>long_term_assistant.json"]
    end
    
    UserInput --> Memoryos
    Memoryos --> OpenAIClient
    OpenAIClient --> OpenAIAPI
    
    Memoryos --> Updater
    Memoryos --> Retriever
    Memoryos --> ShortTermMemory
    Memoryos --> MidTermMemory
    Memoryos --> UserLongTermMemory
    Memoryos --> AssistantLongTermMemory
    
    Updater --> ShortTermMemory
    Updater --> MidTermMemory
    Updater --> UserLongTermMemory
    
    Retriever --> MidTermMemory
    Retriever --> UserLongTermMemory
    Retriever --> AssistantLongTermMemory
    
    ShortTermMemory --> UserDataDir
    MidTermMemory --> UserDataDir
    UserLongTermMemory --> UserDataDir
    AssistantLongTermMemory --> AssistantDataDir
```

**Sources:** [README.md:30-62](), [memoryos/memoryos.py:16-78]()

## Hierarchical Memory Architecture

The system implements a three-tier memory hierarchy where data automatically promotes from short-term to mid-term to long-term storage based on capacity limits and heat-based scoring.

### Memory Tier Initialization and Coordination

```mermaid
graph TD
    subgraph "Memoryos.__init__()"
        MemoryosInit["Memoryos.__init__()<br/>Lines 17-78"]
        PathSetup["Path Setup<br/>user_data_dir<br/>assistant_data_dir"]
        DirectoryCreation["ensure_directory_exists()<br/>utils.py"]
    end
    
    subgraph "Memory Component Instantiation"
        STMInit["ShortTermMemory<br/>file_path=user_short_term_path<br/>max_capacity=short_term_capacity"]
        MTMInit["MidTermMemory<br/>file_path=user_mid_term_path<br/>client=self.client<br/>max_capacity=mid_term_capacity"]
        UserLTMInit["LongTermMemory (User)<br/>file_path=user_long_term_path<br/>knowledge_capacity=long_term_knowledge_capacity"]
        AssistantLTMInit["LongTermMemory (Assistant)<br/>file_path=assistant_long_term_path<br/>knowledge_capacity=long_term_knowledge_capacity"]
    end
    
    subgraph "Processing Module Setup"
        UpdaterInit["Updater<br/>short_term_memory<br/>mid_term_memory<br/>long_term_memory (user)<br/>client<br/>llm_model"]
        RetrieverInit["Retriever<br/>mid_term_memory<br/>long_term_memory (user)<br/>assistant_long_term_memory<br/>queue_capacity"]
    end
    
    MemoryosInit --> PathSetup
    PathSetup --> DirectoryCreation
    DirectoryCreation --> STMInit
    DirectoryCreation --> MTMInit
    DirectoryCreation --> UserLTMInit
    DirectoryCreation --> AssistantLTMInit
    
    STMInit --> UpdaterInit
    MTMInit --> UpdaterInit
    UserLTMInit --> UpdaterInit
    
    MTMInit --> RetrieverInit
    UserLTMInit --> RetrieverInit
    AssistantLTMInit --> RetrieverInit
```

**Sources:** [memoryos/memoryos.py:40-76]()

### Heat-Based Memory Promotion System

The system uses a sophisticated heat calculation mechanism to determine when mid-term memory segments should trigger profile and knowledge updates in long-term memory.

| Component | Trigger Condition | Action | Heat Reset |
|-----------|-------------------|--------|------------|
| Short-term to Mid-term | `is_full()` capacity reached | `process_short_term_to_mid_term()` | N/A |
| Mid-term to Long-term | `current_heat >= mid_term_heat_threshold` | `gpt_personality_analysis()` | `N_visit=0`, `L_interaction=0` |

**Sources:** [memoryos/memoryos.py:79-152]()

## Core Orchestration Patterns

The `Memoryos` class serves as the central orchestrator, implementing two primary workflows: memory addition and response generation.

### Memory Addition Workflow

```mermaid
flowchart TD
    AddMemory["add_memory()<br/>user_input, agent_response<br/>Lines 154-176"]
    
    CreateQAPair["Create QA Pair<br/>{user_input, agent_response, timestamp}"]
    
    STMAdd["short_term_memory.add_qa_pair()<br/>short_term.py"]
    
    CheckCapacity{"short_term_memory.is_full()"}
    
    ProcessToMidTerm["updater.process_short_term_to_mid_term()<br/>updater.py"]
    
    CheckHeatThreshold["_trigger_profile_and_knowledge_update_if_needed()<br/>Lines 79-152"]
    
    GetTopSegment["mid_term_memory.heap[0]<br/>(-heat, session_id)"]
    
    HeatCheck{"current_heat >= mid_term_heat_threshold"}
    
    PersonalityAnalysis["gpt_personality_analysis()<br/>utils.py"]
    
    UpdateProfile["user_long_term_memory.update_user_profile()<br/>gpt_update_profile()"]
    
    UpdateKnowledge["user_long_term_memory.add_user_knowledge()<br/>assistant_long_term_memory.add_assistant_knowledge()"]
    
    ResetHeat["session[N_visit] = 0<br/>session[L_interaction] = 0<br/>rebuild_heap()"]
    
    AddMemory --> CreateQAPair
    CreateQAPair --> STMAdd
    STMAdd --> CheckCapacity
    CheckCapacity -->|"True"| ProcessToMidTerm
    CheckCapacity -->|"False"| CheckHeatThreshold
    ProcessToMidTerm --> CheckHeatThreshold
    CheckHeatThreshold --> GetTopSegment
    GetTopSegment --> HeatCheck
    HeatCheck -->|"≥ threshold"| PersonalityAnalysis
    HeatCheck -->|"< threshold"| AddMemory
    PersonalityAnalysis --> UpdateProfile
    PersonalityAnalysis --> UpdateKnowledge
    UpdateProfile --> ResetHeat
    UpdateKnowledge --> ResetHeat
```

**Sources:** [memoryos/memoryos.py:154-176](), [memoryos/memoryos.py:79-152]()

### Response Generation Workflow

```mermaid
flowchart TD
    GetResponse["get_response()<br/>query, relationship_with_user<br/>Lines 178-274"]
    
    RetrieveContext["retriever.retrieve_context()<br/>user_query, user_id"]
    
    GetSTMHistory["short_term_memory.get_all()"]
    
    FormatContext["Format Context:<br/>- retrieved_pages<br/>- retrieved_user_knowledge<br/>- retrieved_assistant_knowledge<br/>- history_text<br/>- user_profile_text"]
    
    BuildPrompts["Build Prompts:<br/>GENERATE_SYSTEM_RESPONSE_SYSTEM_PROMPT<br/>GENERATE_SYSTEM_RESPONSE_USER_PROMPT<br/>prompts.py"]
    
    LLMCall["client.chat_completion()<br/>model=llm_model<br/>temperature=0.7<br/>max_tokens=1500"]
    
    AddToMemory["add_memory()<br/>query, response_content"]
    
    ReturnResponse["Return response_content"]
    
    GetResponse --> RetrieveContext
    RetrieveContext --> GetSTMHistory
    GetSTMHistory --> FormatContext
    FormatContext --> BuildPrompts
    BuildPrompts --> LLMCall
    LLMCall --> AddToMemory
    AddToMemory --> ReturnResponse
```

**Sources:** [memoryos/memoryos.py:178-274]()

## Processing Module Architecture

The system employs two specialized processing modules that handle different aspects of memory management and context retrieval.

### Updater and Retriever Integration

```mermaid
graph LR
    subgraph "Updater Module"
        UpdaterClass["Updater Class<br/>updater.py"]
        ProcessSTMToMTM["process_short_term_to_mid_term()"]
        GeneratePageStructures["Generate Page Structures<br/>+ Embeddings + Keywords"]
        ConversationContinuity["Check Conversation Continuity<br/>+ Meta-info Generation"]
        MultiTopicSummarization["Multi-topic Summarization<br/>via LLM"]
    end
    
    subgraph "Retriever Module"
        RetrieverClass["Retriever Class<br/>retriever.py"]
        RetrieveContext["retrieve_context()"]
        FAISSSearch["FAISS Vector Search<br/>mid_term_memory"]
        SimilarityMatching["Vector Similarity Matching<br/>long_term_memory"]
        ContextAggregation["Context Aggregation<br/>queue_capacity=7"]
    end
    
    subgraph "Memory Interfaces"
        STMInterface["ShortTermMemory<br/>get_all(), add_qa_pair()"]
        MTMInterface["MidTermMemory<br/>sessions, heap, FAISS index"]
        LTMInterface["LongTermMemory<br/>user_profile, knowledge"]
    end
    
    UpdaterClass --> ProcessSTMToMTM
    ProcessSTMToMTM --> GeneratePageStructures
    GeneratePageStructures --> ConversationContinuity
    ConversationContinuity --> MultiTopicSummarization
    
    RetrieverClass --> RetrieveContext
    RetrieveContext --> FAISSSearch
    RetrieveContext --> SimilarityMatching
    SimilarityMatching --> ContextAggregation
    
    UpdaterClass --> STMInterface
    UpdaterClass --> MTMInterface
    UpdaterClass --> LTMInterface
    
    RetrieverClass --> MTMInterface
    RetrieverClass --> LTMInterface
```

**Sources:** [memoryos/memoryos.py:64-75](), [README.md:44-47]()

## Data Flow and State Management

The system maintains state across multiple JSON files and implements automatic persistence with rebuild capabilities for performance-critical components.

### File System Organization

| Component | File Path Pattern | Content Structure |
|-----------|-------------------|-------------------|
| Short-term Memory | `./users/{user_id}/short_term.json` | Deque of QA pairs |
| Mid-term Memory | `./users/{user_id}/mid_term.json` | Sessions with heat scores + FAISS index |
| User Long-term Memory | `./users/{user_id}/long_term_user.json` | User profile + knowledge entries |
| Assistant Long-term Memory | `./assistants/{assistant_id}/long_term_assistant.json` | Assistant knowledge base |

**Sources:** [memoryos/memoryos.py:40-54]()

### Heat Calculation and Heap Management

The mid-term memory uses a priority heap to efficiently track the hottest segments for promotion:

```mermaid
graph TD
    subgraph "Heat Computation"
        ComputeHeat["compute_segment_heat()<br/>mid_term.py"]
        NVisit["N_visit: Visit frequency"]
        LInteraction["L_interaction: Total interaction length"]
        RRecency["R_recency: Time decay factor"]
        HeatFormula["H_segment = N_visit + L_interaction + R_recency"]
    end
    
    subgraph "Heap Management"
        HeapStructure["heap: [(-H_segment, session_id)]<br/>Min-heap with negative heat"]
        RebuildHeap["rebuild_heap()<br/>Called after heat resets"]
        HeapPeek["heap[0] for hottest segment"]
    end
    
    ComputeHeat --> NVisit
    ComputeHeat --> LInteraction
    ComputeHeat --> RRecency
    NVisit --> HeatFormula
    LInteraction --> HeatFormula
    RRecency --> HeatFormula
    
    HeatFormula --> HeapStructure
    HeapStructure --> RebuildHeap
    HeapStructure --> HeapPeek
```

**Sources:** [memoryos/memoryos.py:87-146](), [memoryos/mid_term.py]()

The core architecture demonstrates a sophisticated approach to building persistent, context-aware AI agents through hierarchical memory management, heat-based intelligence, and modular processing components that work together to create a comprehensive memory operating system.

---

