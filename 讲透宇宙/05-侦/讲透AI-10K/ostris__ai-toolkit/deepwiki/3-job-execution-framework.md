<!-- source: DeepWiki mcp.deepwiki.com · repo ostris/ai-toolkit · page 3 Job Execution Framework · fetched 2026-11-19 -->

# Job Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [info.py](info.py)
- [jobs/BaseJob.py](jobs/BaseJob.py)
- [jobs/TrainJob.py](jobs/TrainJob.py)
- [jobs/__init__.py](jobs/__init__.py)
- [jobs/process/BaseProcess.py](jobs/process/BaseProcess.py)
- [jobs/process/BaseTrainProcess.py](jobs/process/BaseTrainProcess.py)
- [jobs/process/__init__.py](jobs/process/__init__.py)
- [run.py](run.py)
- [toolkit/config.py](toolkit/config.py)
- [toolkit/job.py](toolkit/job.py)
- [toolkit/metadata.py](toolkit/metadata.py)

</details>



## Purpose and Scope

The Job Execution Framework provides the orchestration layer that translates user configuration into executable training, generation, or extraction workflows. This system manages the complete lifecycle from configuration loading to process execution and cleanup. The framework uses a factory pattern to instantiate jobs based on configuration type, and each job manages one or more processes that perform the actual work.

For details on configuration file structure and validation, see [Configuration System](#2). For information about specific training implementations, see [SDTrainer Implementation](#3.3) and [Training Loop and Gradient Flow](#3.4).

---

## System Architecture

The framework operates in three layers: **Job Layer** (orchestration and lifecycle management), **Process Layer** (workflow execution), and **Configuration Layer** (declarative specification).

### Natural Language to Code Mapping: Execution Flow
The following diagram bridges high-level execution concepts to specific code entities within the toolkit.

```mermaid
graph TB
    subgraph "Entry Layer"
        ["CLI Entry Point<br/>run.py:main()"] -- "calls" --> ["get_job()<br/>toolkit/job.py:6-35"]
        ["Web UI Entry<br/>Next.js Backend"] -- "calls" --> ["get_job()<br/>toolkit/job.py:6-35"]
    end
    
    subgraph "Job Factory Layer"
        ["get_job()<br/>toolkit/job.py:6-35"] -- "uses" --> ["get_config()<br/>toolkit/config.py:68-111"]
    end
    
    subgraph "Job Classes"
        ["BaseJob<br/>jobs/BaseJob.py"]
        ["TrainJob<br/>jobs/TrainJob.py:23-44"]
        ["ExtractJob<br/>jobs/ExtractJob.py"]
        ["GenerateJob<br/>jobs/GenerateJob.py"]
        ["ExtensionJob<br/>jobs/ExtensionJob.py"]
    end
    
    subgraph "Process Layer"
        ["load_processes()<br/>jobs/BaseJob.py:42-67"]
        ["BaseProcess<br/>jobs/process/BaseProcess.py:8-59"]
        ["BaseTrainProcess<br/>jobs/process/BaseTrainProcess.py:18-56"]
        ["BaseSDTrainProcess<br/>jobs/process/BaseSDTrainProcess.py"]
    end
    
    ["get_job()<br/>toolkit/job.py:6-35"] --> ["BaseJob<br/>jobs/BaseJob.py"]
    ["BaseJob<br/>jobs/BaseJob.py"] --> ["TrainJob<br/>jobs/TrainJob.py:23-44"]
    ["BaseJob<br/>jobs/BaseJob.py"] --> ["ExtractJob<br/>jobs/ExtractJob.py"]
    ["BaseJob<br/>jobs/BaseJob.py"] --> ["GenerateJob<br/>jobs/GenerateJob.py"]
    ["BaseJob<br/>jobs/BaseJob.py"] --> ["ExtensionJob<br/>jobs/ExtensionJob.py"]
    
    ["TrainJob<br/>jobs/TrainJob.py:23-44"] --> ["load_processes()<br/>jobs/BaseJob.py:42-67"]
    ["load_processes()<br/>jobs/BaseJob.py:42-67"] --> ["BaseProcess<br/>jobs/process/BaseProcess.py:8-59"]
    ["BaseProcess<br/>jobs/process/BaseProcess.py:8-59"] --> ["BaseTrainProcess<br/>jobs/process/BaseTrainProcess.py:18-56"]
    ["BaseTrainProcess<br/>jobs/process/BaseTrainProcess.py:18-56"] --> ["BaseSDTrainProcess<br/>jobs/process/BaseSDTrainProcess.py"]
```

**Job Factory Pattern**: The `get_job()` function examines the `job` field in configuration and instantiates the appropriate job class [toolkit/job.py:11-35](). Each job class inherits from `BaseJob` and implements `run()` and `cleanup()` methods [run.py:121-125]().

**Process Orchestration**: Jobs contain a list of processes (`self.process`) loaded via `load_processes()` [jobs/TrainJob.py:35](). This method dynamically loads process classes based on a `process_dict` mapping [jobs/TrainJob.py:12-20](). Each process is a self-contained execution unit with its own configuration and lifecycle hooks [jobs/process/BaseTrainProcess.py:18-56]().

**Sources**: [run.py:117-147](), [toolkit/job.py:6-35](), [jobs/TrainJob.py:12-44](), [jobs/process/BaseTrainProcess.py:18-56]()

---

## Job Types and Factory Pattern

The framework supports several primary job types, each optimized for different workflows:

| Job Type | Class | Purpose | Primary Processes |
|----------|-------|---------|-------------------|
| `train` | `TrainJob` | Model training and fine-tuning | `TrainVAEProcess`, `TrainSliderProcess`, `TrainReferenceProcess` |
| `extract` | `ExtractJob` | Extract LoRA/LoCon from models | `ExtractLoraProcess`, `ExtractLoconProcess` |
| `generate` | `GenerateJob` | Image/video generation | `GenerateProcess` |
| `extension` | `ExtensionJob` | Custom extension workflows | Dynamically loaded via extension registry |
| `mod` | `ModJob` | Model modification utilities | `ModRescaleLoraProcess` |

### Factory Implementation

The `get_job()` function implements the factory pattern by mapping the `job` key in the config to specific Job classes [toolkit/job.py:15-29]().

```mermaid
graph LR
    ["ConfigFile<br/>.yaml/.json"] --> ["get_config()<br/>toolkit/config.py:68"]
    ["get_config()<br/>toolkit/config.py:68"] --> ["Extract job field<br/>toolkit/job.py:14"]
    
    ["Extract job field<br/>toolkit/job.py:14"] --> ["TrainCheck"]
    ["TrainCheck"] -- "Yes" --> ["return TrainJob(config)<br/>jobs/TrainJob.py:23"]
    ["TrainCheck"] -- "No" --> ["ExtractCheck"]
    
    ["ExtractCheck"] -- "Yes" --> ["return ExtractJob(config)<br/>jobs/ExtractJob.py"]
    ["ExtractCheck"] -- "No" --> ["GenerateCheck"]
    
    ["GenerateCheck"] -- "Yes" --> ["return GenerateJob(config)<br/>jobs/GenerateJob.py"]
    ["GenerateCheck"] -- "No" --> ["ExtensionCheck"]
    
    ["ExtensionCheck"] -- "Yes" --> ["return ExtensionJob(config)<br/>jobs/ExtensionJob.py"]
    ["ExtensionCheck"] -- "No" --> ["ModCheck"]
    
    ["ModCheck"] -- "Yes" --> ["return ModJob(config)<br/>jobs/ModJob.py"]
    ["ModCheck"] -- "No" --> ["raise ValueError"]
```

**Sources**: [toolkit/job.py:6-35](), [jobs/TrainJob.py:12-20](), [jobs/process/__init__.py:1-15]()

---

## Job Lifecycle

Jobs follow a standardized lifecycle managed by the entry point `run.py`.

```mermaid
sequenceDiagram
    participant CLI as run.py:main()
    participant Factory as toolkit/job.py:get_job()
    participant Job as jobs/TrainJob.py
    participant Process as jobs/process/BaseTrainProcess.py
    
    CLI->>Factory: get_job(config_file, name)
    Factory->>Factory: get_config()<br/>Load & preprocess
    Factory->>Job: __init__(config)
    Job->>Job: load_processes()
    Job->>Process: __init__(process_id, job, config)
    Process->>Process: Initialize state<br/>(Tensorboard, Seed, etc.)
    Factory-->>CLI: Return job instance
    
    CLI->>Job: job.run()
    Job->>Process: process.run()
    Process->>Process: Execute workflow
    Process-->>Job: Complete
    Job-->>CLI: Complete
    
    CLI->>Job: job.cleanup()
    Job->>Job: Release resources
```

### Process Initialization

During initialization, train processes set up training seeds [jobs/process/BaseTrainProcess.py:33-39](), configure logging directories [jobs/process/BaseTrainProcess.py:48-74](), and store training configurations [jobs/process/BaseTrainProcess.py:50](). 

For details on process hierarchy and loading, see [Job Types and Process Loading](#3.1).

**Sources**: [run.py:117-126](), [jobs/process/BaseTrainProcess.py:18-50](), [jobs/TrainJob.py:23-36]()

---

## BaseSDTrainProcess Architecture

The `BaseSDTrainProcess` provides the core infrastructure for Stable Diffusion training tasks, including:
- **Accelerator Integration**: Uses `accelerate.Accelerator` for device management and mixed precision.
- **Component Setup**: Manages the `StableDiffusion` model instance, `NetworkConfig`, and `EmbeddingConfig`.
- **Gradient Management**: Handles gradient accumulation steps and tracking.
- **Config Handling**: Translates raw dictionary configs into typed dataclasses like `SampleConfig` and `LoggingConfig`.

For details on initialization and hooks, see [BaseSDTrainProcess Architecture](#3.2).

**Sources**: [jobs/process/BaseTrainProcess.py:18-56](), [jobs/process/__init__.py:1-15]()

---

## Error Handling and Recovery

The framework provides robust error handling with optional recovery for sequential batch job execution.

### Recovery Implementation

The CLI entry point in `run.py` implements graceful degradation via the `-r` or `--recover` flag [run.py:86-90](). If a job fails, the system attempts to call `on_error(e)` on the first process in the job's queue before either terminating or moving to the next job in the list [run.py:130-141]().

**Sources**: [run.py:86-90](), [run.py:127-147]()

---

## Summary of Execution Child Pages

- **[Job Types and Process Loading](#3.1)**: Deep dive into the `process_dict` dispatch and job hierarchy (`BaseJob`, `TrainJob`, `ExtensionJob`, etc.).
- **[BaseSDTrainProcess Architecture](#3.2)**: Details on initialization, overrideable hooks (model load, train loop), and the sample/save lifecycle.
- **[SDTrainer Implementation](#3.3)**: Specifics of the standard Stable Diffusion trainer, including text encoder caching and guidance loss.
- **[Training Loop and Gradient Flow](#3.4)**: The low-level step-by-step training mechanics: noise addition, forward pass, and backpropagation.

---

