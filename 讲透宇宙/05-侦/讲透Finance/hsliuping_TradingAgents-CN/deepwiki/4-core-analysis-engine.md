<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 4 Core Analysis Engine · fetched 2026-11-12 -->

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/routers/analysis.py](app/routers/analysis.py)
- [app/routers/scheduler.py](app/routers/scheduler.py)
- [app/routers/workflows.py](app/routers/workflows.py)
- [app/services/analysis_service.py](app/services/analysis_service.py)
- [app/services/intelligent_assistant_service.py](app/services/intelligent_assistant_service.py)
- [app/services/progress/tracker.py](app/services/progress/tracker.py)
- [app/services/scheduler_service.py](app/services/scheduler_service.py)
- [app/services/simple_analysis_service.py](app/services/simple_analysis_service.py)
- [app/services/task_analysis_service.py](app/services/task_analysis_service.py)
- [app/services/unified_analysis_engine.py](app/services/unified_analysis_engine.py)
- [app/services/unified_analysis_service.py](app/services/unified_analysis_service.py)
- [app/services/workflow_growth_service.py](app/services/workflow_growth_service.py)
- [app/utils/report_formatter.py](app/utils/report_formatter.py)
- [app/utils/report_saver.py](app/utils/report_saver.py)
- [core/api/workflow_api.py](core/api/workflow_api.py)
- [core/tools/implementations/assistant_ops/data_sync_status.py](core/tools/implementations/assistant_ops/data_sync_status.py)

</details>



The Core Analysis Engine subsystem acts as the execution backbone of TradingAgents-CN, handling the complete lifecycle of financial analysis requests. It bridges user intent with multi-agent orchestration, routing tasks through configurable workflow engines [app/services/unified_analysis_engine.py:22-30](), managing task states [app/services/task_analysis_service.py:65-85](), scaling execution via Redis queues, and persisting structured intelligence into MongoDB.

---

## 4.1. Unified Analysis Engine

The Unified Analysis Engine (`UnifiedAnalysisEngine`) and its companion service (`UnifiedAnalysisService`) provide a centralized execution router for single stock analyses, ETF valuations, portfolio assessments, and trade reviews [app/services/unified_analysis_engine.py:22-64](), [app/services/unified_analysis_service.py:51-72](). Rather than binding directly to rigid execution pipelines, the engine dynamically resolves workflow definitions (`WorkflowDefinition`) based on task types, user configuration preferences, and system defaults [app/services/unified_analysis_engine.py:66-130](). 

While legacy deployments relied on `TradingAgentsGraph` [tradingagents/graph/trading_graph.py:40-50](), current versions route execution primarily through the modular `WorkflowEngine` and `WorkflowBuilder` infrastructure, allowing dynamic analyst selection and flexible node mapping [app/services/unified_analysis_service.py:4-10]().

Unified Analysis Routing Architecture
```mermaid
graph TB
    subgraph "API_Layer"
    API_REQ["SingleAnalysisRequest /api/analysis"]
    WORKFLOW_REQ["WorkflowExecuteRequest /api/workflows"]
    end
    
    subgraph "Service_Layer"
    UNIFIED_SERV["UnifiedAnalysisService.analyze()"]
    TASK_SERV["TaskAnalysisService.execute_task()"]
    end
    
    subgraph "Engine_Layer"
    UNIFIED_ENG["UnifiedAnalysisEngine.execute_task()"]
    RESOLVE_WF["_resolve_workflow_id()"]
    WORKFLOW_ENG["WorkflowEngine.run()"]
    LEGACY_GRAPH["TradingAgentsGraph (Deprecated)"]
    end
    
    API_REQ --> UNIFIED_SERV
    WORKFLOW_REQ --> TASK_SERV
    UNIFIED_SERV --> UNIFIED_ENG
    TASK_SERV --> UNIFIED_ENG
    UNIFIED_ENG --> RESOLVE_WF
    RESOLVE_WF -->|"Workflow Mode"| WORKFLOW_ENG
    RESOLVE_WF -->|"Legacy Mode"| LEGACY_GRAPH
```

For detailed execution strategies, workflow vs. LLM routing, and legacy graph depreciation notes, see [Unified Analysis Engine](#4.1).

Sources: [app/services/unified_analysis_engine.py:22-130](), [app/services/unified_analysis_service.py:51-134]()

---

## 4.2. Analysis Service and Task Management

Task creation, status progression, cancellation handling, and result persistence are coordinated through `TaskAnalysisService` and the `UnifiedAnalysisTask` data model [app/services/task_analysis_service.py:65-143](). When a user initiates a request, a `PENDING` task record is minted in MongoDB with a unique `task_id` [app/services/task_analysis_service.py:94-143](). 

During execution, worker threads and callback handlers continuously update progress percentages, active steps, and real-time execution states in both MongoDB collections and Redis state trackers [app/services/task_analysis_service.py:183-212](). Completed payloads are sanitized and structured before final storage.

Task Lifecycle State Machine
```mermaid
stateDiagram-v2
    [*] --> PENDING: create_task()
    PENDING --> PROCESSING: execute_task()
    PROCESSING --> RUNNING: step_progress_update
    RUNNING --> COMPLETED: success
    RUNNING --> FAILED: exception
    RUNNING --> CANCELLED: user_cancel
    COMPLETED --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

For details on the task lifecycle, background workers, and result persistence, see [Analysis Service and Task Management](#4.2).

Sources: [app/services/task_analysis_service.py:65-212](), [app/models/analysis.py:15-30]()

---

## 4.3. Research Depth Levels

To balance LLM token consumption, response latency, and analytical thoroughness, the platform provides a 5-level research depth system: **快速 (Quick)**, **基础 (Basic)**, **标准 (Standard)**, **深度 (Deep)**, and **全面 (Comprehensive)** [app/services/simple_analysis_service.py:40-46](). 

Each depth tier dictates parameters such as lookback windows, debate rounds between bull and bear researchers, selected tool groups, and LLM thinking budgets (`reasoning_effort` settings for reasoning models) [app/services/unified_analysis_service.py:122-125](), [app/routers/workflows.py:101-114]().

| Research Depth | Target Use Case | Default Debate Rounds | Reasoning Effort / Model Tier |
|---|---|---|---|
| 快速 (Quick) | Rapid screening & quick checks | 1 round | `minimal` / Quick Think LLM |
| 基础 (Basic) | Standard metric review | 2 rounds | `low` |
| 标准 (Standard) | Balanced multi-agent analysis | 3 rounds | `medium` / Deep Think LLM |
| 深度 (Deep) | Comprehensive fundamental drill-down | 5 rounds | `high` |
| 全面 (Comprehensive) | Exhaustive multi-model synthesis | 8+ rounds | `xhigh` / Max Budget |

For details on model selection matrices, debate round configurations, and runtime expectations, see [Research Depth Levels](#4.3).

Sources: [app/services/simple_analysis_service.py:40-46](), [app/services/unified_analysis_service.py:117-125]()

---

## 4.4. State Management

State coordination across multi-agent workflows is managed via state definitions under `core/state` and tracked via the `MemoryStateManager` [app/services/task_analysis_service.py:169-212](). Workflow states carry shared context including target ticker symbols, historical quotes, intermediate analyst reports (market, fundamentals, news), and debate ledgers [app/services/unified_analysis_service.py:135-207]().

State persistence relies on a dual-layer strategy: Redis maintains fast-access operational progress, step messages, and live heartbeats, while MongoDB stores historical task logs, reflection metrics, and vector-backed memory items [app/services/workflow_growth_service.py:70-116]().

For details on state models, binding managers, and persistence flows, see [State Management](#4.4).

Sources: [app/services/task_analysis_service.py:169-212](), [app/services/workflow_growth_service.py:70-116]()

---

## 4.5. Task Queue and Workers

Asynchronous and scheduled execution is powered by a Redis-backed queue service combined with background workers (`app/worker/analysis_worker.py`) and APScheduler jobs (`app/services/scheduler_service.py`) [app/routers/scheduler.py:14-18](), [app/services/analysis_service.py:33-38](). 

The queue service enforces concurrency limits per user and globally, ensuring that heavy multi-agent workloads do not exhaust provider rate limits or system memory [app/services/analysis_service.py:38](). Scheduler routes expose maintenance endpoints to trigger, pause, resume, or inspect automated periodic scans.

Background Execution and Queue Pipeline
```mermaid
graph LR
    subgraph "Trigger_Sources"
    REST_API["/api/analysis Endpoints"]
    SCHEDULER["APScheduler Jobs"]
    end
    
    subgraph "Queue_Layer"
    REDIS_QUEUE["Redis QueueService"]
    CONCURRENCY["User & Global Limits"]
    end
    
    subgraph "Worker_Execution"
    WORKER["analysis_worker.py"]
    ENGINE_RUN["UnifiedAnalysisEngine"]
    DB_PERSIST["MongoDB Storage"]
    end
    
    REST_API --> REDIS_QUEUE
    SCHEDULER --> REDIS_QUEUE
    REDIS_QUEUE --> CONCURRENCY
    CONCURRENCY --> WORKER
    WORKER --> ENGINE_RUN
    ENGINE_RUN --> DB_PERSIST
```

For details on worker topologies, queue scheduling, and endpoint routing, see [Task Queue and Workers](#4.5).

Sources: [app/services/scheduler_service.py:95-116](), [app/routers/scheduler.py:14-20]()

---

