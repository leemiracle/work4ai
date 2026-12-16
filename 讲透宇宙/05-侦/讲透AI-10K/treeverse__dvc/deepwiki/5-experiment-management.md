<!-- source: DeepWiki mcp.deepwiki.com · repo treeverse/dvc · page 5 Experiment Management · fetched 2026-11-19 -->

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dvc/commands/experiments/show.py](dvc/commands/experiments/show.py)
- [dvc/repo/experiments/__init__.py](dvc/repo/experiments/__init__.py)
- [dvc/repo/experiments/collect.py](dvc/repo/experiments/collect.py)
- [dvc/repo/experiments/executor/base.py](dvc/repo/experiments/executor/base.py)
- [dvc/repo/experiments/show.py](dvc/repo/experiments/show.py)
- [tests/func/experiments/test_experiments.py](tests/func/experiments/test_experiments.py)
- [tests/func/experiments/test_show.py](tests/func/experiments/test_show.py)
- [tests/unit/command/test_experiments.py](tests/unit/command/test_experiments.py)
- [tests/unit/repo/experiments/test_collect.py](tests/unit/repo/experiments/test_collect.py)

</details>



## Purpose and Scope

This document provides an overview of DVC's experiment management system, which enables ML practitioners to track, compare, and manage multiple experimental runs. The system provides commands for running experiments (`dvc exp run`), queuing them for later execution, comparing results, and sharing experiments across teams.

For details on the queue system and executors, see [Queue System and Executors](#5.2). For information about experiment storage and data collection mechanisms, see [Experiment Storage and Collection](#5.3).

## System Overview

The experiment management system is built around the `Experiments` class, which coordinates experiment execution, storage, and retrieval. Experiments are stored as Git references under `refs/exps/` and can be executed in different environments (workspace, isolated temp directories, or asynchronously via Celery workers).

**Architecture: Experiment Management Components**

```mermaid
graph TB
    subgraph "User Interface"
        ExpRun["dvc.repo.experiments.run.run()"]
        ExpShow["dvc.repo.experiments.show.show()"]
        ExpApply["dvc.repo.experiments.apply.apply()"]
        ExpPush["dvc.repo.experiments.push.push()"]
    end
    
    subgraph "Core Management"
        Experiments["Experiments class<br/>dvc/repo/experiments/__init__.py:43-390"]
        ExpCache["ExpCache<br/>dvc/repo/experiments/cache.py"]
    end
    
    subgraph "Queue Backends"
        WorkspaceQueue["WorkspaceQueue<br/>workspace.py"]
        TempDirQueue["TempDirQueue<br/>tempdir.py"]
        CeleryQueue["LocalCeleryQueue<br/>celery.py"]
    end
    
    subgraph "Storage Layer"
        GitRefs["Git Refs<br/>refs/exps/<baseline>/<name>"]
        Stashes["Stash System<br/>WORKSPACE_STASH<br/>CELERY_STASH"]
        ApplyStash["ApplyStash<br/>APPLY_STASH"]
    end
    
    subgraph "Execution"
        BaseExecutor["BaseExecutor<br/>executor/base.py:110"]
        WorkspaceExecutor["WorkspaceExecutor"]
        TempDirExecutor["TempDirExecutor"]
    end
    
    subgraph "Data Collection"
        Collect["collect()<br/>collect.py:268"]
        CollectRev["collect_rev()<br/>collect.py:27"]
        SerializableExp["SerializableExp"]
    end
    
    ExpRun --> Experiments
    ExpShow --> Experiments
    ExpApply --> Experiments
    ExpPush --> Experiments
    
    Experiments --> WorkspaceQueue
    Experiments --> TempDirQueue
    Experiments --> CeleryQueue
    Experiments --> ExpCache
    
    WorkspaceQueue --> WorkspaceExecutor
    TempDirQueue --> TempDirExecutor
    CeleryQueue --> BaseExecutor
    
    BaseExecutor --> GitRefs
    WorkspaceQueue --> Stashes
    CeleryQueue --> Stashes
    
    ExpShow --> Collect
    Collect --> CollectRev
    CollectRev --> ExpCache
    CollectRev --> SerializableExp
    
    Experiments --> ApplyStash
```

Sources: [dvc/repo/experiments/__init__.py:1-390](), [dvc/repo/experiments/collect.py:1-348](), [dvc/repo/experiments/executor/base.py:1-838]()

## The Experiments Class

The `Experiments` class is the primary interface for experiment management, instantiated as `repo.experiments` on every `Repo` object. It requires an SCM (Git) backend and will raise `NoSCMError` if the repository is configured with `no_scm=True`.

**Key Properties and Methods**

| Property/Method | Purpose | File Reference |
|----------------|---------|----------------|
| `workspace_queue` | Immediate execution in current workspace | [dvc/repo/experiments/__init__.py:79-83]() |
| `tempdir_queue` | Isolated execution in temporary directory | [dvc/repo/experiments/__init__.py:85-91]() |
| `celery_queue` | Asynchronous execution via Celery workers | [dvc/repo/experiments/__init__.py:93-97]() |
| `cache` | Performance cache for experiment data | [dvc/repo/experiments/__init__.py:103-105]() |
| `stash_revs` | Dict of stashed experiment entries | [dvc/repo/experiments/__init__.py:107-112]() |
| `run()` | Run experiments synchronously or queue them | [dvc/repo/experiments/__init__.py:351-354]() |
| `show()` | Display experiment results in table format | [dvc/repo/experiments/__init__.py:346-349]() |
| `apply()` | Apply experiment changes to workspace | [dvc/repo/experiments/__init__.py:331-334]() |

Sources: [dvc/repo/experiments/__init__.py:43-105]()

**Initialization and SCM Requirements**

```mermaid
graph LR
    Repo["Repo instance"]
    Experiments["Experiments<br/>__init__(repo)"]
    SCMCheck{"config['core']<br/>['no_scm']?"}
    NoSCMError["raise NoSCMError"]
    ValidSCM["self.scm<br/>property"]
    EmptyCheck{"scm.no_commits?"}
    SCMError["raise SCMError"]
    Ready["Experiments Ready"]
    
    Repo --> Experiments
    Experiments --> SCMCheck
    SCMCheck -->|"True"| NoSCMError
    SCMCheck -->|"False"| ValidSCM
    ValidSCM --> EmptyCheck
    EmptyCheck -->|"True"| SCMError
    EmptyCheck -->|"False"| Ready
```

Sources: [dvc/repo/experiments/__init__.py:52-67]()

## Experiment Creation and Execution

Experiments are created by calling the `new()` method, which validates the experiment name, checks for conflicts, and enqueues the experiment to the appropriate queue backend. The execution flow depends on whether the experiment is run immediately or queued for later.

**Experiment Creation Flow**

```mermaid
graph TB
    Start["reproduce_one() or<br/>queue_one()"]
    New["new(queue, **kwargs)"]
    NameCheck{"name<br/>provided?"}
    CheckRef["check_ref_format()<br/>ExpRefInfo validation"]
    ForceCheck{"force=True<br/>or ref not exists?"}
    ExistError["raise<br/>ExperimentExistsError"]
    QueuePut["queue.put(*args, **kwargs)"]
    Entry["QueueEntry created"]
    
    Start --> New
    New --> NameCheck
    NameCheck -->|"Yes"| CheckRef
    NameCheck -->|"No"| QueuePut
    CheckRef --> ForceCheck
    ForceCheck -->|"No, exists"| ExistError
    ForceCheck -->|"Yes"| QueuePut
    QueuePut --> Entry
```

Sources: [dvc/repo/experiments/__init__.py:202-218]()

**Execution Modes**

The system supports three execution modes, each with different isolation and concurrency characteristics:

| Mode | Queue Class | Execution Location | Use Case |
|------|-------------|-------------------|----------|
| Workspace | `WorkspaceQueue` | Current working directory | Quick iterations, immediate feedback |
| TempDir | `TempDirQueue` | Isolated temporary directory | Safe execution without modifying workspace |
| Celery | `LocalCeleryQueue` | Background workers | Multiple parallel experiments |

Sources: [dvc/repo/experiments/__init__.py:79-97]()

**Workspace Execution Example**

```mermaid
sequenceDiagram
    participant User
    participant Experiments
    participant WorkspaceQueue
    participant WorkspaceExecutor
    participant Git
    participant DVC
    
    User->>Experiments: run(targets, tmp_dir=False)
    Experiments->>Experiments: queue_one(workspace_queue)
    Experiments->>WorkspaceQueue: put(**kwargs)
    Experiments->>Experiments: _reproduce_queue(workspace_queue)
    Experiments->>WorkspaceQueue: reproduce()
    WorkspaceQueue->>WorkspaceExecutor: init_git() & reproduce()
    WorkspaceExecutor->>DVC: dvc.reproduce(*args, **kwargs)
    WorkspaceExecutor->>Git: commit results to EXEC_BRANCH
    WorkspaceExecutor-->>Experiments: ExecutorResult(exp_hash, ref_info)
    Experiments->>User: results dict {exp_rev: exp_hash}
```

Sources: [dvc/repo/experiments/__init__.py:114-133](), [dvc/repo/experiments/executor/base.py:449-539]()

## Experiment Storage

Experiments are stored using Git's reference mechanism under the `refs/exps/` namespace. Each experiment is a Git commit that can be independently tracked, compared, and shared. The reference structure encodes the baseline commit and experiment name.

**Reference Structure**

```mermaid
graph TB
    RefsExps["refs/exps/"]
    BaselineRev["<baseline_sha>/"]
    ExpName["<experiment_name>"]
    ExpCommit["Git Commit<br/>experiment data"]
    
    RefsExps --> BaselineRev
    BaselineRev --> ExpName
    ExpName --> ExpCommit
    
    ExecNamespace["refs/exps/exec/"]
    ExecBaseline["EXEC_BASELINE<br/>baseline reference"]
    ExecBranch["EXEC_BRANCH<br/>active experiment"]
    ExecApply["EXEC_APPLY<br/>last applied exp"]
    
    ExecNamespace --> ExecBaseline
    ExecNamespace --> ExecBranch
    ExecNamespace --> ExecApply
```

Sources: [dvc/repo/experiments/refs.py]() (referenced in imports)

**ExpRefInfo Class**

The `ExpRefInfo` class encapsulates experiment reference information, providing methods to construct and parse experiment references:

```mermaid
classDiagram
    class ExpRefInfo {
        +baseline_sha: str
        +name: str
        +from_ref(ref: str) ExpRefInfo
        +__str__() str
    }
    
    class ExpReferences {
        EXPS_NAMESPACE = "refs/exps"
        EXEC_NAMESPACE = "refs/exps/exec"
        EXEC_BASELINE = "refs/exps/exec/EXEC_BASELINE"
        EXEC_BRANCH = "refs/exps/exec/EXEC_BRANCH"
        EXEC_APPLY = "refs/exps/exec/EXEC_APPLY"
    }
    
    ExpRefInfo --> ExpReferences: uses constants
```

Sources: [dvc/repo/experiments/refs.py:20-28]() (referenced in imports), [dvc/repo/experiments/__init__.py:20-29]()

**Stash System**

For queued and temporary experiments, DVC uses a Git stash-based system. Different stash references are used for different purposes:

| Stash Reference | Purpose | Location |
|----------------|---------|----------|
| `WORKSPACE_STASH` | Workspace and tempdir experiments (shared) | [dvc/repo/experiments/refs.py]() |
| `CELERY_STASH` | Queued Celery experiments | [dvc/repo/experiments/refs.py]() |
| `CELERY_FAILED_STASH` | Failed Celery experiments | [dvc/repo/experiments/refs.py]() |
| `APPLY_STASH` | Experiment apply operations | [dvc/repo/experiments/refs.py]() |

Sources: [dvc/repo/experiments/__init__.py:21-30]()

## Experiment Collection and Display

The collection system gathers experiment data from multiple sources (Git refs, stashes, caches) and presents it in a unified view. The `collect()` function is the entry point for gathering experiment states.

**Collection Architecture**

```mermaid
graph TB
    Collect["collect(repo, revs, ...)<br/>collect.py:268"]
    IterRevs["iter_revs()<br/>determine baseline commits"]
    
    CollectWorkspace["collect_rev(repo, 'workspace')"]
    CollectQueued["collect_queued(repo, baseline_revs)"]
    CollectActive["collect_active(repo, baseline_revs)"]
    CollectFailed["collect_failed(repo, baseline_revs)"]
    CollectSuccessful["collect_successful(repo, baseline_revs)"]
    
    ExpState["ExpState objects"]
    
    Collect --> IterRevs
    Collect --> CollectWorkspace
    Collect --> CollectQueued
    Collect --> CollectActive
    Collect --> CollectFailed
    Collect --> CollectSuccessful
    
    CollectWorkspace --> ExpState
    CollectQueued --> ExpState
    CollectActive --> ExpState
    CollectFailed --> ExpState
    CollectSuccessful --> ExpState
```

Sources: [dvc/repo/experiments/collect.py:268-334]()

**ExpState and SerializableExp**

Experiment data is represented using two key data structures:

```mermaid
classDiagram
    class ExpState {
        +rev: str
        +name: Optional[str]
        +data: Optional[SerializableExp]
        +error: Optional[SerializableError]
        +experiments: Optional[list[ExpRange]]
        +dumpd() dict
    }
    
    class SerializableExp {
        +rev: str
        +timestamp: Optional[datetime]
        +params: dict
        +metrics: dict
        +deps: dict
        +outs: dict
        +meta: dict
        +from_repo(repo, rev, ...) SerializableExp
        +contains_error: bool
    }
    
    class ExpRange {
        +revs: list[ExpState]
        +name: Optional[str]
        +executor: Optional[ExecutorState]
    }
    
    ExpState --> SerializableExp: contains
    ExpState --> ExpRange: may have children
    ExpRange --> ExpState: contains list of
```

Sources: [dvc/repo/experiments/serialize.py]() (referenced in imports), [dvc/repo/experiments/collect.py:1-68]()

**Collection Process with Caching**

```mermaid
graph TB
    CollectRev["collect_rev(repo, rev)"]
    WorkspaceCheck{"rev == 'workspace'<br/>or force?"}
    CacheCheck["cache.get(rev)"]
    CacheHit{"cached?"}
    ReturnCached["return ExpState<br/>with cached data"]
    
    CollectRevInner["_collect_rev(repo, rev)<br/>switch to rev and collect"]
    SerializeExp["SerializableExp.from_repo()"]
    CachePut["cache.put(data)"]
    ReturnFresh["return ExpState<br/>with fresh data"]
    
    CollectRev --> WorkspaceCheck
    WorkspaceCheck -->|"No"| CacheCheck
    WorkspaceCheck -->|"Yes"| CollectRevInner
    CacheCheck --> CacheHit
    CacheHit -->|"Yes"| ReturnCached
    CacheHit -->|"No"| CollectRevInner
    CollectRevInner --> SerializeExp
    SerializeExp --> CachePut
    CachePut --> ReturnFresh
```

Sources: [dvc/repo/experiments/collect.py:27-88]()

## Show and Tabulate Operations

The `show()` function displays experiments in tabular format, supporting filtering, sorting, and multiple output formats (table, CSV, JSON, Markdown).

**Show Operation Flow**

```mermaid
graph TB
    ShowCmd["dvc exp show"]
    ShowFunc["show(repo, ...)<br/>show.py:24"]
    CollectFunc["collect(repo, ...)<br/>collect.py:268"]
    ExpStates["list[ExpState]"]
    
    OutputCheck{"output format?"}
    TabulateFunc["tabulate(exp_states)<br/>show.py:52"]
    TabularData["TabularData + headers"]
    ShowExperiments["show_experiments()<br/>format and render"]
    TableDisplay["Rich table or CSV"]
    
    JSONFormat["format as JSON"]
    JSONOutput["JSON output"]
    
    ShowCmd --> ShowFunc
    ShowFunc --> CollectFunc
    CollectFunc --> ExpStates
    ExpStates --> OutputCheck
    OutputCheck -->|"table/csv"| TabulateFunc
    OutputCheck -->|"json"| JSONFormat
    TabulateFunc --> TabularData
    TabularData --> ShowExperiments
    ShowExperiments --> TableDisplay
    JSONFormat --> JSONOutput
```

Sources: [dvc/repo/experiments/show.py:24-49](), [dvc/commands/experiments/show.py:142-194]()

**Tabulate Process**

The `tabulate()` function converts experiment states into a tabular format with metrics, parameters, and dependencies:

```mermaid
graph LR
    ExpStates["ExpState list"]
    CollectNames["_collect_names()<br/>gather all metric/param names"]
    NormalizeHeaders["_normalize_headers()<br/>handle name collisions"]
    BuildRows["_build_rows()<br/>populate table cells"]
    TabularData["TabularData object"]
    DataHeaders["headers dict"]
    
    ExpStates --> CollectNames
    CollectNames --> NormalizeHeaders
    NormalizeHeaders --> BuildRows
    BuildRows --> TabularData
    NormalizeHeaders --> DataHeaders
```

Sources: [dvc/repo/experiments/show.py:52-109]()

**Table Structure**

| Column Category | Headers | Source |
|----------------|---------|--------|
| Metadata | Experiment, rev, typ, Created, parent, State, Executor | Fixed columns |
| Metrics | `metrics.yaml:metric_name` or `metric_name` | From experiment data |
| Parameters | `params.yaml:param_name` or `param_name` | From experiment data |
| Dependencies | Dependency file paths with hash values | From experiment data |

Sources: [dvc/repo/experiments/show.py:73-89]()

## Experiment Lifecycle Operations

**Common Operations Mapping**

| Operation | Entry Point | Purpose |
|-----------|-------------|---------|
| Run experiment | `experiments.run()` → `run.run()` | Execute pipeline with modified parameters |
| Queue experiment | `experiments.run(queue=True)` | Add experiment to queue for later execution |
| Show experiments | `experiments.show()` → `show.show()` | Display experiment comparison table |
| Apply experiment | `experiments.apply()` → `apply.apply()` | Apply experiment changes to workspace |
| Branch experiment | `experiments.branch()` → `branch.branch()` | Convert experiment to Git branch |
| Push experiments | `experiments.push()` → `push.push()` | Share experiments to Git remote |
| Pull experiments | `experiments.pull()` → `pull.pull()` | Fetch experiments from Git remote |
| Diff experiments | `experiments.diff()` → `diff.diff()` | Compare two experiments |
| Remove experiments | `experiments.remove()` → `remove.remove()` | Delete experiment references |

Sources: [dvc/repo/experiments/__init__.py:331-389]()

**Baseline Tracking**

Each experiment tracks its baseline commit (the commit from which it was derived):

```mermaid
graph TB
    GetBaseline["get_baseline(rev)"]
    CheckStash{"rev in<br/>stash_revs?"}
    ReturnStashBaseline["return entry.baseline_rev"]
    
    ExpRefsByRev["exp_refs_by_rev(scm, rev)"]
    CheckExpRef{"found exp ref?"}
    ReturnRefBaseline["return ref_info.baseline_sha"]
    
    ReturnNone["return None"]
    
    GetBaseline --> CheckStash
    CheckStash -->|"Yes"| ReturnStashBaseline
    CheckStash -->|"No"| ExpRefsByRev
    ExpRefsByRev --> CheckExpRef
    CheckExpRef -->|"Yes"| ReturnRefBaseline
    CheckExpRef -->|"No"| ReturnNone
```

Sources: [dvc/repo/experiments/__init__.py:271-289]()

## Error Handling and Failed Experiments

The system tracks failed experiments separately and can display them in experiment listings:

**Failed Experiment Tracking**

```mermaid
graph TB
    ExpExecution["Experiment execution"]
    Success{"execution<br/>successful?"}
    SuccessRef["commit to refs/exps/<baseline>/<name>"]
    SuccessStorage["Stored as successful"]
    
    FailedStash["CELERY_FAILED_STASH"]
    FailedStorage["Stored as failed"]
    CollectFailed["collect_failed()<br/>retrieves failed experiments"]
    
    ExpExecution --> Success
    Success -->|"Yes"| SuccessRef
    SuccessRef --> SuccessStorage
    Success -->|"No"| FailedStash
    FailedStash --> FailedStorage
    FailedStorage --> CollectFailed
```

Sources: [dvc/repo/experiments/collect.py:190-206](), [tests/func/experiments/test_show.py:216-243]()

**ExecutorInfo Status Tracking**

The `ExecutorInfo` class tracks experiment execution status through the `TaskStatus` enum:

| Status | Value | Meaning |
|--------|-------|---------|
| `PENDING` | 0 | Queued but not started |
| `PREPARING` | 1 | Setting up execution environment |
| `RUNNING` | 2 | Currently executing |
| `SUCCESS` | 3 | Completed successfully |
| `FAILED` | 4 | Execution failed |
| `CANCELED` | 5 | Execution canceled by user |
| `FINISHED` | 6 | Execution completed (legacy status) |

Sources: [dvc/repo/experiments/executor/base.py:53-61](), [dvc/repo/experiments/executor/base.py:63-108]()

---

