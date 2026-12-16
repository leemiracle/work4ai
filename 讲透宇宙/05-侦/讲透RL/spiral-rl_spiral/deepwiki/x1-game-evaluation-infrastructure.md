<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · extra page Game Evaluation Infrastructure · fetched 2026-12-07 -->

# Game Evaluation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/game/__init__.py](evals/game/__init__.py)
- [evals/game/collectors/__init__.py](evals/game/collectors/__init__.py)
- [evals/game/collectors/vllm_collector.py](evals/game/collectors/vllm_collector.py)
- [evals/game/inference/__init__.py](evals/game/inference/__init__.py)
- [evals/game/inference/vllm.py](evals/game/inference/vllm.py)
- [evals/game/utils/__init__.py](evals/game/utils/__init__.py)
- [evals/game/utils/csv_manager.py](evals/game/utils/csv_manager.py)

</details>



## Purpose and Scope

This document covers the infrastructure for evaluating language models through strategic game-playing scenarios. The Game Evaluation Infrastructure orchestrates multi-agent games, manages model inference through VLLM servers, and collects comprehensive episode data for analysis. 

For information about the mathematical evaluation systems, see [Mathematical Evaluation](#3.1). For broader evaluation framework integration, see [Benchmarking Frameworks](#3.3).

## Architecture Overview

The game evaluation infrastructure consists of three primary components that work together to facilitate automated game-playing between AI agents:

### Core Components Overview

```mermaid
graph TD
    subgraph "Game Evaluation Infrastructure"
        VLLMCollector["VLLMCollector<br/>Main Orchestrator"]
        VLLMServerManager["VLLMServerManager<br/>Server Management"]
        VLLMInferenceClient["VLLMInferenceClient<br/>Model Interface"]
        CSVManagerData["CSVManagerData<br/>Data Collection"]
    end
    
    subgraph "Game Environments"
        KuhnPoker["KuhnPoker-v1"]
        LiarsDice["LiarsDice-v1"] 
        TicTacToe["TicTacToe-v0"]
        Nim["Nim-v0"]
    end
    
    subgraph "Model Sources"
        LocalModels["Local VLLM Models"]
        OpenRouter["OpenRouter API"]
        RandomAgent["RandomAgent"]
    end
    
    subgraph "Data Output"
        EpisodeCSV["Episode Data CSV"]
        InfoCSV["Episode Info CSV"]
        WandBLogs["Weights & Biases"]
    end
    
    VLLMCollector --> VLLMServerManager
    VLLMCollector --> VLLMInferenceClient
    VLLMCollector --> CSVManagerData
    
    VLLMCollector --> KuhnPoker
    VLLMCollector --> LiarsDice
    VLLMCollector --> TicTacToe
    VLLMCollector --> Nim
    
    VLLMInferenceClient --> LocalModels
    VLLMCollector --> OpenRouter
    VLLMCollector --> RandomAgent
    
    CSVManagerData --> EpisodeCSV
    CSVManagerData --> InfoCSV
    VLLMCollector --> WandBLogs
```

Sources: [evals/game/collectors/vllm_collector.py:1-328](), [evals/game/inference/vllm.py:1-347](), [evals/game/utils/csv_manager.py:1-130]()

## VLLMCollector

The `VLLMCollector` class serves as the main orchestrator for game evaluation campaigns. It manages the entire evaluation pipeline from server startup to data collection.

### Initialization and Configuration

The collector supports extensive configuration for distributed evaluation:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env_ids` | `List[str]` | Game environments to evaluate |
| `checkpoint_paths` | `List[str]` | Model checkpoints to serve |
| `output_dir` | `str` | Directory for CSV output |
| `max_workers` | `int` | Parallel episode execution |
| `tensor_parallel_size` | `int` | GPU parallelism per model |
| `vllm_max_num_seq` | `int` | Maximum concurrent sequences |

### Game Environment Configuration

The collector maintains configuration dictionaries for different game types:

```mermaid
graph LR
    subgraph "Game Configuration"
        USE_LLM_WRAPPER["USE_LLM_WRAPPER<br/>Dict[str, bool]"]
        IS_CHAT["IS_CHAT<br/>Dict[str, bool]"]
    end
    
    subgraph "Supported Games"
        KuhnPoker["KuhnPoker-v1<br/>LLM: True, Chat: False"]
        LiarsDice["LiarsDice-v1<br/>LLM: True, Chat: False"]
        TicTacToe["TicTacToe-v0<br/>LLM: False, Chat: False"]
        TwentyQuestions["TwentyQuestions-v0<br/>LLM: True, Chat: True"]
        SimpleNegotiation["SimpleNegotiation-v1<br/>LLM: True, Chat: True"]
    end
    
    USE_LLM_WRAPPER --> KuhnPoker
    USE_LLM_WRAPPER --> LiarsDice
    USE_LLM_WRAPPER --> TicTacToe
    USE_LLM_WRAPPER --> TwentyQuestions
    USE_LLM_WRAPPER --> SimpleNegotiation
    
    IS_CHAT --> KuhnPoker
    IS_CHAT --> LiarsDice
    IS_CHAT --> TicTacToe
    IS_CHAT --> TwentyQuestions
    IS_CHAT --> SimpleNegotiation
```

Sources: [evals/game/collectors/vllm_collector.py:22-50]()

### Context Management and Server Lifecycle

The collector implements context manager protocols for automatic resource management:

```mermaid
sequenceDiagram
    participant Client as "VLLMCollector"
    participant ServerMgr as "VLLMServerManager"
    participant VLLMServer as "VLLM Server Process"
    
    Client->>+ServerMgr: __enter__() - Start servers
    ServerMgr->>+VLLMServer: Launch server processes
    VLLMServer-->>ServerMgr: Health check ready
    ServerMgr-->>Client: Clients initialized
    
    Client->>Client: evaluate() - Run episodes
    
    Client->>+ServerMgr: __exit__() - Cleanup
    ServerMgr->>VLLMServer: Terminate processes
    VLLMServer-->>ServerMgr: Process stopped
    ServerMgr-->>-Client: Cleanup complete
```

Sources: [evals/game/collectors/vllm_collector.py:110-154]()

## VLLMServerManager

The `VLLMServerManager` handles the lifecycle and configuration of distributed VLLM server processes across multiple GPUs.

### Server Distribution Strategy

The server manager implements intelligent GPU allocation for multiple model checkpoints:

```mermaid
graph TD
    subgraph "GPU Allocation Strategy"
        GPUPool["Available GPUs<br/>[0,1,2,3,4,5,6,7]"]
        TensorParallel["tensor_parallel_size=2"]
        ModelCount["2 Models"]
    end
    
    subgraph "Server Assignment"
        Model1["Model 1<br/>GPUs: [0,1,2,3]<br/>Servers: 2"]
        Model2["Model 2<br/>GPUs: [4,5,6,7]<br/>Servers: 2"]
    end
    
    subgraph "Server Processes"
        Server1["Server 1<br/>Port: 8000<br/>GPUs: [0,1]"]
        Server2["Server 2<br/>Port: 8001<br/>GPUs: [2,3]"]
        Server3["Server 3<br/>Port: 8100<br/>GPUs: [4,5]"]
        Server4["Server 4<br/>Port: 8101<br/>GPUs: [6,7]"]
    end
    
    GPUPool --> Model1
    GPUPool --> Model2
    
    Model1 --> Server1
    Model1 --> Server2
    Model2 --> Server3
    Model2 --> Server4
```

Sources: [evals/game/inference/vllm.py:169-181](), [evals/game/collectors/vllm_collector.py:113-147]()

### Server Startup and Verification

The manager uses concurrent server startup with health checking:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant ThreadPool as "ThreadPoolExecutor"
    participant Server as "Server Process"
    participant Health as "Health Check"
    
    Main->>ThreadPool: Submit server start tasks
    
    par Server 1
        ThreadPool->>Server: Start vllm serve process
        Server->>Health: Health endpoint ready
    and Server 2
        ThreadPool->>Server: Start vllm serve process  
        Server->>Health: Health endpoint ready
    and Server N
        ThreadPool->>Server: Start vllm serve process
        Server->>Health: Health endpoint ready
    end
    
    Health-->>ThreadPool: All servers healthy
    ThreadPool-->>Main: Server startup complete
```

Sources: [evals/game/inference/vllm.py:173-280](), [evals/game/inference/vllm.py:281-305]()

## VLLMInferenceClient

The `VLLMInferenceClient` provides a unified interface for model inference, handling prompt formatting and response parsing.

### Prompt Formatting Strategies

The client supports different prompt formatting approaches based on model architecture:

| Model Type | Formatting Method | Chat Support |
|------------|------------------|--------------|
| Default | `format_observation()` | No |
| Qwen3 | `format_qwen3_observation()` | Yes |
| Qwen3 Chat | `format_qwen3_chat_observation()` | Yes |

### Response Processing Pipeline

```mermaid
graph LR
    subgraph "Response Processing"
        RawResponse["Raw Model Response"]
        ThinkExtraction["Extract <think> tags"]
        AnswerExtraction["Extract <answer> tags"]
        BoxedExtraction["Extract \\boxed{} content"]
        FinalAnswer["Final Action"]
    end
    
    RawResponse --> ThinkExtraction
    RawResponse --> AnswerExtraction
    RawResponse --> BoxedExtraction
    
    ThinkExtraction --> FinalAnswer
    AnswerExtraction --> FinalAnswer
    BoxedExtraction --> FinalAnswer
```

Sources: [evals/game/inference/vllm.py:118-142]()

## CSVManagerData

The `CSVManagerData` class provides thread-safe data collection and storage for game episodes using producer-consumer pattern.

### Thread-Safe Data Collection Architecture

```mermaid
graph TD
    subgraph "Data Collection Architecture"
        MainThreads["Episode Collection Threads"]
        EpisodeQueue["Episode Data Queue"]
        InfoQueue["Episode Info Queue"]
        WriterThread1["CSV Writer Thread"]
        WriterThread2["Info Writer Thread"]
        
        MainThreads --> EpisodeQueue
        MainThreads --> InfoQueue
        EpisodeQueue --> WriterThread1
        InfoQueue --> WriterThread2
        
        WriterThread1 --> EpisodeCSV["episode_data.csv"]
        WriterThread2 --> InfoCSV["episode_info.csv"]
    end
    
    subgraph "CSV Schema"
        EpisodeSchema["episode_id, env_id, model_name,<br/>player_id, observation,<br/>formatted_observation, reasoning,<br/>action, step, full_length, final_reward"]
        InfoSchema["env_type, episode_id, env_id,<br/>model_name, opponent_name,<br/>t0, t1, t_delta, num_turns,<br/>model_reward, opponent_reward,<br/>completion_status, model_outcome"]
    end
    
    EpisodeCSV --> EpisodeSchema
    InfoCSV --> InfoSchema
```

Sources: [evals/game/utils/csv_manager.py:9-130]()

### Context Manager Implementation

The CSV manager uses context manager protocols for automatic thread lifecycle management:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant CSVMgr as "CSVManagerData"
    participant Writer1 as "Episode Writer Thread"
    participant Writer2 as "Info Writer Thread"
    participant Queue as "Thread-Safe Queues"
    
    Main->>CSVMgr: __enter__()
    CSVMgr->>Writer1: Start daemon thread
    CSVMgr->>Writer2: Start daemon thread
    
    loop Episode Collection
        Main->>Queue: add_episode()
        Main->>Queue: add_episode_information()
        Queue->>Writer1: Process episode data
        Queue->>Writer2: Process info data
    end
    
    Main->>CSVMgr: __exit__()
    CSVMgr->>Writer1: Signal stop & join
    CSVMgr->>Writer2: Signal stop & join
```

Sources: [evals/game/utils/csv_manager.py:78-96](), [evals/game/utils/csv_manager.py:98-129]()

## Episode Execution Pipeline

The complete episode execution pipeline coordinates all components for automated game evaluation:

### Episode Execution Flow

```mermaid
graph TD
    subgraph "Episode Execution Pipeline"
        StartEpisode["Start Episode"]
        SetupAgents["Setup Target & Opponent Agents"]
        InitEnv["Initialize Game Environment"]
        GameLoop["Game Loop"]
        CollectStep["Collect Step Data"]
        CheckDone["Check Game Done"]
        ProcessRewards["Process Final Rewards"]
        WriteData["Write to CSV"]
        
        StartEpisode --> SetupAgents
        SetupAgents --> InitEnv
        InitEnv --> GameLoop
        GameLoop --> CollectStep
        CollectStep --> CheckDone
        CheckDone -->|Not Done| GameLoop
        CheckDone -->|Done| ProcessRewards
        ProcessRewards --> WriteData
    end
    
    subgraph "Agent Types"
        VLLMAgent["VLLM Inference Client"]
        OpenRouterAgent["OpenRouter API Agent"]
        RandomAgent["Random Agent"]
    end
    
    subgraph "Data Collection"
        StepData["Step-by-step observations,<br/>actions, reasoning"]
        EpisodeInfo["Episode metadata,<br/>rewards, outcomes"]
    end
    
    SetupAgents --> VLLMAgent
    SetupAgents --> OpenRouterAgent  
    SetupAgents --> RandomAgent
    
    CollectStep --> StepData
    ProcessRewards --> EpisodeInfo
```

Sources: [evals/game/collectors/vllm_collector.py:162-327]()

### Parallel Episode Execution

The system supports massive parallel execution using `ThreadPoolExecutor`:

```mermaid
graph TD
    subgraph "Parallel Execution Strategy"
        MainThread["Main Thread"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers configurable"]
        
        EpisodeTask1["Episode Task 1<br/>env_id + opponent + episode_id"]
        EpisodeTask2["Episode Task 2<br/>env_id + opponent + episode_id"]
        EpisodeTaskN["Episode Task N<br/>env_id + opponent + episode_id"]
        
        ProgressBar["Progress Bar<br/>tqdm tracking"]
    end
    
    MainThread --> ThreadPool
    ThreadPool --> EpisodeTask1
    ThreadPool --> EpisodeTask2
    ThreadPool --> EpisodeTaskN
    
    EpisodeTask1 --> ProgressBar
    EpisodeTask2 --> ProgressBar
    EpisodeTaskN --> ProgressBar
```

Sources: [evals/game/collectors/vllm_collector.py:308-327]()

## Integration Points

The game evaluation infrastructure integrates with several external systems:

### External System Integration

```mermaid
graph LR
    subgraph "Game Evaluation Infrastructure"
        VLLMCollector_Main["VLLMCollector"]
    end
    
    subgraph "TextArena Framework"
        EnvMaker["make_env()"]
        OpenRouterAgent["ta.agents.OpenRouterAgent"]
    end
    
    subgraph "SPIRAL Framework"
        RandomAgent_SPIRAL["spiral.agents.random.RandomAgent"]
        ExtractBoxed["spiral.utils.extract_boxed_answer"]
    end
    
    subgraph "External APIs"
        OpenRouter["OpenRouter API"]
        VLLMServers["Local VLLM Servers"]
    end
    
    subgraph "Data Storage"
        LocalFiles["Local CSV Files"]
        WandB["Weights & Biases"]
    end
    
    VLLMCollector_Main --> EnvMaker
    VLLMCollector_Main --> OpenRouterAgent
    VLLMCollector_Main --> RandomAgent_SPIRAL
    VLLMCollector_Main --> ExtractBoxed
    
    VLLMCollector_Main --> OpenRouter
    VLLMCollector_Main --> VLLMServers
    
    VLLMCollector_Main --> LocalFiles
    VLLMCollector_Main --> WandB
```

Sources: [evals/game/collectors/vllm_collector.py:12-20](), [evals/game/inference/vllm.py:12]()

---

