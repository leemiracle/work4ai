# Page: SkillX Overview

# SkillX Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [__init__.py](__init__.py)
- [assets/overview.png](assets/overview.png)

</details>



**SkillX** is a fully automated framework designed to construct a reusable, plug-and-play skill knowledge base (KB) for LLM agents from their past experiences [README.md:27-28](). Instead of storing raw trajectories or loosely structured reflections, SkillX distills agent history into a structured three-level skill hierarchy that can be transferred across different base agents [README.md:29-35]().

The framework is designed to address the limitations of isolated learning and weak transferability in current agent architectures by providing a lightweight, itemized, and robust representation of experience [README.md:94-107]().

### The Three-Pillar Architecture

The SkillX pipeline is organized into three core stages that transform raw agent data into a refined knowledge base.

#### 1. Multi-Level Skill Extraction
SkillX transforms raw trajectories into a structured three-tier skill space:
*   **Planning Skills**: High-level task decomposition and step ordering [README.md:47]().
*   **Functional Skills**: Reusable multi-step tool-composition subroutines [README.md:48]().
*   **Atomic Skills**: Practical tool usage constraints and execution-oriented patterns [README.md:49]().

#### 2. Iterative Skill Refinement
To ensure the knowledge base remains high-quality and concise, SkillX performs:
*   **Skill Merging**: Consolidating redundant behaviors into single, comprehensive skills [README.md:60]().
*   **Quality Filtering**: Removing brittle, hallucinated, or non-portable skills [README.md:61]().
*   **Iterative Updates**: Modifying or keeping skills based on feedback across multiple epochs [README.md:62]().

#### 3. Exploratory Skill Expansion
SkillX proactively grows the library by identifying under-used or failure-prone tools, guiding environment exploration, and synthesizing new tasks to expand coverage beyond the initial training distribution [README.md:65-69]().

### Supported Benchmarks
SkillX is evaluated on and supports several challenging, long-horizon benchmarks:
*   **AppWorld**: User-interactive tasks involving complex app environments [README.md:35, 144]().
*   **BFCL-v3**: Berkeley Function Calling Leaderboard for tool usage [README.md:35, 145]().
*   **τ²-Bench**: A benchmark for tool-use agents in realistic scenarios [README.md:35, 146]().

### Codebase Conceptual Map

The following diagram bridges the high-level "Natural Language Space" (the tasks and plans) to the "Code Entity Space" (the classes and files that implement them).

**Figure 1: Knowledge Flow Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task Description"]
        Plan["Step-by-step Decomposition"]
    end

    subgraph "Code Entity Space"
        Trajectory["core/trajectory.py: Trajectory"]
        PlanSkill["core/skill.py: PlanSkill"]
        FuncSkill["core/skill.py: FunctionalSkill"]
        AtomicSkill["core/skill.py: AtomicSkill"]
        Library["core/skill.py: SkillLibrary"]
    end

    Task --> Trajectory
    Trajectory -- "PlanExtractor" --> PlanSkill
    PlanSkill --> Plan
    Trajectory -- "FunctionalSkillExtractor" --> FuncSkill
    Trajectory -- "AtomicSkillExtractor" --> AtomicSkill
    
    PlanSkill --> Library
    FuncSkill --> Library
    AtomicSkill --> Library
```
Sources: [__init__.py:10-21](), [README.md:45-50](), [README.md:114-119]()

### Repository Organization

The repository is structured to separate the core data models from the logic of extraction, refinement, and inference.

| Directory | Purpose |
| :--- | :--- |
| `core/` | Defines the foundational objects: `Skill`, `Trajectory`, and `SkillLibrary` [__init__.py:10-11](). |
| `extraction/` | Logic for distilling skills and plans from raw agent traces. |
| `filtering/` | Quality control modules to remove low-utility or invalid skills. |
| `clustering/` | Embedding-based grouping and LLM-driven merging of similar skills. |
| `expansion/` | Proactive exploration and task synthesis logic. |
| `inference/` | Retrieval and injection of skills into agent prompts at runtime. |
| `llm/` | The LLM client abstraction layer for model interactions. |
| `prompts/` | Registry of benchmark-specific prompt templates. |
| `skillx_db/` | The persistent storage for the generated skill knowledge bases. |

**Figure 2: Module Interaction Diagram**
```mermaid
graph LR
    subgraph "Input Processing"
        [TrajectoryLoader] --> [core/trajectory.py]
    end

    subgraph "The Pipeline"
        [core/trajectory.py] --> [extraction/skill_extractor.py]
        [extraction/skill_extractor.py] --> [filtering/pipeline.py]
        [filtering/pipeline.py] --> [clustering/merger.py]
    end

    subgraph "Output & Usage"
        [clustering/merger.py] --> [core/skill.py: SkillLibrary]
        [core/skill.py: SkillLibrary] --> [inference/retriever.py]
        [inference/retriever.py] --> [inference/benchmarks/]
    end
```
Sources: [README.md:52-57](), [README.md:112-130]()

### Next Steps

For more detailed information on specific parts of the SkillX framework, please refer to the following child pages:

*   **[Getting Started & Configuration](#1.1)**: Learn how to install the package and configure the `Settings` dataclass for different benchmarks and models.
*   **[Repository Structure & Module Map](#1.2)**: A deep dive into every directory and the public API surface defined in `__init__.py`.

---

# Page: Getting Started & Configuration

# Getting Started & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/__init__.py](config/__init__.py)
- [config/settings.py](config/settings.py)

</details>



SkillX is an automated framework designed to transform raw agent trajectories into a structured, hierarchical skill knowledge base (KB). This page covers the initial setup, installation, and the comprehensive configuration system that governs the extraction, refinement, and expansion pipelines.

## Installation and Setup

SkillX requires a Python environment and access to LLM APIs (e.g., OpenAI-compatible endpoints). The framework is designed to be plug-and-play across different agentic benchmarks.

### Prerequisites
- Python 3.9+
- OpenAI API Key (or compatible provider for models like `gpt-4.1` or `Qwen3`)
- Benchmark-specific environments (AppWorld, BFCL, or τ²-Bench) if running end-to-end evaluations.

### Installation Steps
1. **Clone the repository**:
   ```bash
   git clone https://github.com/zjunlp/SkillX.git
   cd SkillX
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment**:
   Create a `.env` file or export variables directly to configure the system behavior.

Sources: [README.md:20-23](), [README.md:27-35]()

---

## Configuration System

SkillX uses a centralized configuration architecture managed by the `Settings` dataclass. This system ensures that parameters for LLMs, embeddings, and clustering are consistent across all modules.

### The Settings Singleton
The configuration is accessed via a global singleton pattern. The `get_settings()` function initializes the `Settings` object, primarily by reading from environment variables via `Settings.from_env()`.

**Data Flow: Configuration Initialization**
The following diagram illustrates how configuration values flow from the environment into the code entities that consume them.

| Title: Configuration Initialization Flow |
| :--- |
| ```mermaid
graph TD
    ENV["Environment Variables"] -->|os.getenv| FROM_ENV["Settings.from_env()"]
    FROM_ENV -->|instantiates| SETTINGS["Settings (dataclass)"]
    SETTINGS -->|provides| GET_SETTINGS["get_settings()"]
    
    subgraph "Global Configuration"
        SETTINGS
        GET_SETTINGS
    end

    GET_SETTINGS -->|configures| LLM_CLIENT["llm.client.LLM"]
    GET_SETTINGS -->|configures| EXTRACTOR["extraction.skill_extractor.FunctionalSkillExtractor"]
    GET_SETTINGS -->|configures| CLUSTERER["clustering.dbscan.DBSCANClustering"]
``` |

Sources: [config/settings.py:8-92](), [config/__init__.py:1-6]()

### Key Configuration Knobs

The `Settings` class is composed of several sub-configs that define the behavior of the SkillX pipeline:

#### 1. Global Settings
These define the environment and base model used for extraction and refinement.
- `benchmark`: The target benchmark. Supported: `appworld`, `bfcl`, `tau2bench` [config/settings.py:39-40]().
- `default_model`: The primary LLM used for extraction logic (default: `gpt-4.1-2025-04-14`) [config/settings.py:43]().
- `log_level`: Standard logging level (e.g., `INFO`, `DEBUG`) [config/settings.py:59]().

#### 2. EmbeddingConfig
Used by the `SkillRetriever` and `DBSCANClustering` for similarity calculations.
- `model`: The embedding model, typically `Qwen3-Embedding-8B` [config/settings.py:11]().
- `index_type`: The vector search index, defaults to `FAISS-HNSW` [config/settings.py:12]().
- `similarity_threshold`: The cosine similarity cutoff for retrieval (default: `0.45`) [config/settings.py:13]().

#### 3. ClusteringConfig
Governs the `SkillMerger` process by grouping similar extracted skills.
- `eps`: The distance threshold for DBSCAN. Calculated as `1 - cosine_similarity_threshold`. Default is `0.10` (representing 0.90 similarity) [config/settings.py:20]().
- `min_samples`: Minimum skills required to form a cluster [config/settings.py:21]().

#### 4. ExtractionConfig
Controls the throughput and reliability of the extraction pipeline.
- `batch_size`: Number of trajectories processed in one async batch [config/settings.py:28]().
- `max_concurrent`: Semaphore limit for concurrent LLM calls [config/settings.py:29]().
- `filter_threshold`: Confidence threshold for the filtering stage (default: `0.999`) [config/settings.py:31]().

Sources: [config/settings.py:9-35]()

---

## Supported Benchmarks

SkillX is validated on three primary benchmarks, each representing different challenges in agentic tool-use and long-horizon planning.

| Benchmark | Focus | SkillX Role |
| :--- | :--- | :--- |
| **AppWorld** | Multi-app interaction (Spotify, Venmo, etc.) | High-level planning and cross-app data flow skills. |
| **BFCL-v3** | Berkeley Function Calling Leaderboard | Precise tool parameterization and atomic usage patterns. |
| **τ²-Bench** | User-interactive tool-use | Handling verbose feedback and interactive refinement. |

**Code Entity Mapping: Benchmark Integration**
The following diagram shows how the `benchmark` configuration setting routes logic to specific code entities.

| Title: Benchmark-Specific Logic Routing |
| :--- |
| ```mermaid
graph LR
    CFG["Settings.benchmark"] -->|routes to| REG["prompts.registry.PromptRegistry"]
    CFG -->|instantiates| AGENT_FACTORY["inference.benchmarks.AgentFactory"]
    
    subgraph "Benchmark Implementations"
        AGENT_FACTORY -->|creates| AW_AGENT["inference.benchmarks.AppWorldAgent"]
        AGENT_FACTORY -->|creates| BF_AGENT["inference.benchmarks.BFCLAgent"]
        AGENT_FACTORY -->|creates| T2_AGENT["inference.benchmarks.Tau2BenchAgent"]
    end

    subgraph "Prompt Sets"
        REG -->|loads| AW_PROMPTS["prompts.appworld"]
        REG -->|loads| BF_PROMPTS["prompts.bfcl"]
        REG -->|loads| T2_PROMPTS["prompts.tau2bench"]
    end
``` |

Sources: [README.md:134-146](), [config/settings.py:39-40](), [config/settings.py:64-68]()

---

## Environment Variables Reference

You can override any setting using environment variables. The mapping is handled in `Settings.from_env()` [config/settings.py:71-80]().

| Environment Variable | Settings Field | Default Value |
| :--- | :--- | :--- |
| `SKILLX_BENCHMARK` | `benchmark` | `appworld` |
| `SKILLX_MODEL` | `default_model` | `gpt-4.1-2025-04-14` |
| `SKILLX_OUTPUT_DIR` | `output_dir` | `./output` |
| `SKILLX_LOG_LEVEL` | `log_level` | `INFO` |
| `SKILLX_VERBOSE` | `verbose` | `true` |

Sources: [config/settings.py:71-80]()

---

# Page: Repository Structure & Module Map

# Repository Structure & Module Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__init__.py](__init__.py)
- [core/__init__.py](core/__init__.py)
- [pipeline.py](pipeline.py)

</details>



This page provides a technical overview of the SkillX codebase, detailing the organization of its modules and the data flow between them. SkillX is architected as a modular pipeline for extracting, refining, and expanding agent skills from interaction trajectories.

## Overview of Directory Structure

The repository is organized into functional modules that correspond to specific stages of the skill library construction lifecycle.

| Directory | Responsibility | Key Components |
|:---|:---|:---|
| `core/` | Foundational data models | `Skill`, `Trajectory`, `SkillLibrary` |
| `extraction/` | Logic for deriving skills from raw data | `PlanExtractor`, `FunctionalSkillExtractor` |
| `filtering/` | Quality control and validation | `TwoStageFilterPipeline`, `ToolSchemaFilter` |
| `clustering/` | Grouping similar skills for consolidation | `DBSCANClustering`, `SkillMerger` |
| `expansion/` | Proactive discovery of new skills | `ExperienceGuidedExplorer`, `TaskSynthesizer` |
| `inference/` | Runtime skill retrieval and application | `SkillRetriever`, `PlanRewriter` |
| `llm/` | LLM abstraction and communication | `LLM` client, retry logic |
| `prompts/` | Centralized prompt management | `PromptRegistry`, benchmark-specific templates |
| `skillx_db/` | Persistent storage for generated libraries | `plan.json`, `func_atomic_skills.json` |
| `utils/` | Shared technical utilities | `AsyncBatchProcessor`, structured logging |

**Sources:** [__init__.py:1-21](), [core/__init__.py:1-14]()

---

## Package Entry Point and Public API

The root `__init__.py` defines the public API surface of the SkillX package. It exposes the primary data structures used throughout the pipeline, allowing external scripts to interface with the core logic without navigating the internal directory hierarchy.

### Publicly Exposed Classes
- **`Skill`**: The base class for all skill types (Plan, Functional, Atomic) [__init__.py:10-14]().
- **`SkillLibrary`**: The container for managing, querying, and persisting collections of skills [__init__.py:10-18]().
- **`Trajectory`**: The representation of a raw agent interaction session [__init__.py:11-19]().
- **`TrajectoryStep`**: An individual turn within a trajectory, containing actions and observations [__init__.py:11-20]().

**Sources:** [__init__.py:1-21]()

---

## Module Map: From Trajectories to Skill Library

The following diagram maps the high-level system components to their corresponding code entities, illustrating how data flows from "Natural Language Space" (User Tasks) into "Code Entity Space" (Structured Skills).

### Data Flow & Module Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task (Task ID)"]
        RawTraj["Raw Trajectories (JSONL)"]
    end

    subgraph "Code Entity Space: SkillX Pipeline"
        TL["TrajectoryLoader (data/io.py)"]
        PE["PlanExtractor (extraction/plan_extractor.py)"]
        FE["FunctionalSkillExtractor (extraction/skill_extractor.py)"]
        DB["DBSCANClustering (clustering/dbscan.py)"]
        SM["SkillMerger (clustering/merger.py)"]
        FIL["TwoStageFilterPipeline (filtering/pipeline.py)"]
    end

    subgraph "Persistence: skillx_db/"
        PLIB["plan.json (SkillLibrary)"]
        SLIB["func_atomic_skills.json (SkillLibrary)"]
    end

    RawTraj --> TL
    TL -->|Trajectory Objects| PE
    PE -->|PlanSkill| PLIB
    PE --> FE
    FE -->|FunctionalSkill| DB
    DB --> SM
    SM --> FIL
    FIL -->|Refined Skills| SLIB
```
**Sources:** [__init__.py:10-21](), [core/skill.py:1-100](), [core/trajectory.py:1-50]()

---

## Component Details

### 1. Core Models (`core/`)
The `core` module defines the schema for all data flowing through the system.
- **`skill.py`**: Implements `Skill` and its subclasses. Every skill follows a 5-key schema: `name`, `document`, `content`, `tools`, and `metadata` [core/skill.py:1-100]().
- **`trajectory.py`**: Defines `Trajectory` and `TrajectoryStep`, which encapsulate the raw history of tool calls and environment responses [core/trajectory.py:1-50]().

### 2. Extraction & Refinement (`extraction/`, `clustering/`, `filtering/`)
These modules transform trajectories into a clean knowledge base.
- **Extraction**: `PlanExtractor` converts successful trajectories into high-level plans, while `FunctionalSkillExtractor` modularizes specific steps into reusable Pythonic functions [extraction/skill_extractor.py:1-80]().
- **Refinement**: Skills are clustered using `DBSCANClustering` based on embeddings from `EmbeddingService` [clustering/dbscan.py:1-40](). Overlapping skills are consolidated by the `SkillMerger` using LLM reasoning [clustering/merger.py:1-60]().

### 3. Expansion (`expansion/`)
This module enables proactive learning. The `ExperienceGuidedExplorer` uses a specialized system prompt to guide the agent toward unexplored APIs or previously failed tasks [pipeline.py:7-117]().

### 4. LLM & Prompts (`llm/`, `prompts/`)
The `llm/` directory contains the `LLM` client, which handles `ChatOpenAI` invocations with built-in retry logic and token management [llm/client.py:1-50](). The `prompts/` directory serves as a centralized registry for benchmark-specific templates (e.g., AppWorld vs. BFCL) [prompts/registry.py:1-30]().

---

## Infrastructure: Async and Persistence

SkillX is designed for high-throughput processing of large trajectory datasets.

### Async Processing Architecture
```mermaid
graph LR
    subgraph "utils/async_utils.py"
        ABP["AsyncBatchProcessor"]
        SEM["Semaphore (max_concurrent)"]
    end

    subgraph "Task Execution"
        EXT["Extraction Tasks"]
        FILT["Filtering Tasks"]
        MERGE["Merging Tasks"]
    end

    EXT --> ABP
    FILT --> ABP
    MERGE --> ABP
    ABP --> SEM
    SEM --> LLM["LLM Client (llm/client.py)"]
```

### Persistence Layer (`skillx_db/`)
The `skillx_db/` directory is the standard output location for the pipeline. It typically follows an iterative structure (e.g., `vanilla-iter1/`), containing:
- `plan.json`: A `SkillLibrary` containing `PlanSkill` objects mapped to task descriptions.
- `func_atomic_skills.json`: A `SkillLibrary` containing `FunctionalSkill` and `AtomicSkill` objects.

**Sources:** [__init__.py:1-21](), [pipeline.py:120-171]()

---

# Page: Core Data Models

# Core Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/skill.py](core/skill.py)
- [core/trajectory.py](core/trajectory.py)
- [data/schemas.py](data/schemas.py)

</details>



This page provides an overview of the foundational data structures that power the SkillX pipeline. These models ensure a consistent data flow from raw agent trajectories to a structured, reusable Skill Knowledge Base (KB).

The SkillX architecture relies on three primary data abstractions:
1.  **Trajectory**: The raw history of an agent's interaction with an environment.
2.  **Skill**: A modularized unit of capability extracted from trajectories.
3.  **SkillLibrary**: A centralized container for managing, querying, and persisting skills.

### Data Flow Overview

The following diagram illustrates how these entities transition from the "Natural Language Space" (user tasks and descriptions) to the "Code Entity Space" (structured Python objects and executable skill content).

**Diagram: SkillX Data Entity Transitions**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task Description"]
        Doc["Skill Documentation"]
    end

    subgraph "Code Entity Space"
        Trajectory["Trajectory Class"]
        TStep["TrajectoryStep Class"]
        TCall["ToolCall Class"]
        Skill["Skill Base Class"]
        FSkill["FunctionalSkill Class"]
        ASkill["AtomicSkill Class"]
        PSkill["PlanSkill Class"]
        SLib["SkillLibrary Class"]
    end

    Task -->|Input| Trajectory
    Trajectory -->|Contains| TStep
    TStep -->|Contains| TCall
    
    Trajectory -->|Extracted into| PSkill
    TStep -->|Refined into| FSkill
    TStep -->|Refined into| ASkill

    FSkill --|> Skill
    ASkill --|> Skill

    PSkill -->|Stored in| SLib
    FSkill -->|Stored in| SLib
    ASkill -->|Stored in| SLib
    
    Doc -->|Field in| Skill
```
**Sources:** [core/trajectory.py:8-117](), [core/skill.py:56-192](), [core/skill.py:194-206]()

---

## Skill Models: Skill, FunctionalSkill, AtomicSkill, PlanSkill, SkillLibrary

The `Skill` class is the fundamental unit of knowledge in SkillX. It uses a unified **5-key schema** to represent both complex procedures and tool-centric examples.

*   **Skill Subtypes**:
    *   `FunctionalSkill`: Contains Python-like implementation code for step-based logic (e.g., pagination, filtering) [core/skill.py:119-134]().
    *   `AtomicSkill`: Contains tool usage examples and descriptions for tool-centric environments like τ²-Bench [core/skill.py:136-156]().
    *   `PlanSkill`: High-level step-by-step plans for specific tasks [core/skill.py:157-192]().
*   **SkillLibrary**: Acts as the primary interface for the Skill KB, providing methods to `add_skill`, `query_similar`, and `save` the library to disk [core/skill.py:194-216]().

For details, see [Skill Models: Skill, FunctionalSkill, AtomicSkill, PlanSkill, SkillLibrary](#2.1).

**Sources:** [core/skill.py:1-192]()

---

## Trajectory Models: Trajectory, TrajectoryStep, ToolCall, TrajectoryBatch

Trajectories are the primary input to the SkillX pipeline. They represent the full history of an agent's attempt to solve a task.

*   **Hierarchy**: A `Trajectory` consists of multiple `TrajectoryStep` objects, which in turn may contain multiple `ToolCall` instances [core/trajectory.py:9-90]().
*   **Evaluation**: Each trajectory carries a `reward` (0.0 to 1.0). The pipeline typically filters for successful trajectories (`reward > 0.999`) to extract high-quality skills [core/trajectory.py:126-128]().
*   **Grouping**: The `TrajectoryBatch` class groups multiple attempts (both successful and failed) for the same `task_id`, allowing the extraction logic to compare different approaches [core/trajectory.py:180-216]().

For details, see [Trajectory Models: Trajectory, TrajectoryStep, ToolCall, TrajectoryBatch](#2.2).

**Sources:** [core/trajectory.py:1-216]()

---

## Data I/O: Loaders, Exporters, and Schemas

To ensure data integrity across the pipeline, SkillX utilizes structured loaders and validation schemas.

*   **Validation**: The `SkillSchema`, `PlanSchema`, and `SkillLibrarySchema` in `data/schemas.py` enforce field requirements and format constraints (e.g., ensuring plans contain `# step` markers) [data/schemas.py:9-111]().
*   **Serialization**: Models include `to_dict()` and `from_dict()` methods to facilitate JSON/JSONL serialization for persistence in the `skillx_db/` directory [core/skill.py:76-98](), [core/trajectory.py:92-117]().

For details, see [Data I/O: Loaders, Exporters, and Schemas](#2.3).

**Sources:** [data/schemas.py:1-149](), [core/skill.py:76-107]()

---

## Model Relationships

The relationship between the code entities and the pipeline stages is centered around the transition from raw logs to validated knowledge.

**Diagram: Pipeline Data Flow**
```mermaid
graph LR
    subgraph "Input Layer"
        JSONL[".jsonl files"]
        T_Loader["TrajectoryLoader"]
    end

    subgraph "Processing Layer"
        T_Obj["Trajectory Object"]
        T_Batch["TrajectoryBatch"]
    end

    subgraph "Output Layer"
        S_Lib["SkillLibrary"]
        S_Schema["SkillLibrarySchema"]
        DB["skillx_db/"]
    end

    JSONL --> T_Loader
    T_Loader --> T_Obj
    T_Obj --> T_Batch
    T_Batch -->|"Extraction/Refinement"| S_Lib
    S_Lib --> S_Schema
    S_Schema -->|"Serialization"| DB
```
**Sources:** [core/trajectory.py:180-216](), [data/schemas.py:67-149](), [core/skill.py:194-216]()

---

# Page: Skill Models: Skill, FunctionalSkill, AtomicSkill, PlanSkill, SkillLibrary

# Skill Models: Skill, FunctionalSkill, AtomicSkill, PlanSkill, SkillLibrary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/__init__.py](core/__init__.py)
- [core/skill.py](core/skill.py)
- [data/schemas.py](data/schemas.py)

</details>



This page provides a detailed technical reference for the skill data models in SkillX. These models form the core representation of agent capabilities, ranging from high-level task plans to granular, tool-specific implementations. All skill models are defined in `core/skill.py` and are validated against schemas in `data/schemas.py`.

## The Unified Skill Hierarchy

SkillX utilizes a unified hierarchy for managing different types of procedural knowledge. While `PlanSkill` handles high-level task decomposition, the `Skill` base class and its derivatives (`FunctionalSkill`, `AtomicSkill`) follow a standardized **5-key schema** to ensure interoperability across the extraction, refinement, and inference pipelines [core/skill.py:3-9]().

### Unified 5-Key Schema
| Key | Description |
| :--- | :--- |
| `name` | The identifier for the skill (e.g., a descriptive name or tool name) [core/skill.py:70](). |
| `document` | Natural language description including functionality, parameters, and outputs [core/skill.py:71](). |
| `content` | The "body" of the skill: Python-like code for functional skills or usage examples for atomic skills [core/skill.py:72](). |
| `tools` | A list of underlying API/tool identifiers invoked by this skill [core/skill.py:73](). |
| `metadata` | An instance of `SkillMetadata` containing lifecycle and provenance info [core/skill.py:74](). |

### Code Entity Relationship Diagram
This diagram illustrates how natural language concepts are mapped to specific Python classes and their attributes within the codebase.

Title: Mapping Natural Language to Code Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Task Strategy"]
        B["Reusable Logic"]
        C["Tool Documentation"]
    end

    subgraph "Code Entity Space (core/skill.py)"
        A --> PS["PlanSkill class"]
        B --> FS["FunctionalSkill class"]
        C --> AS["AtomicSkill class"]

        PS -- "task string" --> PS_T["task attribute"]
        PS -- "step list" --> PS_P["plan attribute"]
        
        FS -- "Python code" --> FS_C["content attribute"]
        AS -- "Usage examples" --> AS_C["content attribute"]
        
        FS -- "5-key schema" --> S_BASE["Skill base class"]
        AS -- "5-key schema" --> S_BASE
    end
```
Sources: [core/skill.py:57-156](), [core/skill.py:158-191]()

---

## Skill Subtypes

### 1. PlanSkill
`PlanSkill` represents a high-level blueprint for solving a specific natural language task. Unlike the 5-key skills, it focuses on the mapping between a `task` string and a multi-step `plan` [core/skill.py:158-166]().
*   **Key Method**: `get_steps()` parses the plan string into individual lines prefixed with `# step` [core/skill.py:183-190]().

### 2. FunctionalSkill
Used primarily in benchmarks like AppWorld and BFCL, these skills encapsulate modular, reusable Python-like logic.
*   **Implementation**: Inherits from `Skill` and enforces `skill_type = "functional"` in `__post_init__` [core/skill.py:119-134]().
*   **Content**: Typically contains loops, conditional logic, and multiple tool calls (e.g., a "fetch-filter-act" pattern) [core/skill.py:123-127]().

### 3. AtomicSkill
Designed for tool-centric extraction (e.g., τ²-Bench), these focus on the nuances of a single primary tool.
*   **Implementation**: Inherits from `Skill` and enforces `skill_type = "atomic"` [core/skill.py:136-152]().
*   **Content**: Contains detailed natural language descriptions of usage scenarios and example tool invocations [core/skill.py:140-141]().

---

## SkillMetadata
The `SkillMetadata` class tracks the provenance and lifecycle of a skill, which is critical for the iterative refinement process.

| Field | Type | Description |
| :--- | :--- | :--- |
| `skill_type` | `Literal` | Either "functional" or "atomic" [core/skill.py:20](). |
| `source_tasks` | `List[str]` | The original task IDs/queries that triggered the extraction [core/skill.py:21](). |
| `cluster_id` | `Optional[int]` | Assigned during the `DBSCANClustering` phase [core/skill.py:23](). |
| `extraction_epoch`| `int` | The iteration (1, 2, 3...) in which the skill was created [core/skill.py:24](). |

Sources: [core/skill.py:18-41]()

---

## SkillLibrary: The Knowledge Container

The `SkillLibrary` is the primary container for managing the Skill Knowledge Base (KB). It organizes skills into three internal registries: `planning`, `functional`, and `atomic` [core/skill.py:194-205]().

### Implementation Logic
The library provides methods for CRUD operations and persistence:
*   **Addition**: `add_plan`, `add_functional_skill`, and `add_atomic_skill` methods handle categorized insertion [core/skill.py:215-235]().
*   **Querying**: `get_skill_by_name` searches through both functional and atomic lists [core/skill.py:240-248]().
*   **Persistence**: Uses `to_dict` and `from_dict` to interface with the `SkillLibraryExporter` and `SkillLibraryLoader` [core/skill.py:260-300]().

### Data Flow Diagram
This diagram shows how data flows through the `SkillLibrary` during the SkillX lifecycle.

Title: SkillLibrary Data Flow and Persistence
```mermaid
graph LR
    subgraph "Input Sources"
        PE["PlanExtractor"]
        FE["FunctionalSkillExtractor"]
        AE["AtomicSkillExtractor"]
    end

    subgraph "SkillLibrary (core/skill.py)"
        LIB["SkillLibrary Instance"]
        LIB_P["planning: Dict"]
        LIB_F["functional: List"]
        LIB_A["atomic: List"]
    end

    subgraph "Persistence (skillx_db/)"
        DB_P["plan.json"]
        DB_S["func_atomic_skills.json"]
    end

    PE -- "add_plan()" --> LIB_P
    FE -- "add_functional_skill()" --> LIB_F
    AE -- "add_atomic_skill()" --> LIB_A

    LIB_P -- "SkillLibraryExporter" --> DB_P
    LIB_F -- "SkillLibraryExporter" --> DB_S
    LIB_A -- "SkillLibraryExporter" --> DB_S
```
Sources: [core/skill.py:194-235](), [data/schemas.py:67-125]()

---

## Data Validation and Schemas
To ensure the integrity of the Skill KB, SkillX uses `SkillSchema`, `PlanSchema`, and `SkillLibrarySchema` in `data/schemas.py`.

*   **`SkillSchema.validate()`**: Ensures that `name`, `document`, and `content` are non-empty, and at least one tool is associated with the skill [data/schemas.py:18-39]().
*   **`PlanSchema.validate()`**: Verifies that the plan contains the required `# step` markers [data/schemas.py:49-63]().
*   **`SkillLibrarySchema.validate()`**: Performs a recursive validation across all functional and atomic skills stored in the library [data/schemas.py:81-111]().

Sources: [data/schemas.py:1-149]()

---

# Page: Trajectory Models: Trajectory, TrajectoryStep, ToolCall, TrajectoryBatch

# Trajectory Models: Trajectory, TrajectoryStep, ToolCall, TrajectoryBatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/trajectory.py](core/trajectory.py)
- [data/exporters.py](data/exporters.py)
- [data/loaders.py](data/loaders.py)

</details>



In the SkillX pipeline, **Trajectories** represent the raw interaction data between an agent and its environment. These models serve as the primary input for the extraction pillar, where successful trajectories are mined for plans and functional skills, while failed or incomplete trajectories are analyzed for atomic skill discovery.

### Data Model Overview

The trajectory models are defined in `core/trajectory.py` using Python dataclasses. They follow a hierarchical structure: a `Trajectory` consists of multiple `TrajectoryStep` objects, which may contain one or more `ToolCall` instances.

#### Relationship Diagram: Natural Language to Code Entities

The following diagram illustrates how raw agent interactions (Natural Language and Tool Actions) are mapped to specific code entities within the `core/trajectory.py` module.

"Natural Language Space to Code Entity Space Mapping"
```mermaid
graph TD
    subgraph "Natural Language & Interaction Space"
        A["User Query / Task Description"]
        B["Assistant Response / Thought"]
        C["API Call / Action"]
        D["Environment Feedback"]
    end

    subgraph "Code Entity Space (core/trajectory.py)"
        T["Trajectory"]
        TS["TrajectoryStep"]
        TC["ToolCall"]
    end

    A -->|mapped to| T
    B -->|role: 'assistant'| TS
    C -->|contained in| TC
    D -->|role: 'tool'| TS
    TC -->|member of| TS
    TS -->|ordered list in| T
```
**Sources:** [core/trajectory.py:8-188]()

---

### Core Classes

#### ToolCall
The `ToolCall` class represents a specific invocation of an external tool or API.
*   **Fields**:
    *   `id`: Unique identifier for the tool call [core/trajectory.py:11]().
    *   `name`: The name of the function or API being called [core/trajectory.py:12]().
    *   `arguments`: A dictionary of parameters passed to the tool [core/trajectory.py:13]().
    *   `requestor`: Defaults to `"assistant"` [core/trajectory.py:14]().

#### TrajectoryStep
Represents a single turn in the conversation. It encapsulates the role of the speaker and the content of the message.
*   **Roles**: Can be `"system"`, `"user"`, `"assistant"`, or `"tool"` [core/trajectory.py:41]().
*   **Tool Integration**: If the role is `"assistant"`, it may contain a list of `ToolCall` objects. If the role is `"tool"`, it contains the `tool_call_id` to link back to the request [core/trajectory.py:43-44]().

#### Trajectory
The top-level container for a complete task execution.
*   **Key Fields**:
    *   `trajectory_id`, `task_id`, `benchmark`: Metadata for tracking and filtering [core/trajectory.py:84-86]().
    *   `user_task`: The original natural language instruction [core/trajectory.py:87]().
    *   `steps`: An ordered list of `TrajectoryStep` objects [core/trajectory.py:88]().
    *   `reward`: A float (typically 0.0 to 1.0) indicating task success [core/trajectory.py:89]().
*   **Key Methods**:
    *   `is_successful(threshold)`: Returns `True` if the reward exceeds the threshold (default 0.999) [core/trajectory.py:126-128]().
    *   `get_step_pairs()`: Returns pairs of `(assistant_action, tool_response)`, which is critical for functional skill extraction [core/trajectory.py:159-174]().
    *   `get_all_tools_used()`: Extracts a set of tool names, used in omission-based atomic skill extraction [core/trajectory.py:138-149]().

**Sources:** [core/trajectory.py:9-179]()

---

### Grouping and Batching

To facilitate multi-trajectory analysis (e.g., comparing a successful attempt with a failed one for the same task), SkillX uses the `TrajectoryBatch` class and helper functions.

#### TrajectoryBatch
A container that groups trajectories by their `task_id`.
*   **Attributes**: Separates trajectories into `successful` and `failed` lists [core/trajectory.py:185-186]().
*   **Utility**: `get_shortest_successful()` allows the extraction pipeline to prioritize the most efficient solution for a task [core/trajectory.py:197-201]().

#### Trajectory Processing Flow

"Trajectory Data Flow"
```mermaid
graph LR
    subgraph "Input Processing"
        JSONL["JSONL File"] -->|TrajectoryLoader.load| RawDicts["List[Dict]"]
        RawDicts -->|Trajectory.from_dict| TrajObjs["List[Trajectory]"]
    end

    subgraph "Batching Logic"
        TrajObjs -->|group_trajectories_by_task| Grouped["Dict[task_id, TrajectoryBatch]"]
    end

    subgraph "Pipeline Consumers"
        Grouped -->|Plan Extraction| PE["PlanExtractor"]
        Grouped -->|Atomic Extraction| AE["AtomicSkillExtractor"]
    end
```
**Sources:** [core/trajectory.py:181-236](), [data/loaders.py:14-117]()

---

### Data I/O and Serialization

Trajectories are typically stored in JSONL or JSON formats. The `TrajectoryLoader` in `data/loaders.py` provides robust methods to handle these files.

| Method | Description |
| :--- | :--- |
| `load_jsonl(path)` | Reads a line-delimited JSON file into raw dictionaries [data/loaders.py:18-35](). |
| `filter_by_reward(trajectories, threshold)` | Filters out trajectories that do not meet the success criteria [data/loaders.py:87-111](). |
| `to_trajectory_objects(data)` | Factory method to convert raw dictionaries into `Trajectory` dataclass instances [data/loaders.py:114-116](). |

The `Trajectory` class itself provides `to_dict()` and `from_dict()` methods to ensure compatibility with different benchmark schemas (e.g., handling both `task_history` and `trajectory` keys) [core/trajectory.py:92-117]().

**Sources:** [data/loaders.py:1-117](), [core/trajectory.py:92-124]()

---

# Page: Data I/O: Loaders, Exporters, and Schemas

# Data I/O: Loaders, Exporters, and Schemas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/__init__.py](data/__init__.py)
- [data/exporters.py](data/exporters.py)
- [data/loaders.py](data/loaders.py)
- [data/schemas.py](data/schemas.py)

</details>



The Data I/O module provides the foundational infrastructure for moving data between the SkillX core logic and persistent storage. It handles the ingestion of raw agent trajectories, the serialization of extracted skill libraries, and the validation of data integrity through structured schemas. This module ensures that the pipeline can consume various benchmark formats (AppWorld, BFCL, etc.) and produce standardized outputs for downstream inference.

### Trajectory Ingestion

The `TrajectoryLoader` is responsible for reading agent execution logs from disk. It supports both `JSON` and `JSONL` formats and provides utility methods for pre-processing raw data before it enters the extraction pipeline.

#### Key Functions and Flow
*   **Auto-detection**: The `load()` method uses file extensions to route data to `load_json()` or `load_jsonl()` [data/loaders.py:67-84]().
*   **Reward Filtering**: The `filter_by_reward()` method is critical for quality control, typically excluding trajectories with a score below `0.999` to ensure skills are only extracted from successful demonstrations [data/loaders.py:87-111]().
*   **Object Mapping**: `to_trajectory_objects()` converts raw dictionary data into structured `Trajectory` instances defined in the core models [data/loaders.py:114-116]().

**Trajectory Loading Data Flow**
```mermaid
graph TD
    subgraph "Disk Space"
        A1[".jsonl File"]
        A2[".json File"]
    end

    subgraph "TrajectoryLoader (data/loaders.py)"
        B["load()"]
        C["load_jsonl()"]
        D["load_json()"]
        E["filter_by_reward()"]
        F["to_trajectory_objects()"]
    end

    subgraph "Core Entity Space"
        G["Trajectory Object (core/trajectory.py)"]
    end

    A1 --> B
    A2 --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    F --> G
```
Sources: [data/loaders.py:14-116]()

---

### Skill Library Persistence

The `SkillLibraryExporter` and `SkillLibraryLoader` handle the lifecycle of the Skill Knowledge Base (KB). These classes manage three primary data types: functional skills, atomic skills, and plans.

#### Exporters
*   **`export_json`**: Serializes a complete `SkillLibrary` object to a structured JSON file [data/exporters.py:19-35]().
*   **`export_skills_jsonl`**: Useful for debugging or streaming, this exports individual skill dictionaries to a line-delimited format [data/exporters.py:38-53]().
*   **`export_plan_library`**: Specifically handles the mapping of natural language tasks to step-by-step plans, including metadata like `created_at` and `train_epoch` [data/exporters.py:56-85]().
*   **`validate_and_export`**: A high-integrity method that runs the library through `SkillLibrarySchema` before writing to disk [data/exporters.py:88-120]().

#### Loaders
*   **`SkillLibraryLoader.load`**: Reconstructs a full `SkillLibrary` instance from a JSON file, restoring functional and atomic skill lists [data/loaders.py:123-143]().
*   **`load_plan_library`**: Ingests plan mappings, handling nested formats where plans might be keyed under a `"plan"` root [data/loaders.py:173-189]().

Sources: [data/exporters.py:15-163](), [data/loaders.py:119-190]()

---

### Validation Schemas

Data integrity is enforced using dataclass-based schemas in `data/schemas.py`. These schemas define the required fields for every entity in the SkillX ecosystem.

| Schema | Purpose | Key Validations |
| :--- | :--- | :--- |
| `SkillSchema` | Validates individual skills | Requires `name`, `document`, `content`, and at least one tool [data/schemas.py:10-40](). |
| `PlanSchema` | Validates extracted plans | Requires `task` and `plan` text; checks for `# step` markers [data/schemas.py:43-63](). |
| `SkillLibrarySchema` | Validates the full KB | Iteratively validates all functional and atomic skills in the library [data/schemas.py:67-111](). |

**Skill Schema to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language / Disk Space"
        JSON["JSON Skill Object"]
        Doc["'document' string"]
        Code["'content' string"]
    end

    subgraph "SkillSchema (data/schemas.py)"
        V["validate()"]
    end

    subgraph "Code Entity Space"
        S["Skill Object (core/skill.py)"]
        N["name: str"]
        D["document: str"]
        C["content: str"]
        T["tools: List[str]"]
    end

    JSON --> V
    V -- "If Valid" --> S
    S --> N
    S --> D
    S --> C
    S --> T
    Doc -.-> D
    Code -.-> C
```
Sources: [data/schemas.py:9-148]()

### Implementation Details: Library Creation
The `SkillLibraryExporter` includes a factory method `create_library_from_skills` that acts as a bridge between the extraction outputs and the core library model. It takes lists of dictionaries and task-plan mappings, instantiates the `SkillLibrary`, and populates it using `Skill.from_dict()` and `PlanSkill()` objects [data/exporters.py:123-163]().

Sources: [data/exporters.py:123-163](), [data/schemas.py:1-149]()

---

# Page: Skill Extraction Pipeline

# Skill Extraction Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extraction/__init__.py](extraction/__init__.py)
- [extraction/base.py](extraction/base.py)

</details>



The Skill Extraction Pipeline is the first major stage of the SkillX framework. It transforms raw agent trajectories—sequences of natural language queries, tool calls, and environment responses—into a structured, hierarchical **Skill Knowledge Base (KB)**. This pipeline distills verbose experience into reusable components that can be injected into agent prompts to improve success rates and execution efficiency.

### Pipeline Overview

The extraction process follows a structured sequence where trajectories are first cleaned, then decomposed into high-level plans, and finally converted into functional or atomic skills.

```mermaid
graph TD
    subgraph "Trajectory Space"
        T["Raw Trajectories (core/trajectory.py)"]
        TS["ToolSummary (extraction/tool_summary.py)"]
    end

    subgraph "Extraction Stage"
        PE["PlanExtractor (extraction/plan_extractor.py)"]
        FE["FunctionalSkillExtractor (extraction/skill_extractor.py)"]
        AE["AtomicSkillExtractor (extraction/skill_extractor.py)"]
    end

    subgraph "Skill Entity Space"
        PS["Plan Skills (core/skill.py)"]
        FS["Functional Skills (core/skill.py)"]
        AS["Atomic Skills (core/skill.py)"]
    end

    T --> TS
    TS -- "Summarized Feedback" --> PE
    PE -- "Plan Steps" --> FE
    T -- "Omission Detection" --> AE
    
    PE --> PS
    FE --> FS
    AE --> AS
```
**Sources:** [extraction/base.py:172-203](), [README.md:114-119]()

---

### Core Extraction Components

The pipeline is built on a set of specialized extractors that inherit from `BaseExtractor` [extraction/base.py:12-47](). These components utilize large language models (LLMs) and benchmark-specific prompts to perform the transformation.

#### 1. Tool Response Summarization
Before extraction begins, raw trajectories often contain extremely verbose tool outputs (e.g., large JSON responses or long HTML blocks). The `ToolSummary` class compresses these responses while preserving the essential information needed for skill extraction. This ensures the LLM context window is used efficiently.
*   **Key Logic:** Uses `summarize_trajectory()` to wrap tool feedback in `<feedback>` tags.
*   **For details, see [Tool Response Summarization](#3.4).**

#### 2. Plan Extraction
The `PlanExtractor` processes successful trajectories to derive high-level, step-by-step plans. Instead of focusing on specific syntax, it captures the logic and ordering of operations required to solve a task.
*   **Key Logic:** Uses the `extract()` method to produce a sequence of natural language steps.
*   **Output:** Plans are stored and can be merged via `PlanCombiner` if multiple successful trajectories exist for the same task.
*   **For details, see [Plan Extraction](#3.1).**

#### 3. Functional Skill Extraction
`FunctionalSkillExtractor` focuses on modularity. It iterates through the steps of a plan and generates Python-like subroutines that compose multiple tool calls into a single reusable "Skill". 
*   **Key Logic:** It evaluates whether to `add` a new skill, `modify` an existing one, or `keep` the current library based on the trajectory context.
*   **For details, see [Functional Skill Extraction](#3.2).**

#### 4. Atomic Skill Extraction
`AtomicSkillExtractor` uses an "omission-based" approach. It identifies specific tools used in trajectories that are not yet covered by the functional skill library or that have specific execution constraints.
*   **Key Logic:** It contrasts successful and failed trajectories to identify "missing" tool knowledge or practical usage patterns.
*   **For details, see [Atomic Skill Extraction (Omission-Based)](#3.3).**

---

### Data Flow: Trajectory to Skill Entity

The following diagram illustrates how data structures transition from the raw input formats to the structured entities stored in the `SkillLibrary`.

```mermaid
classDiagram
    class Trajectory {
        +List[TrajectoryStep] steps
        +float reward
        +str task_id
    }
    class TrajectoryStep {
        +str role
        +str content
        +ToolCall tool_call
    }
    class PlanExtractor {
        +extract(Trajectory)
    }
    class FunctionalSkill {
        +str name
        +str content
        +List[str] tools
    }
    class AtomicSkill {
        +str name
        +str document
    }

    Trajectory "1" *-- "many" TrajectoryStep : contains
    PlanExtractor ..> Trajectory : processes
    PlanExtractor ..> FunctionalSkill : generates
    Trajectory ..> AtomicSkill : triggers via omission
```
**Sources:** [extraction/base.py:12-47](), [extraction/plan_extractor.py:1-20](), [README.md:45-50]()

### Batch Processing and Concurrency
All extractors support high-throughput processing via the `extract_batch` method [extraction/base.py:91-111](). This method implements:
*   **Concurrency Control:** Uses `asyncio.Semaphore` to limit simultaneous LLM requests [extraction/base.py:140-145]().
*   **Error Isolation:** Individual item failures do not halt the entire batch [extraction/base.py:49-61]().
*   **Progress Tracking:** Integrated `tqdm` progress bars for long-running extraction jobs [extraction/base.py:127-135]().

**Sources:** [extraction/base.py:91-170]()

---

# Page: Plan Extraction

# Plan Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extraction/base.py](extraction/base.py)
- [extraction/plan_extractor.py](extraction/plan_extractor.py)
- [prompts/plan_prompts.py](prompts/plan_prompts.py)

</details>



Plan Extraction is the first stage of the SkillX pipeline, where raw agent interaction histories (trajectories) are transformed into high-level, reusable procedural knowledge. The `PlanExtractor` analyzes successful trajectories to distill the underlying logic into a step-by-step natural language plan, which serves as the foundation for subsequent skill discovery.

## PlanExtractor Implementation

The `PlanExtractor` class, defined in `extraction/plan_extractor.py`, is responsible for converting a single trajectory into a structured plan. It inherits from `BasePlanExtractor` [extraction/base.py:172-184](), which provides the interface for benchmark-specific prompt retrieval and output parsing.

### Key Functions and Data Flow

1.  **`extract(item)`**: This is the primary entry point for a single trajectory. It takes a dictionary containing the `user_task` and the `task_history` (the sequence of API calls and responses) [extraction/plan_extractor.py:45-60]().
2.  **Prompt Construction**: The extractor retrieves a "Planning Expert" prompt via the `PromptRegistry` based on the current benchmark (e.g., AppWorld, BFCL) [extraction/plan_extractor.py:32-34](). This prompt instructs the LLM to ignore debugging steps and focus on sub-goal abstraction [prompts/plan_prompts.py:3-33]().
3.  **LLM Invocation**: The extractor calls `self.llm.ainvoke` with a `regex_extractor` parameter to ensure the output conforms to the expected format [extraction/plan_extractor.py:71-75]().
4.  **`_extract_plan_from_response(text)`**: Uses a regular expression to isolate the content within `<plan>` tags [extraction/plan_extractor.py:36-43]().

### Plan Extraction Data Flow
The following diagram illustrates how a trajectory is processed into a plan object.

**Trajectory to Plan Extraction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task String"]
        PlanOutput["<plan> Step-by-Step Tags"]
    end

    subgraph "Code Entity Space"
        Traj["Trajectory (List[Dict])"]
        PE["PlanExtractor (extraction/plan_extractor.py)"]
        LLM["LLM Client (llm/client.py)"]
        Registry["PromptRegistry (prompts/registry.py)"]
    end

    Traj --> PE
    Task --> PE
    PE -- "get_prompt()" --> Registry
    Registry -- "PLAN_EXTRACTION_PROMPTS" --> PE
    PE -- "ainvoke()" --> LLM
    LLM -- "Raw Response" --> PE
    PE -- "_extract_plan_from_response()" --> PlanOutput
```
Sources: [extraction/plan_extractor.py:45-91](), [prompts/plan_prompts.py:3-62](), [extraction/base.py:172-184]()

## Batch Processing and Filtering

To handle large datasets efficiently, `PlanExtractor` utilizes the batch processing capabilities of `BaseExtractor`.

*   **`extract_and_group()`**: This method first filters trajectories by a `reward` threshold (defaulting to 0.999) to ensure only successful "gold" trajectories are used for planning [extraction/plan_extractor.py:93-117]().
*   **`extract_batch()`**: Inherited from `BaseExtractor`, this method manages concurrency using an `asyncio.Semaphore` and provides progress tracking via `tqdm` [extraction/base.py:91-169]().
*   **Grouping**: Extracted plans are grouped by the original `user_task` string, as multiple successful trajectories might exist for the same goal [extraction/plan_extractor.py:137-142]().

Sources: [extraction/plan_extractor.py:93-142](), [extraction/base.py:91-169]()

## PlanCombiner

When multiple plans are extracted for the same task (e.g., from different successful trajectories), the `PlanCombiner` is used to synthesize them into a single, optimal plan [extraction/plan_extractor.py:145-150]().

### Combination Logic
*   **Optimality**: The combiner is instructed to keep the most concise and effective approach if multiple feasible paths exist [prompts/plan_prompts.py:144-147]().
*   **Multi-conditionality**: If trajectories show different workflow branches (e.g., due to different user profiles), the combiner merges them to maximize coverage of edge cases [prompts/plan_prompts.py:148-151]().
*   **`combine(user_task, plans_list)`**: This method formats all individual plans into a single prompt for the LLM to reconcile [extraction/plan_extractor.py:173-202]().

**Plan Combination Process**
```mermaid
graph TD
    subgraph "Natural Language Space"
        P1["Plan 1 (Step 1, 2...)"]
        P2["Plan 2 (Step 1, 2...)"]
        FinalPlan["Optimal Combined Plan"]
    end

    subgraph "Code Entity Space"
        PC["PlanCombiner (extraction/plan_extractor.py)"]
        PR["PromptRegistry (prompts/registry.py)"]
        CombinePrompt["PLAN_COMBINE_PROMPTS"]
    end

    P1 --> PC
    P2 --> PC
    PC -- "get('plan_combine')" --> PR
    PR --> CombinePrompt
    CombinePrompt --> PC
    PC -- "LLM Synthesis" --> FinalPlan
```
Sources: [extraction/plan_extractor.py:145-225](), [prompts/plan_prompts.py:124-151]()

## Output Format: The `<plan>` Tag

The output of both extraction and combination is a structured string wrapped in `<plan>` tags. This format is designed to be easily parsed while remaining human-readable and agent-executable.

| Component | Description | Example |
| :--- | :--- | :--- |
| **Step Number** | Sequential ordering of sub-goals. | `# step 1:` |
| **Sub-goal** | Natural language description of the objective. | `Retrieve the full set of liked songs` |
| **Key APIs** | Technical identifiers for the tools required. | `key APIs used: apis.spotify.show_liked_songs` |

**Example Output Structure:**
```text
<plan>
# step 1: Authenticate to the service; key APIs used: apis.service.login
# step 2: Fetch data items via pagination; key APIs used: apis.service.get_items
# step 3: Return the final result; key APIs used: apis.supervisor.complete_task
</plan>
```
Sources: [prompts/plan_prompts.py:36-43](), [extraction/plan_extractor.py:36-43]()

---

# Page: Functional Skill Extraction

# Functional Skill Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extraction/benchmarks/appworld.py](extraction/benchmarks/appworld.py)
- [extraction/skill_extractor.py](extraction/skill_extractor.py)
- [prompts/skill_prompts.py](prompts/skill_prompts.py)

</details>



The `FunctionalSkillExtractor` is responsible for transforming successful agent trajectories into modular, Python-like code snippets known as **Functional Skills**. Unlike raw tool calls, functional skills encapsulate multi-step logic, error handling, and data processing patterns (e.g., pagination or filtering) that appear repeatedly across different tasks.

## Overview

Functional extraction operates on the principle of **step-based decomposition**. It takes a high-level plan (generated by the `PlanExtractor`) and iterates through each discrete step to derive a reusable skill. This process moves the agent's knowledge from the "Natural Language Space" (plan steps) into the "Code Entity Space" (Pythonic skill implementations).

### Key Characteristics
*   **Granularity**: Skills are extracted per plan step, ensuring they are modular and focused [extraction/skill_extractor.py:78-81]().
*   **Stateful Context**: The extractor maintains a local `skill_library` context during the loop, allowing subsequent steps in the same trajectory to build upon or reference skills identified in earlier steps [extraction/skill_extractor.py:116-121]().
*   **Implementation Style**: Skills are written in a self-contained Pythonic style, utilizing domain-specific API prefixes (e.g., `apis.spotify.`) without external imports [prompts/skill_prompts.py:20-26]().

---

## Extraction Workflow

The extraction process follows a loop over the steps defined in a trajectory's plan. For every step, the LLM decides whether to create a new skill, modify an existing one, or keep the library as is.

### Process Flow: Step-by-Step Loop

The diagram below illustrates the internal logic of the `extract` method in `FunctionalSkillExtractor`.

**Functional Extraction Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        TRAJ["Trajectory (Successful)"]
        PLAN["Plan Steps (# step ...)"]
        LIB["Existing SkillLibrary"]
    end

    START(["FunctionalSkillExtractor.extract()"]) --> INIT_LOOP["Iterate plan_steps"]
    INIT_LOOP --> PROMPT_GEN["Generate Messages (System + Human)"]
    
    subgraph "LLM Decision Loop"
        PROMPT_GEN --> LLM_CALL["llm.ainvoke()"]
        LLM_CALL --> PARSE["_extract_skills_from_response()"]
        PARSE --> OPT_DECISION{"Option Type?"}
        
        OPT_DECISION -- "add / modify" --> UPDATE_CTX["Append to local skill_library context"]
        OPT_DECISION -- "keep" --> NEXT_STEP["Next Step"]
        UPDATE_CTX --> NEXT_STEP
    end

    NEXT_STEP -->|Done| FINALIZE["Return plan_step_metadata"]
    FINALIZE --> END(["End"])

    style LLM_CALL stroke-width:2px
    style OPT_DECISION stroke-dasharray: 5 5
```
**Sources:** [extraction/skill_extractor.py:58-131](), [prompts/skill_prompts.py:31-45]()

---

## The Extraction Prompt & Decision Logic

The `FunctionalSkillExtractor` utilizes the `FUNCTIONAL_SKILL_PROMPT` to guide the LLM. The prompt enforces strict rules to ensure the resulting code is high-quality and "agent-centered" [prompts/skill_prompts.py:4-97]().

### The Three Options
When processing a step, the extractor must choose one of three actions for the `SkillLibrary`:

| Option | Description | Trigger Condition |
| :--- | :--- | :--- |
| `add` | Introduce a brand new skill object. | Existing skills cannot support the critical step [prompts/skill_prompts.py:36](). |
| `modify` | Revise an existing skill's `content` or `document`. | To improve effectiveness or generalizability [prompts/skill_prompts.py:35](). |
| `keep` | Reference an existing skill name without changes. | The current library already handles the step correctly [prompts/skill_prompts.py:37](). |

### Skill Definition Rules
Every extracted skill must adhere to the 4-key schema defined in the `Skill` model:
1.  **`name`**: A generic, descriptive string (e.g., `spotify_get_all_user_playlists`).
2.  **`document`**: Detailed docstring including parameters, outputs, and usage notes [prompts/skill_prompts.py:17]().
3.  **`content`**: The Python implementation. It must be self-contained and use parameters instead of hard-coded values [prompts/skill_prompts.py:20]().
4.  **`tools`**: A list of underlying API tools called within the content [prompts/skill_prompts.py:19]().

**Sources:** [prompts/skill_prompts.py:14-28](), [extraction/skill_extractor.py:42-44]()

---

## Data Flow: From Plan to Code

The transition from a natural language plan step to a functional code entity involves mapping the intent of the step to the specific API signatures of the benchmark.

**Plan-to-Skill Mapping (AppWorld Example)**
```mermaid
graph LR
    subgraph "Natural Language Space (Plan)"
        STEP1["# step 1: Get all playlists"]
        STEP2["# step 2: Search for 'Gym'"]
    end

    subgraph "Extraction Logic (FunctionalSkillExtractor)"
        EXTRACTOR["FunctionalSkillExtractor"]
        LLM["LLM (llm/client.py)"]
    end

    subgraph "Code Entity Space (SkillLibrary)"
        SKILL_OBJ["Skill Object"]
        CONTENT["Python Content: 'apis.spotify.show_playlist_library'"]
        DOCS["Document: 'Parameters: access_token...'"]
    end

    STEP1 --> EXTRACTOR
    EXTRACTOR <--> LLM
    LLM --> SKILL_OBJ
    SKILL_OBJ --> CONTENT
    SKILL_OBJ --> DOCS
```
**Sources:** [extraction/skill_extractor.py:89-121](), [extraction/benchmarks/appworld.py:31-38](), [prompts/skill_prompts.py:58-66]()

---

## Implementation Details

### JSON Output Schema
The extractor expects the LLM to return a JSON array within a code block. This is parsed by `_extract_skills_from_response` [extraction/skill_extractor.py:45-56]().

```json
[
    {
        "option": "add",
        "skill": {
            "name": "spotify_search_and_filter_playlist",
            "document": "Search for a playlist by name and return its ID...",
            "content": "results = apis.spotify.search_playlists(query=name)\n...",
            "tools": ["apis.spotify.search_playlists"]
        }
    }
]
```

### Context Injection
To prevent the creation of duplicate skills within a single trajectory, the `extract` method updates its local `skill_library` list after every successful step extraction [extraction/skill_extractor.py:116-121](). This updated library is then passed back into the prompt for the next step, ensuring the LLM is aware of the skills it just "created" or "modified."

### Benchmark-Specific Configuration
The extractor is configured via benchmark-specific classes like `AppWorldExtractionConfig`. For AppWorld, it identifies APIs using the `apis.` prefix and validates them against a list of `known_apps` such as `spotify`, `venmo`, and `supervisor` [extraction/benchmarks/appworld.py:18-38]().

**Sources:** [extraction/skill_extractor.py:21-40](), [extraction/benchmarks/appworld.py:7-53]()

---

# Page: Atomic Skill Extraction (Omission-Based)

# Atomic Skill Extraction (Omission-Based)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extraction/benchmarks/bfcl.py](extraction/benchmarks/bfcl.py)
- [extraction/benchmarks/tau2bench.py](extraction/benchmarks/tau2bench.py)
- [extraction/skill_extractor.py](extraction/skill_extractor.py)

</details>



The `AtomicSkillExtractor` is a specialized extraction component designed for tool-centric benchmarks like **τ²-Bench**. Unlike functional extraction which focuses on high-level plan steps, atomic extraction identifies gaps in the agent's current capabilities by detecting "omissions"—tools used in successful trajectories that are not yet represented in the `SkillLibrary`.

## Overview

Atomic skill extraction operates on the principle that every tool in a domain should have a corresponding skill that defines its optimal usage, parameters, and documentation. The extractor compares the set of tools invoked in a trajectory against the existing knowledge base to determine which skills need to be added, modified, or retained.

### Key Characteristics
*   **Tool-Centric:** Each extracted skill typically maps to a specific API or tool.
*   **Omission Detection:** Automatically triggers extraction when a tool is used but no skill exists for it.
*   **Contrastive Learning:** Uses successful trajectories to define "correct" usage patterns.

## Implementation Details

The extraction logic is encapsulated in the `AtomicSkillExtractor` class [extraction/skill_extractor.py:134-150](). It relies on the `Tau2BenchExtractionConfig` to manage domain-specific toolsets (Airline, Retail, Telecom) and track existing skills [extraction/benchmarks/tau2bench.py:37-65]().

### The Omission Detection Mechanism
The core logic for identifying missing capabilities resides in `_get_missing_tools()`. It calculates the set difference between tools used in the current trajectory and tools already present in the `SkillLibrary`.

| Function | Logic | File Reference |
| :--- | :--- | :--- |
| `_collect_tools_from_trajectory` | Iterates through `assistant` steps to find all `tool_calls`. | [extraction/skill_extractor.py:175-182]() |
| `_get_missing_tools` | Performs `used_tools - existing_tool_names`. | [extraction/skill_extractor.py:184-191]() |
| `get_missing_tools` (Config) | Benchmark-specific wrapper for the omission check. | [extraction/benchmarks/tau2bench.py:108-115]() |

### Data Flow: Trajectory to Atomic Skill
The following diagram illustrates how the `AtomicSkillExtractor` identifies missing tools and invokes the LLM to generate new skills.

**Atomic Extraction Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task (Natural Language)"]
    end

    subgraph "Code Entity Space"
        Traj["Trajectory (List[Dict])"]
        Extractor["AtomicSkillExtractor"]
        Config["Tau2BenchExtractionConfig"]
        Lib["SkillLibrary (existing_skills)"]
        LLM["LLM Client (ainvoke)"]
    end

    Task --> Traj
    Traj -- "1. _collect_tools_from_trajectory()" --> Extractor
    Extractor -- "2. get_missing_tools()" --> Config
    Config -- "3. Query existing_skills" --> Lib
    Config -- "4. Missing Tool List" --> Extractor
    Extractor -- "5. Prompt (skill_extraction, 'atomic')" --> LLM
    LLM -- "6. JSON Code Block" --> Extractor
    Extractor -- "7. _extract_skills_from_response()" --> Lib

```
**Sources:** [extraction/skill_extractor.py:134-212](), [extraction/benchmarks/tau2bench.py:108-115](), [prompts/registry.py:15-16]()

## τ²-Bench Style Extraction

In τ²-Bench, tools are organized by domains. The `Tau2BenchExtractionConfig` maintains hardcoded lists for `AIRLINE_TOOLS`, `RETAIL_TOOLS`, and `TELECOM_TOOLS` [extraction/benchmarks/tau2bench.py:9-33]().

### Domain-Specific Validation
Before extraction, the system validates whether the tools used in a trajectory actually belong to the active domain using `is_valid_tool()` [extraction/benchmarks/tau2bench.py:78-80](). This prevents cross-domain skill contamination (e.g., extracting a "retail" skill while processing an "airline" trajectory).

### Contrast Mechanism
While primarily focusing on successful trajectories, the extractor can be configured to analyze failed trajectories to identify why a tool was used incorrectly. This contrast helps the LLM generate more robust `document` and `content` fields for the skill, specifically highlighting common pitfalls or required parameter constraints [extraction/skill_extractor.py:193-212]().

## Extraction Logic Flow

The `extract()` method follows a strict sequence to ensure the `SkillLibrary` remains consistent:

1.  **Tool Collection:** Extracts all unique tool names from the trajectory [extraction/skill_extractor.py:175-182]().
2.  **Omission Check:** Filters out tools that already have high-quality skills [extraction/skill_extractor.py:184-191]().
3.  **LLM Invocation:** For each missing or "to-be-modified" tool, the extractor sends a prompt containing:
    *   The user task.
    *   The successful trajectory (demonstrating correct usage).
    *   The existing skill (if any).
4.  **Parsing:** Uses `_extract_skills_from_response()` to parse the LLM's Markdown JSON block into a structured `AtomicSkill` [extraction/skill_extractor.py:162-173]().

**Entity Mapping: LLM Output to Skill Model**
```mermaid
graph LR
    subgraph "LLM Response (JSON)"
        JName["'name'"]
        JDoc["'document'"]
        JCode["'content'"]
        JTools["'tools'"]
    end

    subgraph "SkillX Core Entities"
        SObj["AtomicSkill (core/skill.py)"]
        SMetadata["SkillMetadata"]
    end

    JName --> SObj
    JDoc --> SObj
    JCode --> SObj
    JTools --> SObj
    SObj -- "associated with" --> SMetadata
```
**Sources:** [extraction/skill_extractor.py:162-173](), [core/skill.py:15-50]()

## Configuration Parameters

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `batch_size` | `int` | 5 | Number of trajectories processed in one async batch. |
| `max_retries` | `int` | 30 | High retry limit to handle complex τ²-Bench tool schemas. |
| `filter_threshold` | `float` | 0.999 | Strictness for keeping extracted skills. |

**Sources:** [extraction/benchmarks/tau2bench.py:50-55]()

---

# Page: Tool Response Summarization

# Tool Response Summarization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [extraction/tool_summary.py](extraction/tool_summary.py)
- [prompts/plan_prompts.py](prompts/plan_prompts.py)

</details>



The **Tool Response Summarization** stage is a critical preprocessing step in the SkillX extraction pipeline. Its primary purpose is to compress verbose environment feedback—such as large JSON payloads, long lists of search results, or extensive file contents—that exceed the context limits of the LLM or introduce excessive noise. By summarizing these responses, SkillX ensures that subsequent extraction stages (Plan, Functional, and Atomic) receive a concise yet informative history of the agent's interactions.

## Implementation Overview

The summarization logic is encapsulated in the `ToolSummary` class within `extraction/tool_summary.py`. It uses an LLM to distill the "environment feedback" into a summary that preserves information relevant to the "assistant action" that triggered it.

### Key Components

| Component | Description |
| :--- | :--- |
| **`ToolSummary` Class** | The main engine for identifying and compressing long trajectory steps. |
| **`max_len` Threshold** | A configurable parameter (default: 1500) that determines when a response is "too long" and requires summarization. |
| **`<feedback>` Tag** | The structured output format required from the LLM to extract the summarized text. |
| **Async Processing** | Utilizes Python's `asyncio` to process multiple trajectories and steps in parallel. |

**Sources:** [extraction/tool_summary.py:15-39](), [extraction/tool_summary.py:41-48]()

---

## Data Flow and Logic

The summarization process operates on `Trajectory` data structures. It iterates through the steps of a trajectory, identifying those with the role `user` or `tool` (depending on the benchmark) that exceed the `max_len` character limit.

### Summarization Workflow

1.  **Detection**: The `summarize_trajectory` method scans each step. If `len(step["content"]) > self.max_len`, it marks the step for summarization.
2.  **Context Gathering**: To provide the LLM with context, the summarizer retrieves the `assistant_content` from the step immediately preceding the tool response. This helps the LLM understand what the agent was trying to achieve.
3.  **LLM Invocation**: The `summarize_step` method sends the assistant's action and the verbose feedback to the LLM using the `tool_summary` prompt.
4.  **Extraction**: The system uses a regex extractor to pull the content between `<feedback>` tags in the LLM's response.
5.  **Replacement**: The original verbose content in the trajectory is replaced with the summarized version.

### Trajectory Processing Diagram

The following diagram illustrates how `ToolSummary` interacts with the `Trajectory` data structure to produce a compressed version suitable for skill extraction.

**Trajectory Summarization Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Trajectory (JSONL)"]
        E["Summarized Trajectory"]
    end

    subgraph "Code Entity Space: extraction/tool_summary.py"
        B["ToolSummary.summarize_multiple()"]
        C["ToolSummary.summarize_trajectory()"]
        D["ToolSummary.summarize_step()"]
        F["PromptRegistry.get('tool_summary')"]
    end

    A --> B
    B --> C
    C -->|"Iterate TrajectoryStep"| D
    D --> F
    F -->|"System Prompt"| D
    D -->|"LLM ainvoke()"| E
    C -->|"Update content"| E
```

**Sources:** [extraction/tool_summary.py:50-82](), [extraction/tool_summary.py:84-126]()

---

## Key Methods

### `summarize_step()`
This method handles the actual LLM call for a single tool response. It constructs a message pair consisting of a system prompt (retrieved from `PromptRegistry`) and a human message containing the assistant's action and the environment's feedback.

*   **Input**: `assistant_content` (the "why") and `environment_feedback` (the "what").
*   **Output**: A string containing the distilled feedback.
*   **Fallback**: If the LLM fails to provide a `<feedback>` block, the method returns the original feedback to avoid data loss.

**Sources:** [extraction/tool_summary.py:50-82]()

### `summarize_trajectory()`
This method manages the state of a single trajectory. It performs a deep copy of the input item to avoid side effects and iterates through the history. It specifically targets steps where the role is `user` or `tool`.

*   **Input**: A dictionary representing a trajectory (containing a `trajectory` or `task_history` key).
*   **Logic**: It looks back at `idx - 1` to find the assistant's intent before calling `summarize_step`.

**Sources:** [extraction/tool_summary.py:84-126]()

---

## Batch Processing and Concurrency

To handle large datasets efficiently, `ToolSummary` implements a batching mechanism with concurrency limits.

### Processing Architecture

The `summarize_multiple()` method divides a list of trajectories into batches and processes them using an `asyncio.Semaphore` to prevent overwhelming the LLM provider.

| Parameter | Default | Function |
| :--- | :--- | :--- |
| `batch_size` | 10 | Number of trajectories processed in a single `asyncio.gather` group. |
| `max_concurrent` | 5 | Maximum number of batches running simultaneously via semaphore. |

**Summarization Concurrency Model**

```mermaid
sequenceDiagram
    participant M as summarize_multiple()
    participant S as asyncio.Semaphore
    participant B as _process_batch()
    participant T as summarize_trajectory()

    M->>M: Split items into Batches
    loop For each Batch
        M->>S: Acquire
        S->>B: Call _process_batch(batch)
        loop For each Trajectory in Batch
            B->>T: summarize_trajectory(item)
            T-->>B: Return summarized item
        end
        B-->>S: Release
        B-->>M: Return processed batch
    end
    M->>M: Flatten results and return
```

**Sources:** [extraction/tool_summary.py:128-153](), [extraction/tool_summary.py:155-225]()

## Prompting and Output Format

The summarization relies on the `tool_summary` prompt template. The LLM is instructed to act as an observer that preserves only the information necessary for a developer or another agent to understand the outcome of an action.

The expected output format is:
```xml
<feedback>
The tool returned a list of 50 songs. The first song is 'Bohemian Rhapsody' by Queen. 
The user's requested song 'Imagine' was not found in this page of results.
</feedback>
```
The `_extract_feedback` method uses the regex `r"<feedback>(.*?)</feedback>"` to parse this response.

**Sources:** [extraction/tool_summary.py:41-48](), [prompts/plan_prompts.py:39-43]() (example of tag-based logic)

---

# Page: Skill Refinement: Clustering, Merging, and Filtering

# Skill Refinement: Clustering, Merging, and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [clustering/__init__.py](clustering/__init__.py)
- [filtering/__init__.py](filtering/__init__.py)

</details>



The **Skill Refinement** stage is the second pillar of the SkillX architecture. After the [Skill Extraction Pipeline](#3) transforms raw trajectories into structured skills, the refinement process ensures the resulting Skill Knowledge Base (KB) remains lightweight, high-quality, and free of redundancies [README.md:120-125](). 

This stage addresses the issue of "isolated learning," where agents might rediscover and extract similar behaviors multiple times across different tasks [README.md:94-97](). By clustering similar skills, merging them into comprehensive subroutines, and applying a rigorous two-stage quality filter, SkillX produces a "plug-and-play" library that is more robust than raw trajectories or abstract reflections [README.md:168-173]().

### Refinement Workflow

The refinement process follows a linear pipeline managed by modules in the `clustering/` and `filtering/` directories:

1.  **Clustering**: Grouping functionally similar skills using vector embeddings.
2.  **Merging**: Consolidating clusters into single, high-quality skills using an LLM.
3.  **Filtering**: Removing brittle, hallucinated, or non-portable skills through a two-stage validation process.

### Code Entity Map: Refinement Pipeline
The following diagram illustrates how the refinement modules interact to transform a raw `SkillLibrary` into a refined one.

```mermaid
graph TD
    subgraph "Natural Language Space (Embeddings)"
        A["SkillLibrary (Raw)"] --> B["EmbeddingService"]
        B --> C["DBSCANClustering"]
    end

    subgraph "Code Entity Space (Refinement Logic)"
        C -- "Clusters" --> D["SkillMerger"]
        D -- "Consolidated Skills" --> E["TwoStageFilterPipeline"]
        
        subgraph "filtering/pipeline.py"
            E --> F["GeneralFilter"]
            F --> G["ToolSchemaFilter"]
        end
    end

    G -- "Refined Skills" --> H["SkillLibrary (Final)"]

    %% Class References
    style B stroke-dasharray: 5 5
    style D stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [clustering/__init__.py:3-11](), [filtering/__init__.py:3-11]()

---

### 4.1 Skill Clustering: Embeddings and DBSCAN
To handle redundancy, SkillX first identifies groups of similar skills. The `EmbeddingService` converts skill documentation and content into vector representations, which are then processed by the `DBSCANClustering` algorithm. This density-based approach allows the system to discover an arbitrary number of clusters without pre-defining the count, effectively grouping duplicate or near-duplicate extractions.

For details on the embedding models and clustering parameters, see **[Skill Clustering: Embeddings and DBSCAN](#4.1)**.

**Key Components:**
*   `EmbeddingService`: Manages vector generation (typically using `Qwen3-Embedding-8B`) [clustering/embedding.py]().
*   `DBSCANClustering`: Implements the clustering logic using cosine distance [clustering/dbscan.py]().

---

### 4.2 Skill Merging
Once clusters are identified, the `SkillMerger` uses LLM prompts to synthesize a single, optimized skill from each group. This process does more than just pick the "best" version; it consolidates different tool usage patterns and failure-handling logic found across the cluster members into a comprehensive functional or atomic skill.

For details on the merging prompts and the difference between functional and atomic merging, see **[Skill Merging](#4.2)**.

**Key Components:**
*   `SkillMerger`: The primary class responsible for cluster-wise consolidation [clustering/merger.py]().
*   `merge_clusters()`: The high-level method that iterates through detected groups to produce the refined skill set [clustering/merger.py]().

---

### 4.3 Two-Stage Skill Filtering
The final step in refinement is quality control. The `TwoStageFilterPipeline` ensures that only portable and valid skills enter the final KB. 

*   **Stage 1 (General Filter)**: Evaluates the skill for domain-specific hardcoding, improper imports, and general reusability.
*   **Stage 2 (Tool Schema Filter)**: Validates that the skill's code correctly interacts with the underlying tool schemas (e.g., correct parameter names and types).

For details on the filter criteria and skip flags, see **[Two-Stage Skill Filtering](#4.3)**.

**Key Components:**
*   `TwoStageFilterPipeline`: Orchestrates the sequence of filters [filtering/pipeline.py:4]().
*   `GeneralFilter` & `ToolSchemaFilter`: Individual validation logic for semantic and syntactic correctness [filtering/base.py:3]().

---

### System Interconnectivity
The refinement stage bridges the gap between the high-variance output of the `Extraction Pipeline` and the high-precision requirements of the `Inference` stage.

```mermaid
graph LR
    subgraph "extraction/"
        Ext["Skill Extraction"]
    end

    subgraph "Refinement (Current Module)"
        direction TB
        Clust["Clustering"]
        Merg["Merging"]
        Filt["Filtering"]
        Clust --> Merg --> Filt
    end

    subgraph "inference/"
        Retr["Skill Retrieval"]
    end

    Ext --> Clust
    Filt --> Retr
```
**Sources:** [README.md:112-131](), [clustering/__init__.py:1-11](), [filtering/__init__.py:1-11]()

---

# Page: Skill Clustering: Embeddings and DBSCAN

# Skill Clustering: Embeddings and DBSCAN

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clustering/dbscan.py](clustering/dbscan.py)
- [clustering/embedding.py](clustering/embedding.py)
- [config/settings.py](config/settings.py)

</details>



The skill clustering stage is a critical component of the Skill Refinement pillar. Its primary purpose is to group semantically similar skills together so they can be subsequently merged into unified, high-quality entries in the Skill Knowledge Base. This process reduces redundancy and ensures that the agent has access to consolidated skills rather than multiple fragmented versions of the same functionality.

### Architectural Overview

The clustering pipeline transforms raw skill text into a structured set of clusters using vector embeddings and the DBSCAN algorithm.

#### Clustering Data Flow
The following diagram illustrates how skills move from Natural Language space into grouped clusters within the `clustering` module.

**Clustering Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Skill Content (Python-like Code)"]
        B["Skill Documentation"]
    end

    subgraph "clustering/embedding.py"
        C["EmbeddingService"]
        D["Qwen3-Embedding-8B"]
    end

    subgraph "clustering/dbscan.py"
        E["DBSCANClustering"]
        F["sklearn.metrics.pairwise.cosine_distances"]
        G["sklearn.cluster.DBSCAN"]
    end

    A & B --> C
    C -- "embed_batch()" --> D
    D -- "np.ndarray (Embeddings)" --> E
    E -- "fit(embeddings)" --> F
    F -- "Distance Matrix" --> G
    G -- "labels_" --> H["Skill Clusters (List[List[Dict]])"]
```
**Sources:** [clustering/embedding.py:10-15](), [clustering/dbscan.py:10-15](), [clustering/dbscan.py:43-54]()

---

### Embedding Generation

The `EmbeddingService` class handles the conversion of skill text into dense vector representations.

*   **Model Selection**: By default, the system uses `Qwen3-Embedding-8B` [clustering/embedding.py:19]().
*   **Batch Processing**: To handle large skill libraries efficiently, the `embed_batch` method processes texts in configurable chunks (default `batch_size=32`) and vertically stacks the resulting arrays [clustering/embedding.py:55-77]().
*   **Vector Space**: The service is designed to output embeddings with a dimensionality compatible with standard vector operations (e.g., 768 dimensions in the current implementation) [clustering/embedding.py:53]().

**Sources:** [clustering/embedding.py:10-78](), [config/settings.py:9-14]()

---

### DBSCAN Clustering Logic

The `DBSCANClustering` class implements the Density-Based Spatial Clustering of Applications with Noise (DBSCAN) algorithm, specifically tailored for skill deduplication using cosine distance.

#### Why DBSCAN?
DBSCAN is used because it does not require the user to specify the number of clusters in advance. It automatically identifies dense regions of similar skills and treats outliers as "noise."

#### Key Components and Implementation
1.  **Distance Metric**: The system utilizes `cosine_distances` from `sklearn.metrics.pairwise` to determine similarity [clustering/dbscan.py:44-47]().
2.  **Distance Threshold (`eps`)**: This parameter defines the maximum distance between two samples for one to be considered as in the neighborhood of the other. It is calculated as `1 - similarity_threshold` [clustering/dbscan.py:19]().
3.  **Noise Handling**: Samples that do not meet the density criteria are labeled as `-1` by DBSCAN. The `fit` method ensures these "noise points" are returned as individual, single-item clusters so they are not lost during the refinement process [clustering/dbscan.py:63-71]().

**Class Methods:**
*   `fit(embeddings)`: Performs the core clustering logic and returns a list of indices grouped by cluster [clustering/dbscan.py:32-74]().
*   `cluster_skills(skills, embeddings)`: A high-level wrapper that maps the resulting cluster indices back to the original skill dictionaries [clustering/dbscan.py:80-102]().

**Sources:** [clustering/dbscan.py:10-102]()

---

### Configuration and Hyperparameters

Clustering behavior is governed by the `ClusteringConfig` and `EmbeddingConfig` dataclasses found in the global settings.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `eps` | `float` | `0.10` | Maximum distance (1.0 - 0.90 similarity) for clustering. |
| `min_samples` | `int` | `1` | Minimum samples to form a dense cluster. |
| `metric` | `str` | `"cosine"` | Distance metric used for similarity calculation. |
| `similarity_threshold` | `float` | `0.45` | Threshold for retrieval (distinct from clustering eps). |
| `batch_size` | `int` | `32` | Number of texts to embed in a single API call. |

**Sources:** [config/settings.py:9-23]()

---

### Data Interaction: From Code to Clusters

The following diagram maps the software entities to the data transformation process, showing how `Skill` objects are converted into cluster groups.

**Entity Mapping: Skill to Cluster**
```mermaid
classDiagram
    class Skill {
        +str name
        +str content
        +str document
        +dict metadata
    }
    class EmbeddingService {
        +str model
        +int batch_size
        +embed_batch(texts) np.ndarray
    }
    class DBSCANClustering {
        +float eps
        +int min_samples
        +cluster_skills(skills, embeddings) List~List~Dict~~
    }
    
    Skill --> EmbeddingService : "content/document strings"
    EmbeddingService --> DBSCANClustering : "np.ndarray (embeddings)"
    DBSCANClustering --> ClusterResult : "Grouped Skill Dictionaries"

    note for ClusterResult "Output format: [[Skill_A1, Skill_A2], [Skill_B1]]"
```
**Sources:** [clustering/embedding.py:41-77](), [clustering/dbscan.py:80-102](), [config/settings.py:18-23]()

---

# Page: Skill Merging

# Skill Merging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clustering/merger.py](clustering/merger.py)
- [prompts/merge_prompts.py](prompts/merge_prompts.py)

</details>



The **Skill Merging** stage is the second step of the Skill Refinement process. After similar skills have been grouped into clusters (see [Section 4.1: Skill Clustering]()), the `SkillMerger` consolidates these redundant or overlapping skills into a single, high-quality, and comprehensive skill definition. This process reduces the size of the Skill Knowledge Base (Skill KB) while increasing the robustness and generality of the individual skills.

### Overview and Purpose

The primary goal of merging is to transform a collection of specific, task-oriented extractions into a generalized library of reusable functions. The `SkillMerger` class in `clustering/merger.py` handles this by:
1.  **Consolidating Logic**: Combining different implementation variants of the same conceptual operation.
2.  **Generalizing Parameters**: Replacing hard-coded values from specific trajectories with generic parameters.
3.  **Synthesizing Documentation**: Merging "Notes" and "Usage Guidelines" from multiple sources to cover more edge cases.
4.  **Decomposing Complexity**: Breaking down overly complex skills into smaller, atomic units if they violate the principle of modularity.

---

### Implementation Details

The `SkillMerger` class manages the interaction with the LLM to perform the actual consolidation logic.

#### Key Methods

*   **`merge(skills: List[Dict])`**: Merges a single cluster of skills. It formats the skills into a prompt, optionally includes the original tool schema (for atomic skills), and calls the LLM. [clustering/merger.py:68-139]()
*   **`merge_clusters(clusters: List[List[Dict]])`**: Orchestrates the merging of multiple clusters in parallel using `asyncio.gather`. [clustering/merger.py:141-168]()
*   **`_extract_skill(text: str)`**: A utility that uses regex to parse the LLM's response, specifically looking for the `<skill>` tag. It supports both single JSON objects and lists of objects. [clustering/merger.py:47-63]()

#### Constraints and Configuration
*   **`max_group_size`**: To avoid exceeding LLM context limits, the merger caps the number of skills in a single merge request (default is 15). If a cluster is larger, a random sample is taken. [clustering/merger.py:26-44, 86-88]()
*   **Skill Types**: The merger behaves differently based on whether it is processing `functional` skills (complex multi-step logic) or `atomic` skills (tool-centric usage patterns). [clustering/merger.py:64-66]()

**Sources:** `clustering/merger.py`

---

### Data Flow: From Clusters to Merged Skills

The following diagram illustrates how the `SkillMerger` interfaces between the raw clustered data and the final refined skill output.

**Skill Merging Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLUSTERS["Skill Clusters (List[List[Dict]])"]
        PROMPT_REG["PromptRegistry (skill_merge)"]
    end

    subgraph "Code Entity Space (SkillMerger)"
        MERGER["SkillMerger.merge_clusters()"]
        MERGE_SINGLE["SkillMerger.merge()"]
        LLM_INVOKE["LLM.ainvoke()"]
        EXTRACTOR["SkillMerger._extract_skill()"]
    end

    CLUSTERS --> MERGER
    MERGER -->|Iterate| MERGE_SINGLE
    PROMPT_REG -->|Get Prompt| MERGE_SINGLE
    MERGE_SINGLE -->|Format Skills| LLM_INVOKE
    LLM_INVOKE -->|Raw Text| EXTRACTOR
    EXTRACTOR -->|Parsed JSON| MERGED_SKILL["Merged Skill Object"]
```
**Sources:** `clustering/merger.py`, `prompts/registry.py`

---

### Functional vs. Atomic Merging

The merging logic is governed by distinct prompts stored in `prompts/merge_prompts.py`.

#### Functional Merging
For `functional` skills, the focus is on **Generality** and **Atomicity**. The LLM is instructed to:
*   Merge skills with similar names and functionality.
*   Ensure the implementation uses `while` loops or pagination logic (e.g., for Spotify playlists) rather than hard-coded limits. [prompts/merge_prompts.py:28-33]()
*   Decompose skills if they become too "monolithic" and cover logic already present in other skills. [prompts/merge_prompts.py:46-49]()

#### Atomic Merging
For `atomic` skills, the merger focuses on **Usage Patterns**.
*   **Tool Schema Integration**: When merging atomic skills, the original tool schema is provided to the LLM to ensure the merged skill remains technically accurate to the API definition. [clustering/merger.py:97-107]()
*   **Content Generation**: The `content` field for atomic skills often contains "Example" usage scenarios showing how the tool interacts with others (e.g., getting a user ID before checking flight status). [prompts/merge_prompts.py:90-97]()

| Feature | Functional Merging | Atomic Merging |
| :--- | :--- | :--- |
| **Primary Goal** | Consolidate multi-step Python logic | Consolidate tool usage examples |
| **Input Context** | Cluster of skills | Cluster of skills + Tool Schema |
| **Content Style** | Self-contained Python-like code | Narrative examples with tool calls |
| **Key Rule** | No `return` or `import` statements | Follow tool schema strictly |

**Sources:** `clustering/merger.py`, `prompts/merge_prompts.py`

---

### Output Format

The LLM is required to wrap the final merged skill(s) in a specific XML-style tag. This allows the `SkillMerger` to isolate the structured data from any conversational filler.

**Example Output Structure:**
```xml
<skill>
[
    {
        "name": "consolidated_skill_name",
        "document": "Comprehensive documentation...",
        "content": "Optimized implementation code...",
        "tools": ["tool_a", "tool_b"]
    }
]
</skill>
```
[prompts/merge_prompts.py:51-57]()

The `SkillMerger` then wraps this result in a dictionary that preserves the lineage, mapping the new `merge_skills` back to their `source` skills for auditing and debugging. [clustering/merger.py:131-134]()

**Sources:** `clustering/merger.py`, `prompts/merge_prompts.py`

---

# Page: Two-Stage Skill Filtering

# Two-Stage Skill Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filtering/base.py](filtering/base.py)
- [filtering/general_filter.py](filtering/general_filter.py)
- [filtering/pipeline.py](filtering/pipeline.py)
- [filtering/tool_filter.py](filtering/tool_filter.py)
- [prompts/filter_prompts.py](prompts/filter_prompts.py)

</details>



The **Two-Stage Skill Filtering** system is a quality control pipeline designed to prune low-quality, redundant, or syntactically incorrect skills from the Skill Knowledge Base. By combining heuristic-driven LLM evaluation (Stage 1) with schema-aware tool validation (Stage 2), SkillX ensures that only reusable and robust skills are persisted for future inference.

### Overview and Architecture

The filtering logic is encapsulated in the `TwoStageFilterPipeline` class [filtering/pipeline.py:12-27](). It orchestrates two distinct filtering phases, providing features like asynchronous batch processing, progress tracking, and configurable skip flags for either stage.

#### Data Flow and Logic
1.  **Input**: A list of skill dictionaries (Functional or Atomic).
2.  **Stage 1 (GeneralFilter)**: Evaluates high-level code quality, reusability, and domain specificity [filtering/pipeline.py:147-165]().
3.  **Stage 2 (ToolSchemaFilter)**: Validates that the skill's internal API calls match the provided tool specifications [filtering/pipeline.py:188-206]().
4.  **Output**: A filtered list containing only skills that passed both enabled stages.

### Two-Stage Filtering Process

The following diagram illustrates the transition from raw extracted skills to a refined library, mapping the conceptual stages to their implementation classes.

**Diagram: Skill Filtering Pipeline Flow**
```mermaid
graph TD
    subgraph "Natural Language & Logic Space"
        A["Raw Extracted Skills"] --> B{"Stage 1: Quality Check"}
        B -- "Passed" --> C{"Stage 2: Schema Check"}
        B -- "Failed" --> D["Discarded"]
        C -- "Passed" --> E["Refined Skill Library"]
        C -- "Failed" --> D
    end

    subgraph "Code Entity Space (filtering/)"
        direction LR
        B_impl["GeneralFilter"] 
        C_impl["ToolSchemaFilter"]
        Pipe["TwoStageFilterPipeline"]
    end

    B -.-> B_impl
    C -.-> C_impl
    A -.-> Pipe
```
Sources: [filtering/pipeline.py:12-27](), [filtering/base.py:138-148](), [filtering/base.py:172-177]()

---

### Stage 1: General Quality Filter (`GeneralFilter`)

The `GeneralFilter` [filtering/base.py:138-148]() uses an LLM to perform a holistic review of the skill code. It focuses on maintaining a "skill-like" structure rather than arbitrary Python snippets.

**Key Evaluation Criteria:**
*   **Domain Specificity**: Skills must use proper domain APIs (e.g., `apis.spotify.*`) [prompts/filter_prompts.py:7]().
*   **No Over-encapsulation**: Prevents "thin wrappers" that simply call a single existing tool or skill [prompts/filter_prompts.py:8]().
*   **No External Imports**: Skills should be self-contained within the provided environment; `import` statements are discouraged [prompts/filter_prompts.py:9]().
*   **Parameter Reusability**: Checks if parameters are generic enough for different tasks or if they are hardcoded values from a specific trajectory [prompts/filter_prompts.py:10]().
*   **No Functional Style**: In certain benchmarks (like AppWorld), skills should perform actions rather than just returning values (i.e., avoiding `return` statements in functional skills) [prompts/filter_prompts.py:11]().

The filter implementation calls `llm.ainvoke` with the `GENERAL_FILTER_FUNCTIONAL` or `GENERAL_FILTER_ATOMIC` prompts [filtering/base.py:154-169]().

Sources: [filtering/base.py:138-170](), [prompts/filter_prompts.py:4-46](), [prompts/filter_prompts.py:48-74]()

---

### Stage 2: Tool Schema Filter (`ToolSchemaFilter`)

The `ToolSchemaFilter` [filtering/base.py:172-177]() performs a deeper technical validation. It compares the `content` of the skill (the code) against the official `tool_schemas` [filtering/base.py:183]().

**Validation Logic:**
1.  **Preparation**: The pipeline extracts the `tools` list from the skill metadata [filtering/pipeline.py:103]().
2.  **Schema Matching**: It fetches the corresponding JSON schemas for those specific tools [filtering/pipeline.py:109-114]().
3.  **LLM Validation**: The LLM is provided with the skill code and the tool specifications to check for:
    *   Missing required parameters [prompts/filter_prompts.py:84]().
    *   Incorrect parameter types or formats [prompts/filter_prompts.py:84]().
    *   Violations of call dependencies [prompts/filter_prompts.py:85]().
    *   Misalignment between code comments and tool purpose [prompts/filter_prompts.py:86]().

**Diagram: Tool Schema Validation Data Flow**
```mermaid
graph TD
    subgraph "Input Data"
        SK["Skill.content"]
        TL["Skill.tools (list)"]
        DB["Tool Schema DB"]
    end

    subgraph "filtering/pipeline.py"
        prep["_prepare_skill_for_tool_filter"]
        val["_validate_skill_structure"]
    end

    subgraph "filtering/base.py"
        TSF["ToolSchemaFilter.filter"]
    end

    TL --> val
    val -- "Valid" --> prep
    DB -- "Lookup" --> prep
    prep -- "Skill + tool_doc" --> TSF
    SK --> TSF
    TSF -- "LLM Prompt" --> Out["Pass/Fail"]
```
Sources: [filtering/pipeline.py:73-85](), [filtering/pipeline.py:87-120](), [filtering/base.py:201-235]()

---

### Batch Processing and Performance

Filtering is often the most time-consuming part of refinement due to multiple LLM calls per skill. The `BaseFilter` class provides a robust `filter_batch` method to handle this efficiently.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **Concurrency** | `asyncio.Semaphore` | Limits the number of simultaneous LLM requests (default `max_concurrent=5`) [filtering/base.py:85](). |
| **Batching** | `asyncio.gather` | Processes skills in chunks to manage memory and rate limits [filtering/base.py:90-91](). |
| **Error Isolation** | `try...except` | If a single skill fails during filtering, it is marked as `filter_result: False` without crashing the whole batch [filtering/base.py:94-98](). |
| **Logging** | `tqdm` & `logger` | Provides a progress bar and final pass-rate statistics (e.g., "Filter complete: 8/10 passed") [filtering/base.py:118-123](). |

#### Skip Flags
The pipeline allows developers to bypass stages using `skip_stage1` and `skip_stage2` arguments [filtering/pipeline.py:34-35](). If `tool_schemas` are not provided, Stage 2 is automatically skipped for skills lacking documentation [filtering/base.py:214-216]().

Sources: [filtering/base.py:40-124](), [filtering/pipeline.py:29-53]()

---

# Page: Exploratory Skill Expansion

# Exploratory Skill Expansion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [expansion/__init__.py](expansion/__init__.py)
- [expansion/base.py](expansion/base.py)

</details>



The **Exploratory Skill Expansion** stage is the proactive pillar of the SkillX framework. While extraction and refinement focus on distilling existing experience, expansion focuses on growing the Skill Knowledge Base (KB) by discovering new capabilities. It identifies "blind spots" in the agent's current repertoire—specifically under-explored tools or frequent failure modes—and guides the agent to explore these areas to synthesize new, high-quality skills.

### Overview of the Expansion Pipeline

The expansion process follows a structured loop: analyzing historical performance, guiding environment exploration, and synthesizing new tasks from the resulting trajectories. This ensures the Skill KB evolves beyond the initial training distribution.

```mermaid
graph TD
    subgraph "Experience Analysis"
        A["Successful Trajectories"] --> B["ExperienceGuidedExplorer"]
        C["Failed Trajectories"] --> B
    end

    subgraph "Proactive Exploration"
        B -->|"Identify Gaps"| D["apis_to_explore"]
        B -->|"Identify Pitfalls"| E["apis_to_avoid"]
        D & E --> F["Environment Exploration"]
        F --> G["Exploration Trajectories"]
    end

    subgraph "Task Synthesis"
        G --> H["TaskSynthesizer"]
        H --> I["New Task Queries"]
        I --> J["Synthesized Trajectories"]
    end

    J -->|"Feed into Extraction"| K["Skill Library Growth"]

    style B stroke-width:2px
    style H stroke-width:2px
```
**Sources:** [README.md:64-70](), [expansion/base.py:10-90]()

---

### Experience-Guided Exploration

The core logic for identifying where the agent needs to improve resides in the `ExperienceGuidedExplorer`. This component implements the `BaseExpansionStrategy` to categorize API usage based on historical success and failure.

*   **API Categorization**: It examines trajectories to partition tools into `successful_apis`, `failed_apis`, and `unexplored_apis` [expansion/base.py:18-42]().
*   **Guidance Generation**: Based on this analysis, it constructs a structured exploration system prompt. This prompt instructs the agent to prioritize `apis_to_explore` while being cautious or avoiding `apis_to_avoid` [expansion/explorer.py:4-12]().
*   **Targeted Rollouts**: The explorer uses an `env_worker` to execute new trajectories in the environment, specifically targeting the identified gaps [expansion/base.py:44-67]().

For a detailed breakdown of the exploration logic and prompt construction, see **[Experience-Guided Exploration](#5.1)**.

**Sources:** [expansion/base.py:10-67](), [expansion/explorer.py:4-12]()

---

### Task Generation and Synthesis

Once exploration trajectories are collected, they must be converted into reusable training data. This is handled by the `TaskGenerator` and `TaskSynthesizer`.

*   **Trajectory-to-Task Conversion**: The `TaskSynthesizer` analyzes the raw actions taken during exploration and generates a natural language `query` that would realistically trigger those actions [expansion/base.py:69-90]().
*   **Structured Output**: Synthesized tasks are produced in a strict format containing the natural language query, a confidence score, and the expected action sequence [expansion/base.py:82-88]().
*   **Deduplication and Feedback**: The system ensures new tasks are not redundant compared to existing ones. These tasks are then converted back into trajectory formats using `tasks_to_trajectories()` to be processed by the standard extraction pipeline [expansion/task_generator.py:5-12]().

For details on the synthesis algorithms and output schemas, see **[Task Generation and Synthesis](#5.2)**.

**Sources:** [expansion/base.py:69-90](), [expansion/task_generator.py:5-12]()

---

### Technical Components Mapping

The following diagram bridges the high-level expansion concepts to the specific classes and methods implemented in the `expansion/` module.

```mermaid
classDiagram
    class BaseExpansionStrategy {
        <<abstract>>
        +analyze_experience(successful_trajs, failed_trajs)
        +explore(skill_library, env_worker, experience)
        +summarize(trajectories)
    }

    class ExperienceGuidedExplorer {
        +analyze_experience()
        +explore()
    }

    class TaskSynthesizer {
        +summarize(trajectories)
    }

    class TaskGenerator {
        +generate_tasks()
        +tasks_to_trajectories()
    }

    BaseExpansionStrategy <|-- ExperienceGuidedExplorer
    ExperienceGuidedExplorer --> TaskSynthesizer : "provides trajectories"
    TaskSynthesizer --> TaskGenerator : "outputs tasks"
```
**Sources:** [expansion/base.py:10-90](), [expansion/__init__.py:1-12]()

| Component | File Path | Role |
| :--- | :--- | :--- |
| `BaseExpansionStrategy` | [expansion/base.py:10-90]() | Abstract interface for expansion logic. |
| `ExperienceGuidedExplorer` | [expansion/explorer.py:4-12]() | Identifies API gaps and runs exploration. |
| `TaskSynthesizer` | [expansion/task_generator.py:5-12]() | Summarizes trajectories into NL tasks. |
| `TaskGenerator` | [expansion/task_generator.py:5-12]() | Manages the generation and conversion of task objects. |

---
**Next Steps:**
- To understand how exploration prompts are built, visit **[Experience-Guided Exploration](#5.1)**.
- To learn about the task synthesis formats, visit **[Task Generation and Synthesis](#5.2)**.

---

# Page: Experience-Guided Exploration

# Experience-Guided Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [expansion/explorer.py](expansion/explorer.py)
- [prompts/expansion_prompts.py](prompts/expansion_prompts.py)

</details>



The **Experience-Guided Exploration** stage is a proactive mechanism within the SkillX Expansion pillar designed to discover new skills by targeting under-explored tools and failure modes. Instead of random sampling, the `ExperienceGuidedExplorer` analyzes past agent performance to identify "knowledge gaps"—specifically APIs that have never been used successfully or those that consistently lead to trajectory failures.

## Overview and Purpose

The primary goal of the explorer is to generate high-quality, diverse trajectories that cover parts of the API surface area not yet captured in the `SkillLibrary`. It achieves this by:
1.  **Analyzing Experience**: Categorizing APIs from previous iterations into successful, failed, and unexplored sets.
2.  **Generating Guidance**: Constructing a specialized system prompt that instructs an agent to prioritize specific "APIs to explore" while avoiding "APIs to avoid" (already mastered).
3.  **Autonomous Rollouts**: Running the agent in the environment with a "curiosity-driven" objective rather than a specific task completion objective.

Sources: [expansion/explorer.py:16-28](), [prompts/expansion_prompts.py:120-173]()

---

## The Experience Analysis Logic

The `ExperienceGuidedExplorer` processes `Trajectory` objects to map out the "Code Entity Space" (the available APIs) based on their historical performance.

### API Classification
The function `analyze_experience` [expansion/explorer.py:90-169]() implements the core logic:
*   **Successful APIs**: Extracted from trajectories where `reward >= 0.999`.
*   **Failed APIs**: Extracted from trajectories where `reward < 0.999`.
*   **Unexplored APIs**: Calculated as the difference `failed_apis - successful_apis`.
*   **Missing APIs**: A more granular analysis that identifies APIs present in a successful trajectory for a specific task but missing from the "hardest" failed trajectory of that same task [expansion/explorer.py:141-159]().

### Tool Extraction
To perform this analysis, the explorer must parse raw trajectories into code entities. The `_extract_tools_from_trajectory` method identifies tool usage through three patterns:
1.  **OpenAI-style tool calls**: Checking `tool_calls` in assistant messages [expansion/explorer.py:70-75]().
2.  **Direct Tool Responses**: Checking messages with the `role: "tool"` [expansion/explorer.py:78-79]().
3.  **Python-style API calls**: Using regex `(apis\.\w+\.\w+)` to find explicit code calls like `apis.spotify.get_playlists()` in message content [expansion/explorer.py:81-87]().

### Experience Mapping Flow
The following diagram illustrates how natural language trajectories are converted into prioritized code entities.

**Trajectory Analysis to API Prioritization**
```mermaid
graph TD
    subgraph "Natural Language Trajectory Space"
        T1["Successful Trajectory (Task A)"]
        T2["Failed Trajectory (Task A)"]
        T3["Failed Trajectory (Task B)"]
    end

    subgraph "Experience Analysis (explorer.py)"
        EXT["_extract_tools_from_trajectory()"]
        GRP["Group by task_id"]
        DIFF["Calculate Difference (Success vs. Failure)"]
    end

    subgraph "Code Entity Space (API Priority)"
        SA["successful_apis (Avoid)"]
        UA["unexplored_apis (Prioritize)"]
        FA["failed_apis (Prioritize)"]
    end

    T1 --> EXT
    T2 --> EXT
    T3 --> EXT
    EXT --> GRP
    GRP --> DIFF
    DIFF --> SA
    DIFF --> UA
    DIFF --> FA
```
Sources: [expansion/explorer.py:63-88](), [expansion/explorer.py:90-169]()

---

## Exploration Guidance and Execution

Once the API sets are identified, the explorer builds a structured environment for the agent.

### System Prompt Construction
The explorer uses the `EXPERIENCE_GUIDED_EXPLORATION_PROMPT` [prompts/expansion_prompts.py:120-173](). This prompt injects:
*   `{environment_description}`: The API documentation or environment profile.
*   `{apis_to_explore}`: A list of `unexplored_apis` and `failed_apis` [expansion/explorer.py:158-168]().
*   `{apis_to_avoid}`: A list of `successful_apis` to prevent redundant data generation [expansion/explorer.py:166]().

### Exploration Workflow
The `explore` method [expansion/explorer.py:179-245]() executes the following sequence:
1.  **Filtering**: Removes whitelisted APIs (e.g., `login`, `apis.supervisor`) from the priority list to focus on domain-specific logic [expansion/explorer.py:171-178]().
2.  **Prompting**: Formats the guidance prompt with the analyzed experience.
3.  **Agent Interaction**: The agent is initialized with the exploration prompt. It performs up to `max_explore_steps` [expansion/explorer.py:56]().
4.  **Trajectory Capture**: Every step of the autonomous exploration is recorded as a new trajectory, which is later passed to the `TaskSynthesizer`.

**Exploration Execution Loop**
```mermaid
sequenceDiagram
    participant EGE as ExperienceGuidedExplorer
    participant LLM as LLM Client (llm/client.py)
    participant ENV as Environment (env_worker)
    
    EGE->>EGE: analyze_experience(trajectories)
    EGE->>EGE: _filter_apis(unexplored_apis)
    EGE->>LLM: Generate Exploration System Prompt
    Note over LLM: Injects {apis_to_explore} & {apis_to_avoid}
    
    loop max_explore_steps
        LLM->>ENV: Execute Action (apis.service.method)
        ENV-->>LLM: Return Tool Output / Feedback
        LLM->>LLM: Reasoning (Observation/Goal)
    end
    
    EGE->>EGE: Capture Exploration Trajectory
```
Sources: [expansion/explorer.py:179-245](), [prompts/expansion_prompts.py:120-173]()

---

## Implementation Details

### Key Methods in `ExperienceGuidedExplorer`

| Method | Role | Implementation Detail |
|:---|:---|:---|
| `__init__` | Configuration | Sets `max_explore_steps` (default 10) and `exploration_temperature` (default 1.0) [expansion/explorer.py:30-61](). |
| `analyze_experience` | Data Processing | Compares successful and failed trajectories to find "missing" APIs for specific tasks [expansion/explorer.py:90-169](). |
| `_extract_tools_from_trajectory` | Parsing | Uses regex and dict-key lookups to identify tool names in message history [expansion/explorer.py:63-88](). |
| `explore` | Orchestration | Coordinates the agent and environment to generate new exploration data [expansion/explorer.py:179-245](). |

### API Whitelist
The explorer maintains a hardcoded `api_whitelist` containing foundational APIs that should not be the focus of exploration but are necessary for environment operation:
*   `login`
*   `apis.api_docs`
*   `apis.supervisor`
*   `show_account`

These are filtered out of the `apis_to_explore` list to ensure the LLM focuses on complex functional workflows rather than authentication or documentation retrieval.

Sources: [expansion/explorer.py:60-61](), [expansion/explorer.py:171-178]()

---

# Page: Task Generation and Synthesis

# Task Generation and Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [expansion/task_generator.py](expansion/task_generator.py)
- [prompts/expansion_prompts.py](prompts/expansion_prompts.py)

</details>



The **Task Generation and Synthesis** stage is the final phase of the exploratory expansion pipeline. While the `ExperienceGuidedExplorer` is responsible for generating raw interaction data (trajectories) by probing under-explored APIs, the `TaskGenerator` and `TaskSynthesizer` classes transform these raw logs into structured, natural language task descriptions. These synthetic tasks are then fed back into the SkillX pipeline to verify the newly discovered capabilities and formalize them into the Skill Library.

### Implementation Overview

The logic for this stage is contained within `expansion/task_generator.py`. It utilizes LLM-based summarization to bridge the gap between low-level API call sequences and high-level user objectives.

| Class | Responsibility | Key Method |
| :--- | :--- | :--- |
| `TaskGenerator` | Extracts natural language queries from raw exploration trajectories. | `generate()` [expansion/task_generator.py:37-53]() |
| `TaskSynthesizer` | Creates full task objects including metadata, confidence scores, and expected action sequences. | `synthesize()` [expansion/task_generator.py:159-188]() |

---

### Task Generation Workflow

The `TaskGenerator` processes a list of trajectories to identify novel workflows that haven't been seen in the existing task set.

1.  **Trajectory Formatting**: The trajectory is converted into a readable text format using `_format_trajectory_for_summarize` [expansion/task_generator.py:85]().
2.  **LLM Prompting**: The generator sends the formatted trajectory and a list of `existing_tasks` to the LLM [expansion/task_generator.py:87-97](). The prompt instructs the LLM to "Generate realistic, everyday user tasks" [expansion/task_generator.py:90]() that correspond to the observed API usage.
3.  **Deduplication**: As tasks are generated, the system maintains a set of `existing` task strings to ensure no duplicates are added to the final list [expansion/task_generator.py:69-71]().
4.  **Parsing**: The LLM response is parsed using regex to extract content within `<task>` and `<query>` tags [expansion/task_generator.py:110-129]().

#### Data Flow: From Exploration to Query
The following diagram illustrates how system entities translate exploration behavior into the Natural Language Space.

**Trajectory-to-Query Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (expansion/task_generator.py)"
        T["Trajectory Object"] --> TG["TaskGenerator._generate_from_trajectory()"]
        TG --> LLM["LLM.chat()"]
        LLM --> P["_parse_queries_from_response()"]
    end

    subgraph "Natural Language Space (prompts/expansion_prompts.py)"
        SP["TASK_SUMMARIZE_SYSTEM_PROMPT"] -- "Defines Role" --> LLM
        UP["TASK_SUMMARIZE_USER_PROMPT"] -- "Provides Context" --> LLM
        P -- "Extracts" --> Q["<query> Natural Language Task"]
    end

    subgraph "Output Schema"
        Q --> Final["List[str] (Task Descriptions)"]
    end
```
Sources: [expansion/task_generator.py:78-108](), [prompts/expansion_prompts.py:311-344]()

---

### Task Synthesis

The `TaskSynthesizer` extends the generation process by creating a complete task metadata object. This object mimics the structure of benchmark tasks (like AppWorld or BFCL), allowing the synthetic tasks to be seamlessly re-injected into the inference and extraction pipelines.

#### Synthetic Task Schema
A synthesized task includes the following fields [expansion/task_generator.py:168-179]():
*   `task_id`: A unique identifier prefixed with `synthetic_` followed by a UUID.
*   `user_task` / `query`: The natural language description of the goal.
*   `confidence`: A float (0.0-1.0) indicating the LLM's certainty in the task's validity.
*   `action_sequence`: A string describing the expected steps to solve the task.
*   `source`: Hardcoded to `"exploration"`.
*   `benchmark`: The target benchmark name (e.g., `"appworld"`).

#### The Synthesis Pipeline
The synthesizer uses `TaskGenerator` internally but wraps the output in a structured dictionary.

**Synthesis Component Interaction**
```mermaid
graph LR
    subgraph "TaskSynthesizer Class"
        S["synthesize()"] --> ST["_synthesize_from_trajectory()"]
        ST --> GEN["TaskGenerator.generate()"]
    end

    subgraph "External Data"
        Traj["Exploration Trajectories"] --> S
        Exist["Existing Task List"] --> S
    end

    subgraph "Result Generation"
        ST --> UUID["uuid.uuid4()"]
        ST --> Dict["Dict (Synthetic Task)"]
    end
```
Sources: [expansion/task_generator.py:132-157](), [expansion/task_generator.py:211-230]()

---

### Integration and Feedback Loop

The purpose of synthesizing these tasks is to facilitate **tasks_to_trajectories()**. By generating a task that matches a successful exploration trajectory, SkillX can:
1.  Treat the exploration trajectory as a "Gold" solution for the new task.
2.  Pass this "Task + Trajectory" pair back into the `PlanExtractor` and `FunctionalSkillExtractor`.
3.  Formalize the "accidental" discovery made during exploration into a reusable `Skill` in the `SkillLibrary`.

#### Deduplication Logic
To prevent the library from bloating with redundant tasks, the `TaskGenerator` strictly enforces uniqueness:
*   It accepts an `existing_tasks` list [expansion/task_generator.py:41]().
*   It passes these to the LLM via the `old_objectives` variable in the prompt [expansion/task_generator.py:89]() to discourage similar outputs.
*   It performs a final membership check before adding a task to the output batch [expansion/task_generator.py:69]().

Sources: [expansion/task_generator.py:37-76](), [prompts/expansion_prompts.py:346-357]()

---

# Page: Inference: Skill Retrieval and Injection

# Inference: Skill Retrieval and Injection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference/__init__.py](inference/__init__.py)
- [inference/base.py](inference/base.py)

</details>



The Inference stage is the final phase of the SkillX pipeline, where the constructed **Skill Knowledge Base (Skill KB)** is utilized to enhance agent performance on new tasks. By transforming raw experience into a structured, hierarchical format, SkillX allows agents to bypass the "cold start" problem and avoid rediscovering common tool-use patterns or decomposition strategies.

The inference process primarily involves two components:
1.  **Skill Retrieval**: Dynamically fetching relevant plans and skills from the `SkillLibrary` based on the current task description.
2.  **Skill Injection**: Integrating the retrieved knowledge into the agent's prompt to guide its reasoning and execution.

### High-Level Inference Architecture

The following diagram illustrates how the inference components bridge the gap between Natural Language task descriptions and the execution of tool-based skills.

**SkillX Inference Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Description (User Query)"]
    end

    subgraph "Inference Engine (inference/)"
        Retriever["SkillRetriever (retriever.py)"]
        Rewriter["PlanRewriter (plan_rewriter.py)"]
    end

    subgraph "Code & Entity Space (skillx_db/)"
        PLib["Plan Library (plan.json)"]
        SLib["Skill Library (func_atomic_skills.json)"]
    end

    Task --> Retriever
    Retriever -- "Embedding Similarity" --> PLib
    Retriever -- "Embedding Similarity" --> SLib
    
    PLib -- "Retrieved Plans" --> Rewriter
    Rewriter -- "Adapted Plan" --> Agent["BenchmarkAgent (inference/benchmarks/)"]
    SLib -- "Retrieved Skills" --> Agent
    
    Agent -- "Tool Calls" --> Env["Benchmark Environment"]
```
**Sources:** [inference/base.py:7-98](), [inference/retriever.py:12-45](), [inference/plan_rewriter.py:10-25]()

---

### Skill Retrieval
The `SkillRetriever` class is responsible for searching the `SkillLibrary` to find the most relevant historical experiences for a given task. It uses an embedding-based approach (typically via `FAISS` or `HNSW` indices) to perform similarity searches across two distinct libraries: the **Plan Library** and the **Skill Library**.

*   **Plan Retrieval**: Finds high-level task decomposition strategies that match the user's intent.
*   **Skill Retrieval**: Fetches specific functional or atomic skills (Python-like subroutines or tool usage constraints) that are likely to be needed during execution.

For a deep dive into the retrieval mechanisms, similarity thresholds, and indexing, see **[Skill Retrieval](#6.1)**.

**Sources:** [inference/retriever.py:12-110](), [inference/base.py:7-47]()

---

### Plan Rewriting and Injection
Once plans and skills are retrieved, they must be "injected" into the agent's context. SkillX supports several execution modes, such as `plan_only`, `skill_only`, and the comprehensive `plan_with_skill` mode.

The `PlanRewriter` plays a crucial role here by taking a retrieved plan—which might be specific to a previous task's entities (e.g., a specific username or file path)—and adapting it to the current task context to ensure the agent isn't misled by outdated parameters.

**Benchmark-Specific Agents**
SkillX provides specialized agent implementations for different environments to handle their unique observation and action spaces:
*   `AppWorldAgent`: Optimized for multi-app interactive tasks.
*   `BFCLAgent`: Focused on precise tool calling.
*   `TauBenchAgent`: Designed for user-interactive retail/airline scenarios.

For details on how these agents integrate the skill library and the rewriting logic, see **[Plan Rewriting and Benchmark Agents](#6.2)**.

**Sources:** [inference/plan_rewriter.py:10-85](), [inference/base.py:49-98](), [README.md:134-155]()

---

### Summary of Inference Modes

The behavior of the `BaseAgent` is governed by the `mode` parameter, which determines how much of the Skill KB is exposed to the LLM.

| Mode | Description | Key Components Used |
| :--- | :--- | :--- |
| `vanilla` | Standard agent execution without external skill knowledge. | None |
| `plan_only` | Injects only the retrieved (and rewritten) high-level plans. | `PlanRewriter`, `SkillRetriever.retrieve_plan` |
| `skill_only` | Injects functional and atomic skills into the system prompt. | `SkillRetriever.retrieve_skills` |
| `plan_with_skill` | Full injection of both decomposition plans and implementation skills. | All Inference modules |

**Sources:** [inference/base.py:57-71](), [README.md:168-174]()

---

# Page: Skill Retrieval

# Skill Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/settings.py](config/settings.py)
- [inference/base.py](inference/base.py)
- [inference/retriever.py](inference/retriever.py)

</details>



The Skill Retrieval module is the primary interface for agents to access the accumulated knowledge within a `SkillLibrary` during inference. By leveraging embedding-based similarity, the `SkillRetriever` identifies relevant plans and modular skills (functional or atomic) that match a given natural language task description or query.

## Overview

The retrieval process bridges the gap between the agent's current task and the structured solutions stored in the knowledge base. It allows an agent to bootstrap its execution by following successful historical plans or by utilizing pre-defined Python-like skills to interact with complex APIs.

### Key Components

| Component | Role |
| :--- | :--- |
| `SkillRetriever` | The main service class that manages index lookup and similarity filtering. |
| `BaseSkillRetriever` | Abstract base class defining the required interface for retrieval services. |
| `SkillLibrary` | The container holding the extracted plans and skills to be queried. |
| `EmbeddingService` | Provides vector representations of tasks and skill documentation for similarity search. |

**Sources:**
- [inference/base.py:7-48]()
- [inference/retriever.py:12-37]()

---

## SkillRetriever Implementation

The `SkillRetriever` class implements the `BaseSkillRetriever` interface. It is designed to work with an embedding service to perform vector-based lookups against a `SkillLibrary`.

### Configuration and Initialization
The retriever is configured via the `EmbeddingConfig` dataclass, which specifies the index type and similarity thresholds used during search.

- **Similarity Threshold**: Defined by `similarity_threshold` (default: 0.45), this parameter ensures that only sufficiently relevant results are returned to the agent [[config/settings.py:13]]().
- **Index Type**: The system is designed to use `FAISS-HNSW` for efficient high-dimensional vector similarity searches [[config/settings.py:12]]().

### Retrieval Flow: Natural Language to Code Entities

The following diagram illustrates how the `SkillRetriever` maps a natural language task into the "Code Entity Space" by querying different components of the `SkillLibrary`.

**Diagram: Skill Retrieval Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Description (str)"]
        Query["Skill Query (str)"]
    end

    subgraph "Inference Logic (inference/retriever.py)"
        SR["SkillRetriever"]
        SR --> RP["retrieve_plan()"]
        SR --> RS["retrieve_skills()"]
    end

    subgraph "Code Entity Space (core/skill.py)"
        SL["SkillLibrary"]
        Planning["Planning (Dict[str, PlanSkill])"]
        Functional["Functional Skills (List[FunctionalSkill])"]
        Atomic["Atomic Skills (List[AtomicSkill])"]
    end

    Task --> RP
    Query --> RS
    RP --> Planning
    RS --> Functional
    RS --> Atomic
    
    Planning -.->|Matches Task ID| ResultPlan["Plan Objects"]
    Functional -.->|Embedding Similarity| ResultSkill["Skill Objects"]
```
**Sources:**
- [inference/retriever.py:12-92]()
- [core/skill.py:7-12]() (Implicit via SkillLibrary reference)

---

## Key Functions

### retrieve_plan()
This method searches the `planning` section of the `SkillLibrary`. It identifies high-level plans that were previously successful for tasks similar to the current one.

- **Input**: `task` (string description), `top_k` (number of plans to return).
- **Output**: A list of dictionaries containing the task ID, the step-by-step plan, and a similarity score.
- **Logic**: It iterates through `self.skill_library.planning` to find matches [[inference/retriever.py:45-64]]().

### retrieve_skills()
This method searches for specific code-level skills. It can distinguish between `functional` (high-level logic) and `atomic` (direct tool wrappers) skill types.

- **Input**: `query` (string), `skill_type` ("functional" or "atomic"), `top_k`.
- **Output**: A list of dictionaries containing the skill's code/documentation and its similarity score.
- **Logic**: It accesses the corresponding list in the `SkillLibrary` based on the `skill_type` parameter [[inference/retriever.py:66-91]]().

---

## FAISS-HNSW Indexing and Similarity

The system utilizes `FAISS` (Facebook AI Similarity Search) with an `HNSW` (Hierarchical Navigable Small World) index to manage the vector space. This allows for sub-linear search time even as the `SkillLibrary` grows across multiple iterations.

**Diagram: Embedding-Based Lookup Architecture**
```mermaid
sequenceDiagram
    participant A as Agent (BaseAgent)
    participant R as SkillRetriever
    participant E as EmbeddingService
    participant F as FAISS-HNSW Index

    A->>R: retrieve_skills("how to filter emails")
    R->>E: get_embedding("how to filter emails")
    E-->>R: [0.12, -0.05, ... vector]
    R->>F: search(vector, k=5)
    F-->>R: [Skill_ID_42, Skill_ID_12], [Distances]
    R->>R: filter_by_threshold(similarity_threshold=0.45)
    R-->>A: List[Skill Objects]
```

### Similarity Thresholds
The `similarity_threshold` in `EmbeddingConfig` is critical for agent performance. 
- If the threshold is too low, the agent may receive irrelevant code snippets that cause hallucination or syntax errors.
- If the threshold is too high, the agent may fail to retrieve useful skills that are phrased differently than the library's documentation.

**Sources:**
- [config/settings.py:9-15]()
- [inference/retriever.py:19-35]()

---

## Integration with Agents

The `SkillRetriever` is typically injected into a `BaseAgent` subclass (such as `AppWorldAgent` or `BFCLAgent`). During the agent's `run()` loop, it calls the retriever to populate its context window with relevant examples and reusable functions before generating the next action.

| Method | Usage in Agent |
| :--- | :--- |
| `retrieve_plan` | Called at the start of a task to provide a "roadmap" for the agent to follow. |
| `retrieve_skills` | Called dynamically when the agent needs specific tool-use logic or complex data processing. |

**Sources:**
- [inference/base.py:49-71]()
- [inference/retriever.py:12-17]()

---

# Page: Plan Rewriting and Benchmark Agents

# Plan Rewriting and Benchmark Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/benchmarks/appworld.py](inference/benchmarks/appworld.py)
- [inference/benchmarks/bfcl.py](inference/benchmarks/bfcl.py)
- [inference/benchmarks/tau2bench.py](inference/benchmarks/tau2bench.py)
- [inference/plan_rewriter.py](inference/plan_rewriter.py)

</details>



The inference stage of SkillX utilizes the **Plan Rewriter** and specialized **Benchmark Agents** to bridge the gap between static skill knowledge and dynamic task execution. While the `SkillRetriever` fetches relevant assets from the `SkillLibrary`, the `PlanRewriter` ensures that generic retrieved plans are adapted to the specific constraints and parameters of the current user query. Benchmark-specific agents then orchestrate the execution of these plans within their respective environments (AppWorld, BFCL, and τ²-Bench).

## Plan Rewriting for Task Adaptation

The `PlanRewriter` class in `inference/plan_rewriter.py` is responsible for transforming a retrieved plan—which may have been extracted from a different but similar task—into a tailored execution guide for the current task.

### Implementation and Logic
The rewriter uses an LLM to perform "plan grounding." For example, if a retrieved plan for "paying a phone bill" mentions a specific amount or date from a previous trajectory, the `PlanRewriter` modifies those details to match the current user's request.

| Component | Role |
| :--- | :--- |
| `PlanRewriter` | Main class for plan adaptation [inference/plan_rewriter.py:9-14](). |
| `rewrite()` | Async method that takes a `task` and `retrieved_plan` to produce a customized plan [inference/plan_rewriter.py:27-32](). |
| `llm` | The `LLM` client instance used to perform the transformation [inference/plan_rewriter.py:24](). |

### Data Flow: Retrieval to Execution
The following diagram illustrates how the `PlanRewriter` acts as a middleman between the `SkillRetriever` and the `BaseAgent` execution loop.

**Plan Adaptation Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query (Task)"]
        RetrievedPlan["Retrieved Plan (Template)"]
    end

    subgraph "Code Entity Space"
        PR["PlanRewriter (inference/plan_rewriter.py)"]
        LLM["LLM Client (llm/client.py)"]
        Agent["Benchmark Agent (inference/benchmarks/)"]
    end

    UserQuery --> PR
    RetrievedPlan --> PR
    PR -->|invoke| LLM
    LLM -->|Rewritten Plan| PR
    PR --> Agent
    Agent -->|Execute Steps| Environment["Benchmark Environment"]
```
**Sources:** [inference/plan_rewriter.py:9-47](), [llm/client.py:1-20]()

---

## Benchmark-Specific Agents

SkillX provides specialized agent implementations for different tool-use benchmarks. These agents inherit from a common `BaseAgent` and are designed to integrate the `SkillLibrary` into their specific prompting and execution loops.

### AppWorld Agent
The `AppWorldAgent` handles tasks in the AppWorld environment, which involves complex cross-app data flow (e.g., Venmo, Spotify, FileSystem).

*   **File:** `inference/benchmarks/appworld.py`
*   **Class:** `AppWorldAgent` [inference/benchmarks/appworld.py:7]()
*   **Key Methods:**
    *   `run(task)`: Orchestrates the full task execution by first retrieving skills/plans and then iterating through steps [inference/benchmarks/appworld.py:15-18]().
    *   `step(observation)`: Processes the environment's feedback to decide the next action [inference/benchmarks/appworld.py:10-13]().

### BFCL Agent
The `BFCLAgent` is optimized for the Berkeley Function Calling Leaderboard, focusing on precise API parameter selection and tool invocation.

*   **File:** `inference/benchmarks/bfcl.py`
*   **Class:** `BFCLAgent` [inference/benchmarks/bfcl.py:7]()
*   **Role:** Adapts retrieved functional skills into the specific function-calling format required by the BFCL evaluation harness [inference/benchmarks/bfcl.py:7-18]().

### τ²-Bench Agent
The `Tau2BenchAgent` manages long-horizon tasks in realistic service domains (e.g., airline booking, hotel reservations).

*   **File:** `inference/benchmarks/tau2bench.py`
*   **Class:** `Tau2BenchAgent` [inference/benchmarks/tau2bench.py:7]()
*   **Strategy:** Utilizes atomic skills extracted via omission-based detection to handle complex constraints in the τ²-Bench environment [inference/benchmarks/tau2bench.py:7-18]().

---

## Agent Integration Architecture

The benchmark agents serve as the execution context where the `SkillLibrary` (Code Entity Space) meets the task requirements (Natural Language Space).

**Agent System Architecture**
```mermaid
graph LR
    subgraph "Skill Library Context"
        Library["SkillLibrary (core/skill.py)"]
        Retriever["SkillRetriever (inference/retriever.py)"]
    end

    subgraph "Benchmark Agents (inference/benchmarks/)"
        AW["AppWorldAgent"]
        BFCL["BFCLAgent"]
        Tau["Tau2BenchAgent"]
    end

    subgraph "Task Execution"
        Rewriter["PlanRewriter (inference/plan_rewriter.py)"]
        Env["Benchmark API/Env"]
    end

    Library --> Retriever
    Retriever --> AW & BFCL & Tau
    AW & BFCL & Tau --> Rewriter
    Rewriter -->|Adapted Plan| AW & BFCL & Tau
    AW & BFCL & Tau -->|Tool Calls| Env
```

**Sources:** [inference/benchmarks/appworld.py:7-19](), [inference/benchmarks/bfcl.py:7-19](), [inference/benchmarks/tau2bench.py:7-19](), [inference/plan_rewriter.py:9-47]()

### Summary of Key Functions
| File Path | Entity | Purpose |
| :--- | :--- | :--- |
| `inference/plan_rewriter.py` | `PlanRewriter.rewrite` | Customizes a retrieved plan string for the current task [inference/plan_rewriter.py:27](). |
| `inference/benchmarks/appworld.py` | `AppWorldAgent.run` | Entry point for AppWorld task execution [inference/benchmarks/appworld.py:15](). |
| `inference/benchmarks/bfcl.py` | `BFCLAgent.run` | Entry point for BFCL function calling tasks [inference/benchmarks/bfcl.py:15](). |
| `inference/benchmarks/tau2bench.py` | `Tau2BenchAgent.run` | Entry point for τ²-Bench service-oriented tasks [inference/benchmarks/tau2bench.py:15](). |

**Sources:** [inference/plan_rewriter.py:1-47](), [inference/benchmarks/appworld.py:1-19](), [inference/benchmarks/bfcl.py:1-19](), [inference/benchmarks/tau2bench.py:1-19]()

---

# Page: LLM Client and Prompt System

# LLM Client and Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/__init__.py](llm/__init__.py)
- [prompts/__init__.py](prompts/__init__.py)
- [prompts/registry.py](prompts/registry.py)

</details>



The **LLM Client and Prompt System** forms the backbone of the SkillX pipeline, providing a unified interface for Large Language Model (LLM) interactions and a centralized repository for the complex prompts required for skill extraction, refinement, and expansion. By abstracting the communication logic and prompt management, SkillX ensures consistency across different benchmarks and robust handling of API failures.

### System Architecture

The interaction between the core pipeline and the LLM involves two primary components: the `LLM` client, which manages the network and execution logic, and the `PromptRegistry`, which manages the linguistic templates.

#### Natural Language to Code Entity Space Mapping

The following diagram illustrates how the system bridges high-level pipeline requests to specific code entities and LLM calls.

**LLM Interaction Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Pipeline Stages)"
        A["ExtractionStage"]
        B["RefinementStage"]
        C["ExpansionStage"]
    end

    subgraph "Code Entity Space (System Core)"
        D["PromptRegistry"]
        E["LLM Client"]
        F["ChatOpenAI Wrapper"]
    end

    A -- "get('plan_extraction')" --> D
    B -- "get('skill_merge')" --> D
    C -- "get('exploration')" --> D

    D -- "Template String" --> E
    E -- "ainvoke() / invoke()" --> F
    F -- "API Request" --> G["External LLM API"]
```
*Sources: [prompts/registry.py:10-44](), [llm/client.py:15-50]()*

---

### LLM Client

The `LLM` class is the primary interface for all model interactions within SkillX. Rather than calling model APIs directly, components use this wrapper to benefit from built-in resilience and validation features.

Key responsibilities include:
*   **Async Execution**: Native support for `ainvoke()` to facilitate high-throughput batch processing via `AsyncBatchProcessor`.
*   **Resilience**: Implementation of retry logic and exponential backoff for rate limits.
*   **Context Management**: Automatic halving of token limits when encountering context window errors.
*   **Output Validation**: Use of regex-based extractors to ensure the LLM response adheres to the expected tags (e.g., `<plan>`, `<skill>`, or `<feedback>`).

For details on implementation and configuration, see **[LLM Client](#7.1)**.

*Sources: [llm/client.py:15-120](), [llm/__init__.py:1-6]()*

---

### Prompt Registry and Modules

The `PromptRegistry` acts as a centralized clearinghouse for all system prompts. It organizes prompts by `prompt_type` and `benchmark`, allowing the system to tailor its extraction and filtering logic to the specific nuances of datasets like **AppWorld**, **BFCL**, or **τ²-Bench**.

#### Registry Mechanism
The registry uses a fallback mechanism: if a benchmark-specific prompt is not found, it defaults to a general template. This allows for rapid scaling to new benchmarks without rewriting every prompt.

| Prompt Type | Description | Module Reference |
| :--- | :--- | :--- |
| `plan_extraction` | Derives plans from trajectories | `plan_prompts.py` |
| `skill_extraction` | Converts plan steps to Python skills | `skill_prompts.py` |
| `general_filter` | Validates skill quality and syntax | `filter_prompts.py` |
| `skill_merge` | Consolidates similar skills | `merge_prompts.py` |
| `expansion` | Guides exploration of new APIs | `expansion_prompts.py` |

For details on prompt organization and the fallback mechanism, see **[Prompt Registry and Prompt Modules](#7.2)**.

**Prompt Resolution Logic**
```mermaid
graph TD
    Request["Request: get(type, benchmark)"]
    CheckBench{"Benchmark Specific?"}
    CheckDefault{"Default Available?"}
    ReturnBench["Return Benchmark Prompt"]
    ReturnDefault["Return Default Prompt"]
    ReturnEmpty["Return Empty String"]

    Request --> CheckBench
    CheckBench -- "Yes" --> ReturnBench
    CheckBench -- "No" --> CheckDefault
    CheckDefault -- "Yes" --> ReturnDefault
    CheckDefault -- "No" --> ReturnEmpty
```
*Sources: [prompts/registry.py:10-84](), [prompts/__init__.py:1-20]()*

---

### Child Pages
*   **[LLM Client](#7.1)**: Deep dive into the `LLM` class, async invocation, retry logic, and regex validation.
*   **[Prompt Registry and Prompt Modules](#7.2)**: Detailed breakdown of the `PromptRegistry` and the specific templates used across the SkillX pipeline.

---

# Page: LLM Client

# LLM Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [llm/__init__.py](llm/__init__.py)
- [llm/client.py](llm/client.py)

</details>



The `LLM` client serves as the unified abstraction layer for all Large Language Model interactions within the SkillX pipeline. It wraps the `langchain_openai.ChatOpenAI` class to provide robust execution features including asynchronous invocation, automated retry logic, regex-based output validation, and dynamic token limit management.

## Class Overview: `LLM`

The `LLM` class is defined in `llm/client.py` and is designed to handle the complexities of interacting with remote LLM APIs (such as OpenAI or compatible local servers like vLLM) while maintaining high reliability during long-running extraction and refinement tasks.

### Initialization and Configuration
When initialized, the client sets up its internal `ChatOpenAI` instance using parameters defined in the global settings or passed directly to the constructor.

| Parameter | Default | Description |
| :--- | :--- | :--- |
| `model` | `gpt-4.1-2025-04-14` | The target model identifier. |
| `max_tokens` | `10240` | The initial maximum token limit for responses. |
| `temperature` | `0.9` | Sampling temperature for generation. |
| `max_retries` | `10` | Number of times to attempt a request before failing. |
| `retry_delay` | `3` | Seconds to wait between retry attempts. |

**Sources:** [llm/client.py:19-62]()

---

## Data Flow and Execution Logic

The primary interface for the client is `ainvoke()`. This method manages the lifecycle of a single LLM request, applying validation and error handling strategies at each step.

### Execution Workflow
1.  **Message Conversion**: Converts a list of `MessageType` tuples (e.g., `("system", "content")`) into LangChain message objects (`SystemMessage`, `HumanMessage`, `AIMessage`) via `_convert_messages()`.
2.  **Async Invocation**: Calls the underlying `ChatOpenAI.ainvoke()` method.
3.  **Output Validation**:
    *   If a `regex_extractor` callback is provided, it is executed against the raw response text. If it returns `None`, the attempt is considered a failure, and a retry is triggered.
    *   If a `regex_pattern` is provided, the client verifies that the pattern exists in the response.
4.  **Error Handling**:
    *   **Token Limits**: If a context length error is detected, `_update_max_tokens()` halves the current `max_tokens` value and reinitializes the client for the next attempt.
    *   **Rate Limits**: Triggers a backoff and retry.
5.  **Cleanup**: On success, `_reset_max_tokens()` restores the token limit to its original value for future calls.

### Diagram: LLM Invocation and Validation
The following diagram illustrates how the `LLM` client bridges the gap between natural language prompts and the structured requirements of the SkillX pipeline.

"Natural Language Space" (Prompts) -> "Code Entity Space" (LLM Client)
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["Prompt_Templates"] --> B["Messages_List"]
    end

    subgraph "llm/client.py"
        B --> C["LLM.ainvoke()"]
        C --> D["_convert_messages()"]
        D --> E["ChatOpenAI.ainvoke()"]
        E --> F{"Validation_Check"}
        
        F -- "regex_extractor(text) == None" --> G["Retry_Logic"]
        F -- "re.search(regex_pattern) == False" --> G
        F -- "Success" --> H["_reset_max_tokens()"]
        
        G --> I{"Error_Type"}
        I -- "Context_Limit" --> J["_update_max_tokens()"]
        I -- "Rate_Limit" --> K["asyncio.sleep()"]
        J --> E
        K --> E
    end

    H --> L["Structured_Response"]
```
**Sources:** [llm/client.py:66-106](), [llm/client.py:108-188]()

---

## Key Features

### Regex-Based Validation
The client supports a `regex_extractor` callback pattern. This is heavily used throughout the SkillX pipeline (e.g., in `PlanExtractor` and `SkillExtractor`) to ensure that the LLM output conforms to specific XML-like tags (such as `<plan>`, `<skill>`, or `<task>`) required for downstream parsing.

**Sources:** [llm/client.py:112-112](), [llm/client.py:142-153]()

### Dynamic Token Scaling
If the LLM returns an error indicating that the maximum context length has been exceeded, the client does not immediately fail. Instead, it implements a "halving" strategy:
1.  The `current_max_tokens` is reduced by 50% (down to a minimum floor of 100).
2.  `_init_client()` is called to re-instantiate the `ChatOpenAI` object with the new limit.
3.  The request is retried.

**Sources:** [llm/client.py:78-89](), [llm/client.py:173-188]()

### Async Batch Support
While the `LLM` class handles individual requests, it is designed to be used in conjunction with the `AsyncBatchProcessor` (found in `utils/async_utils.py`). This allows the pipeline to process hundreds of trajectories or skills concurrently while the `LLM` class manages the per-request stability and rate-limiting.

### Diagram: Client State Management
This diagram shows how the `LLM` class manages its internal state across multiple attempts.

```mermaid
graph LR
    subgraph "llm/client.py"
        START["Start_ainvoke"] --> ATTEMPT["Try_LLM_Call"]
        ATTEMPT -- "Context_Length_Error" --> SCALE["_update_max_tokens()"]
        SCALE --> REINIT["_init_client()"]
        REINIT --> ATTEMPT
        
        ATTEMPT -- "Success" --> RESET["_reset_max_tokens()"]
        RESET --> END["Return_Text"]
    end
```
**Sources:** [llm/client.py:78-89](), [llm/client.py:166-188]()

## Summary of Key Functions

| Function | Role |
| :--- | :--- |
| `_init_client()` | Instantiates the `ChatOpenAI` object with current settings. |
| `_convert_messages()` | Transforms raw tuples into LangChain message objects. |
| `ainvoke()` | The main async entry point with retries and validation. |
| `_update_max_tokens()` | Adjusts the token ceiling downward upon context errors. |
| `_reset_max_tokens()` | Restores the token ceiling to initial values upon success. |

**Sources:** [llm/client.py:19-188]()

---

# Page: Prompt Registry and Prompt Modules

# Prompt Registry and Prompt Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/expansion_prompts.py](prompts/expansion_prompts.py)
- [prompts/filter_prompts.py](prompts/filter_prompts.py)
- [prompts/merge_prompts.py](prompts/merge_prompts.py)
- [prompts/plan_prompts.py](prompts/plan_prompts.py)
- [prompts/registry.py](prompts/registry.py)
- [prompts/skill_prompts.py](prompts/skill_prompts.py)

</details>



The **Prompt Registry** and its associated **Prompt Modules** constitute the central management system for all Natural Language instructions used across the SkillX pipeline. This system provides a unified interface for retrieving benchmark-specific prompts while maintaining a robust fallback mechanism to ensure cross-benchmark compatibility.

## 1. PromptRegistry Overview

The `PromptRegistry` class, defined in `prompts/registry.py`, serves as the global coordinator for prompts used in extraction, filtering, merging, and summarization. It organizes prompts into a nested dictionary structure where the primary key is the `prompt_type` and the secondary key is the `benchmark` name [prompts/registry.py:10-17]().

### Key Functions
- **`get(prompt_type, benchmark)`**: Retrieves the most specific prompt available. If a benchmark-specific prompt (e.g., `appworld`) does not exist for a given type, it automatically falls back to the `default` prompt [prompts/registry.py:47-59]().
- **`register(prompt_type, benchmark, prompt)`**: Allows dynamic addition of new prompts to the registry at runtime [prompts/registry.py:61-73]().

### Prompt Types and Organization
The registry manages several categories of prompts, each mapped to specific pipeline stages:

| Prompt Type | Description | Source Module |
| :--- | :--- | :--- |
| `plan_extraction` | Distilling trajectories into step-by-step plans. | `plan_prompts.py` |
| `plan_combine` | Merging multiple plan candidates for the same task. | `plan_prompts.py` |
| `skill_extraction` | Converting trajectory steps into reusable skills. | `skill_prompts.py` |
| `tool_summary` | Compressing verbose environment feedback. | `registry.py` (inline) |
| `general_filter` | Stage 1 quality control (domain specificity, reusability). | `filter_prompts.py` |
| `tool_filter` | Stage 2 validation (schema and parameter compliance). | `filter_prompts.py` |
| `skill_merge` | Consolidating similar skills into one comprehensive entry. | `merge_prompts.py` |

**Sources:** [prompts/registry.py:17-44](), [prompts/registry.py:58-59]()

---

## 2. Prompt Modules and Implementation

The registry imports logic from specialized modules that define the actual instruction strings. These prompts are designed to bridge the gap between high-level task goals and specific code-level API interactions.

### 2.1 Plan Prompts (`plan_prompts.py`)
Used by the `PlanExtractor` to identify functional capabilities and abstract them into sub-goals.
- **Focus**: Removing non-essential steps (debugging, exploration) and ensuring reusability [prompts/plan_prompts.py:20-33]().
- **Output Format**: Enforces a strict `<plan>` tag format with numbered steps and associated "key APIs used" [prompts/plan_prompts.py:36-43]().

### 2.2 Skill Prompts (`skill_prompts.py`)
Powers the `FunctionalSkillExtractor` and `AtomicSkillExtractor`.
- **Functional Skills**: Uses a "modify/add/keep" logic to update the Skill Library based on successful trajectories [prompts/skill_prompts.py:31-46]().
- **Atomic Skills**: Focuses on tool-centric documentation and usage examples, particularly for the $\tau^2$-Bench style [prompts/skill_prompts.py:99-120]().

### 2.3 Filter Prompts (`filter_prompts.py`)
Contains the logic for the `TwoStageFilterPipeline`.
- **Stage 1 (General)**: Evaluates "good" vs "bad" skills based on domain specificity and Python style [prompts/filter_prompts.py:4-46]().
- **Stage 2 (Tool)**: Validates tool calls against their actual specifications/schemas [prompts/filter_prompts.py:77-89]().

### 2.4 Merge Prompts (`merge_prompts.py`)
Guides the `SkillMerger` in consolidating clusters.
- **Guidelines**: Focuses on generality (covering edge cases) and atomicity (avoiding over-complex merged skills) [prompts/merge_prompts.py:41-49]().

**Sources:** [prompts/plan_prompts.py:4-62](), [prompts/skill_prompts.py:4-97](), [prompts/filter_prompts.py:91-105](), [prompts/merge_prompts.py:3-60]()

---

## 3. Data Flow: From Registry to LLM

The following diagram illustrates how the `PromptRegistry` acts as the intermediary between the pipeline logic (Code Entity Space) and the LLM instructions (Natural Language Space).

### Prompt Retrieval and Injection Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["PlanExtractor"] -- "get('plan_extraction', 'appworld')" --> B["PromptRegistry"]
        C["SkillMerger"] -- "get('skill_merge', 'tau2bench')" --> B
        D["TwoStageFilterPipeline"] -- "get('general_filter')" --> B
    end

    subgraph "Natural Language Space (Prompts)"
        B -- "Fallback to default" --> E["plan_prompts.py"]
        B -- "Specific benchmark prompt" --> F["skill_prompts.py"]
        B -- "Quality guidelines" --> G["filter_prompts.py"]
    end

    E --> H["LLM.ainvoke()"]
    F --> H
    G --> H
    
    H -- "Regex Extraction" --> I["Structured Skill/Plan"]
```
**Sources:** [prompts/registry.py:47-59](), [prompts/plan_prompts.py:3-5](), [prompts/filter_prompts.py:91-98]()

---

## 4. Benchmark Fallback Mechanism

The `PromptRegistry` ensures that the pipeline can run on any benchmark, even if specific prompts haven't been written for it, by defaulting to a standard set of instructions.

### Fallback Logic Diagram
```mermaid
flowchart TD
    Start["Request Prompt (Type, Benchmark)"] --> CheckSpecific{"Is Benchmark in _prompts[Type]?"}
    CheckSpecific -- "Yes" --> ReturnSpecific["Return _prompts[Type][Benchmark]"]
    CheckSpecific -- "No" --> CheckDefault{"Is 'default' in _prompts[Type]?"}
    CheckDefault -- "Yes" --> ReturnDefault["Return _prompts[Type]['default']"]
    CheckDefault -- "No" --> ReturnEmpty["Return Empty String"]

    subgraph "PromptRegistry Class"
        CheckSpecific
        CheckDefault
    end
```
**Sources:** [prompts/registry.py:58-59]()

## 5. Expansion Prompts (`expansion_prompts.py`)

The expansion module uses specialized prompts to drive proactive exploration.
- **`EXPLORATION_SYSTEM_PROMPT`**: Sets the role of an "Intelligent Environment Explorer" and defines strategies for "Initial Mapping" vs "Deep Exploration" [prompts/expansion_prompts.py:7-56]().
- **`EXPERIENCE_GUIDED_EXPLORATION_PROMPT`**: Injects lists of `apis_to_explore` and `apis_to_avoid` into the system prompt to focus the agent on failed or unexplored tools [prompts/expansion_prompts.py:120-168]().

**Sources:** [prompts/expansion_prompts.py:1-168]()

---

# Page: Skill Knowledge Base: skillx_db

# Skill Knowledge Base: skillx_db

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json](skillx_db/appworld/vanilla-iter1/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter1/plan.json](skillx_db/appworld/vanilla-iter1/plan.json)
- [skillx_db/appworld/vanilla-iter2/func_atomic_skills.json](skillx_db/appworld/vanilla-iter2/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter2/plan.json](skillx_db/appworld/vanilla-iter2/plan.json)
- [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json](skillx_db/appworld/vanilla-iter3/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter3/plan.json](skillx_db/appworld/vanilla-iter3/plan.json)

</details>



The `skillx_db/` directory serves as the persistent storage for the SkillX Knowledge Base (KB). It contains the structured output of the extraction, refinement, and expansion pipelines across multiple iterations. This database acts as the "memory" of the system, allowing agents to reuse complex logic and high-level plans derived from previous successful trajectories.

## Iteration Structure

The KB is organized by benchmark (e.g., `appworld`, `tau-bench`, `bfcl`) and further subdivided into iteration epochs. This structure allows for tracking the evolution of skills and plans as the agent gains more experience.

*   **`vanilla-iter1/`**: The initial KB generated from the first pass of successful trajectories.
*   **`vanilla-iter2/`**: An evolved KB incorporating refined skills and potentially new skills discovered through exploratory expansion.
*   **`vanilla-iter3/`**: The most mature version of the KB, typically featuring more generalized and consolidated skills.

### KB Evolution Overview
The following diagram illustrates how data flows from the code-based API space into the structured Knowledge Base across iterations.

**Knowledge Base Evolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task: 'Find oldest song'"]
    end

    subgraph "SkillX Pipeline"
        Traj["Agent Trajectories"]
        Ext["Extraction Pipeline"]
        Ref["Refinement Pipeline"]
    end

    subgraph "skillx_db Entity Space"
        Iter1["vanilla-iter1/"]
        Iter2["vanilla-iter2/"]
        Iter3["vanilla-iter3/"]
        
        P1["plan.json (Step-by-step)"]
        S1["func_atomic_skills.json (Python Code)"]
    end

    Task --> Traj
    Traj --> Ext
    Ext --> Iter1
    Iter1 --> Ref
    Ref --> Iter2
    Iter2 --> Iter3
    
    Iter1 --> P1
    Iter1 --> S1
```
**Sources:** [skillx_db/appworld/vanilla-iter1/plan.json:1-13](), [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:1-14]()

---

## Plan Library: `plan.json`

The `plan.json` file maps natural language task descriptions to high-level execution strategies. Each entry provides a sequence of steps that describe how to solve a specific problem using the available API tools.

For details, see [Plan Library Format and Content](#8.1).

### Key Characteristics
*   **Task Mapping**: Direct association between a task string and a commented multi-step plan [skillx_db/appworld/vanilla-iter1/plan.json:4-12]().
*   **API Anchoring**: Each step explicitly mentions the "Key APIs used", such as `apis.spotify.login` or `apis.phone.search_contacts` [skillx_db/appworld/vanilla-iter1/plan.json:8-10]().
*   **Logic Encapsulation**: Plans handle cross-app data flow, such as retrieving a roommate's email from the `phone` app to filter transactions in the `venmo` app [skillx_db/appworld/vanilla-iter1/plan.json:10]().

**Sources:** [skillx_db/appworld/vanilla-iter1/plan.json:1-13]()

---

## Skills Library: `func_atomic_skills.json`

The `func_atomic_skills.json` file contains the actual executable code blocks (skills) and their documentation. These skills are more granular than plans and represent reusable logic units.

For details, see [Functional and Atomic Skills Library Format and Content](#8.2).

### Skill Components
Every skill in the library follows a standardized 5-key schema:
1.  **`name`**: A descriptive identifier (e.g., `"spotify find oldest song by release date"`) [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:5]().
2.  **`document`**: Detailed docstring explaining parameters, outputs, and requirements like session variables [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:6]().
3.  **`content`**: The executable Python code that implements the logic [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:7]().
4.  **`tools`**: A list of the underlying API tools called by the skill [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:8-10]().
5.  **`metadata`**: Includes `filter_result` and `embedding_text` used for retrieval [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:12-13]().

### Common Patterns
The skills library captures complex interaction patterns that are frequently reused:
*   **Pagination**: Skills like `spotify get songs in liked albums` encapsulate `while True` loops to exhaustively fetch paged API results [skillx_db/appworld/vanilla-iter2/func_atomic_skills.json:7]().
*   **Fetch-Filter-Act**: Logic that retrieves data (e.g., `apis.file_system.show_directory`), filters it locally, and returns a refined list [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:20]().

**Mapping: Natural Language to Code Entity Space**
```mermaid
classDiagram
    class UserTask {
        "Find oldest song"
    }
    class PlanEntry {
        "step 6: Identify oldest"
        "key APIs: apis.spotify.show_song"
    }
    class SkillEntity {
        name: "spotify find oldest song"
        content: "for song_id in song_ids: ..."
        tools: ["apis.spotify.show_song"]
    }
    class API_Tool {
        apis.spotify.show_song(song_id)
    }

    UserTask --> PlanEntry : "Mapped in plan.json"
    PlanEntry --> SkillEntity : "Logic abstracted into"
    SkillEntity --> API_Tool : "Invokes"
```
**Sources:** [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:2-11](), [skillx_db/appworld/vanilla-iter1/plan.json:12]()

---

## Cross-Iteration Improvements

As the pipeline moves from `iter1` to `iter3`, the Knowledge Base demonstrates several types of growth:

| Feature | Iteration 1 | Iteration 3 |
| :--- | :--- | :--- |
| **Generality** | Specific to simple tasks. | Generalized to handle complex constraints (e.g., `upgrade_only` policies) [skillx_db/appworld/vanilla-iter3/plan.json:6](). |
| **Robustness** | Basic error handling. | Includes "No songs found" fallbacks and case-insensitive matching [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json:7, 19](). |
| **Complexity** | Single-app focus. | Multi-app workflows (e.g., Spotify backup to FileSystem + Account termination) [skillx_db/appworld/vanilla-iter3/plan.json:11](). |

**Sources:** [skillx_db/appworld/vanilla-iter1/plan.json:1-13](), [skillx_db/appworld/vanilla-iter3/plan.json:1-11](), [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json:1-20]()

---

# Page: Plan Library Format and Content

# Plan Library Format and Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skillx_db/appworld/vanilla-iter1/plan.json](skillx_db/appworld/vanilla-iter1/plan.json)
- [skillx_db/appworld/vanilla-iter2/plan.json](skillx_db/appworld/vanilla-iter2/plan.json)
- [skillx_db/appworld/vanilla-iter3/plan.json](skillx_db/appworld/vanilla-iter3/plan.json)

</details>



The Plan Library is a structured repository of high-level execution strategies derived from successful agent trajectories. Stored in `plan.json`, it serves as a bridge between natural language user queries and the concrete API sequences required to fulfill them. This library is used during inference to provide the agent with a "mental model" of how to decompose complex tasks into logical steps.

## Plan Schema and Structure

The `plan.json` file is a JSON object containing metadata about the training iteration and a mapping of task descriptions to their corresponding step-by-step plans.

| Key | Type | Description |
| :--- | :--- | :--- |
| `train_epoch` | Integer | Indicates the iteration number (e.g., 1, 2, or 3) of the SkillX pipeline. |
| `plan` | Object | A dictionary where keys are natural language task strings and values are formatted plan strings. |

### Plan String Format
Each value in the `plan` object follows a strict comment-based structure:
1.  **Step numbering**: `# step N:` prefix for each logical unit.
2.  **Description**: A natural language explanation of the sub-task.
3.  **API Attribution**: A `key APIs used:` suffix listing the specific tools required for that step.

**Example entry:**
[skillx_db/appworld/vanilla-iter1/plan.json:3-4]()
```json
{
    "plan": {
        "What is the title of the most-liked song in my Spotify playlists.": "# step 1: Retrieve stored Spotify credentials to authenticate; key APIs used: apis.supervisor.show_account_passwords\n# step 2: Log in to Spotify using the retrieved credentials; key APIs used: apis.spotify.login\n# step 3: Fetch all playlists from the user's library by paginating through results; key APIs used: apis.spotify.show_playlist_library\n# step 4: Iterate through all songs in the playlists, fetching each song's details to find the highest like count; key APIs used: apis.spotify.show_song\n# step 5: Return the title of the song with the highest like count; key APIs used: apis.supervisor.complete_task"
    }
}
```

Sources: [skillx_db/appworld/vanilla-iter1/plan.json:1-4](), [skillx_db/appworld/vanilla-iter2/plan.json:1-4]()

---

## Core Patterns in the Plan Library

The plans captured in the library demonstrate several recurring architectural patterns necessary for cross-app task completion.

### 1. Authentication Lifecycle
Almost every plan involving protected user data begins with a credential retrieval and login sequence. This typically involves the `supervisor` tool to fetch passwords and the target app's `login` tool.
*   **Step 1**: `apis.supervisor.show_account_passwords`
*   **Step 2**: `apis.spotify.login` or `apis.venmo.login`

### 2. Pagination and Iteration
Plans explicitly describe the need to handle large datasets through pagination. This is common in Spotify (libraries, playlists) and Venmo (social feeds).
*   **Pattern**: "Retrieve all... by paging through results until no more items are returned."
*   **Tools**: `apis.spotify.show_song_library`, `apis.venmo.show_social_feed`.

### 3. Cross-App Data Flow
The library contains plans that bridge data between disparate systems, such as finding a contact in the `Phone` app to use their email in a `Venmo` transaction.

#### Data Flow: Phone -> Venmo
Title: "Cross-App Data Flow: Phone to Venmo"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'Like transactions from roommates'"]
    end

    subgraph "Code Entity Space (Plan Steps)"
        S1["Step 1: apis.phone.login"]
        S2["Step 2: apis.phone.search_contacts(relationship='roommate')"]
        S3["Step 3: apis.venmo.login"]
        S4["Step 4: apis.venmo.show_social_feed"]
        S5["Step 5: Local Filtering (Match emails)"]
        S6["Step 6: apis.venmo.like_transaction"]
    end

    Task --> S1
    S2 -- "Returns Emails" --> S5
    S4 -- "Returns Transactions" --> S5
    S5 --> S6
```
Sources: [skillx_db/appworld/vanilla-iter1/plan.json:8-10]()

---

## Evolution Across Iterations (iter1 to iter3)

As the SkillX pipeline progresses through iterations, the plans in `plan.json` evolve in specificity and robustness.

### Refinement and Optimization
*   **Iter 1**: Plans focus on basic success paths.
*   **Iter 2**: Plans begin to incorporate more detailed local logic descriptions (e.g., "local aggregation and comparison").
*   **Iter 3**: Plans become more comprehensive, often including cleanup steps or handling more complex file system operations.

### Example: Spotify Library Backup
In Iteration 3, the plans demonstrate sophisticated multi-step workflows involving `Spotify`, `FileSystem`, and `Supervisor`.

Title: "Complex Multi-App Plan Structure (Iter 3)"
```mermaid
graph LR
    subgraph "Step-by-Step Execution (plan.json)"
        P1["Auth: apis.spotify.login, apis.file_system.login"]
        P2["Collect: apis.spotify.show_song_library, apis.spotify.show_playlist_library"]
        P3["Fetch Details: apis.spotify.show_song"]
        P4["Write: apis.file_system.create_file"]
        P5["Cleanup: apis.spotify.delete_account"]
        P6["End: apis.supervisor.complete_task"]
    end

    P1 --> P2 --> P3 --> P4 --> P5 --> P6
```
Sources: [skillx_db/appworld/vanilla-iter3/plan.json:11-12](), [skillx_db/appworld/vanilla-iter2/plan.json:5-7]()

---

## Technical Implementation and Data Flow

The `PlanExtractor` is responsible for generating these JSON objects by analyzing successful trajectories.

1.  **Extraction**: The `PlanExtractor.extract()` method uses an LLM to summarize a trajectory into the `# step N` format [extraction/plan_extractor.py]().
2.  **Storage**: The `SkillLibraryExporter` writes the resulting dictionary to the `skillx_db/{benchmark}/{iteration}/plan.json` path [core/skill.py]().
3.  **Retrieval**: During inference, the `SkillRetriever.retrieve_plan()` function performs a similarity search between a new user query and the keys in `plan.json` to find the most relevant execution strategy [inference/retriever.py]().

### Plan Retrieval Logic
Title: "Inference-Time Plan Retrieval"
```mermaid
sequenceDiagram
    participant User as "User Query"
    participant R as "SkillRetriever (inference/retriever.py)"
    participant DB as "plan.json (skillx_db)"
    participant A as "Agent Prompt"

    User->>R: "How many songs are in my Spotify?"
    R->>DB: Search keys for similarity
    DB-->>R: Returns "What is the title of... Spotify playlists"
    R->>A: Inject Plan: "# step 1: Auth... # step 2: Fetch..."
```
Sources: [skillx_db/appworld/vanilla-iter1/plan.json:4](), [skillx_db/appworld/vanilla-iter3/plan.json:4]()

---

# Page: Functional and Atomic Skills Library Format and Content

# Functional and Atomic Skills Library Format and Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json](skillx_db/appworld/vanilla-iter1/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter2/func_atomic_skills.json](skillx_db/appworld/vanilla-iter2/func_atomic_skills.json)
- [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json](skillx_db/appworld/vanilla-iter3/func_atomic_skills.json)

</details>



This page provides a technical deep dive into the `func_atomic_skills.json` schema and the semantic patterns of the skills stored within the SkillX Knowledge Base. These skills represent modular, executable Python-like snippets that encapsulate complex multi-step tool interactions.

## 1. Skill Library Schema Overview

The `func_atomic_skills.json` file is an array of skill objects, each containing five core keys that facilitate extraction, filtering, and retrieval.

| Key | Type | Description |
| :--- | :--- | :--- |
| `name` | `str` | A unique, descriptive identifier for the skill (e.g., `spotify find oldest song by release date`). |
| `document` | `str` | A docstring following NumPy/Google style, detailing parameters, outputs, and notes. |
| `content` | `str` | The executable Python-like logic that interacts with `apis.<domain>.<tool>`. |
| `tools` | `list[str]` | A list of fully qualified API names used within the `content`. |
| `metadata` | `dict` | (Implicit in `Skill` model) Contains iteration counts, success rates, and source trajectory IDs. |

### Data Flow to Persistence
The `SkillLibraryExporter` handles the serialization of these objects.
Sources: `skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:2-11` (), `skillx_db/appworld/vanilla-iter2/func_atomic_skills.json:4-12` ().

## 2. Structural Patterns in Skill Content

Skills in SkillX are not just single API wrappers; they implement complex control flows and data processing patterns.

### 2.1. Supervisor Authentication Pattern
Many skills require session-based authentication. The library handles this by either passing an `access_token` as a parameter or assuming a session variable.

```python
# Example: Passing token to sub-tools
all_files = apis.file_system.show_directory(
    access_token=access_token,
    directory_path=directory_path,
    entry_type='files'
)
```
Sources: `skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:20-20` ().

### 2.2. Pagination Handler Pattern
To prevent memory overflow and handle large datasets (e.g., Spotify libraries), skills implement `while True` loops with `page_index` and `page_limit`.

```mermaid
graph TD
    "START"["Start Pagination Loop"] --> "CALL_API"["apis.domain.tool(page_index=page)"]
    "CALL_API" --> "CHECK_EMPTY"{"Is batch empty?"}
    "CHECK_EMPTY" -- "Yes" --> "END"["Break & Return Accumulated Data"]
    "CHECK_EMPTY" -- "No" --> "EXTEND"["List.extend(batch)"]
    "EXTEND" --> "INC"["page += 1"]
    "INC" --> "CALL_API"
```
Sources: `skillx_db/appworld/vanilla-iter2/func_atomic_skills.json:7-7` ().

### 2.3. Fetch-Filter-Act Pipelines
This is the most common functional skill pattern, where data is fetched from one tool, filtered via Python logic, and then used to query another tool.

**Example: `identify debtors and get contact emails`**
1.  **Fetch**: Compare `expected_shares` vs `paid_people`.
2.  **Filter**: Identify `people_who_need_to_pay`.
3.  **Act**: Loop through names and call `apis.phone.search_contacts`.
Sources: `skillx_db/appworld/vanilla-iter2/func_atomic_skills.json:21-21` ().

## 3. Skill Evolution Across Iterations

The skill library grows in both volume and complexity across the three iterations (`vanilla-iter1` to `vanilla-iter3`).

### Evolution of Complexity
*   **Iter 1 (Atomic/Simple Functional)**: Focuses on single-tool filtering, such as `file system find specific bills` using `apis.file_system.show_directory` with basic Python `if` statements. [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:18-24]().
*   **Iter 2 (Multi-Tool Functional)**: Introduces cross-domain logic, such as linking Spotify song IDs to User ratings or Phone contacts to Email addresses. [skillx_db/appworld/vanilla-iter2/func_atomic_skills.json:19-25]().
*   **Iter 3 (Refined/Robust)**: Includes advanced error handling, path normalization (e.g., handling `~/` in file paths), and optimized search (e.g., `find directory by structure`). [skillx_db/appworld/vanilla-iter3/func_atomic_skills.json:32-34]().

## 4. Technical Implementation: Code to Logic Mapping

The following diagram bridges the Natural Language descriptions in the skill library to the specific Code Entities used in the `content` field.

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space (Document)"
        "NL_DESC"["'Find the song with the highest like count'"]
        "NL_PARAM"["'unique_song_ids'"]
    end

    subgraph "Code Entity Space (Content)"
        "PY_VAR"["most_liked_song = None"]
        "PY_LOOP"["for song_id in unique_song_ids:"]
        "TOOL_CALL"["apis.spotify.show_song(song_id=song_id)"]
        "PY_LOGIC"["if like_count > max_likes:"]
    end

    "NL_DESC" -.-> "PY_LOGIC"
    "NL_PARAM" -.-> "PY_LOOP"
    "TOOL_CALL" -- "Returns" --> "PY_LOGIC"
```
Sources: `skillx_db/appworld/vanilla-iter3/func_atomic_skills.json:5-7` ().

### Path Normalization and Tool Integration
Skills often handle the "glue logic" that raw API tools lack, such as recursive directory searching or case-insensitive string matching.

| Skill Feature | Implementation in `content` | Tool Referenced |
| :--- | :--- | :--- |
| **Recursive Search** | `recursive=True` | `apis.file_system.show_directory` |
| **Case-Insensitivity** | `.lower() == target.lower()` | `apis.spotify.show_song` |
| **Set Deduplication** | `matching_song_ids = set()` | Multiple tools |

Sources: `skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:33-33` (), `skillx_db/appworld/vanilla-iter3/func_atomic_skills.json:20-20` ().

## 5. Embedding and Retrieval Format

Each skill entry contains an `embedding_text` field. This is a concatenated string of the `name`, `document`, and `content`.

```python
# Generated in clustering/embedding.py
embedding_text = f"{skill.name}\n{skill.document}\n{skill.content}"
```

This text is used by the `SkillRetriever` to populate a FAISS index. During inference, the agent's current task query is compared against these `embedding_text` blocks to find the most relevant code snippets.
Sources: `skillx_db/appworld/vanilla-iter1/func_atomic_skills.json:13-13` (), `skillx_db/appworld/vanilla-iter2/func_atomic_skills.json:14-14` ().

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/__init__.py](utils/__init__.py)
- [utils/async_utils.py](utils/async_utils.py)
- [utils/logging.py](utils/logging.py)

</details>



The `utils/` module provides shared infrastructure for the SkillX pipeline, focusing on performance through asynchronous execution and system visibility through structured logging [utils/__init__.py:1-11](). These utilities ensure that high-volume operations like skill extraction and filtering are both efficient and observable.

### Async Batch Processing

To handle the large-scale processing requirements of agent trajectories and skill libraries, SkillX utilizes a specialized `AsyncBatchProcessor` [utils/async_utils.py:13-18](). This utility allows the system to execute LLM calls and data transformations concurrently while maintaining control over system resources.

The processor implements a semaphore-based concurrency model [utils/async_utils.py:79](), ensuring that the pipeline does not overwhelm external API rate limits or local memory. It provides built-in progress tracking via `tqdm` and robust error isolation, where a failure in a single item does not terminate the entire batch [utils/async_utils.py:85-92]().

For details, see [Async Batch Processor](#9.1).

### Logging

SkillX maintains a centralized logging configuration to provide consistent debugging information across the extraction, refinement, and expansion stages. The logging utility supports both console output and file-based persistence [utils/logging.py:24-27]().

Standardized loggers are initialized throughout the codebase using `get_logger(__name__)` [utils/logging.py:36-47](), allowing for granular control over log levels and clear identification of which module (e.g., `clustering`, `filtering`) produced a specific message.

For details, see [Logging](#9.2).

### System Utility Architecture

The following diagram illustrates how these utilities bridge the gap between high-level pipeline operations and the underlying execution environment.

**Utility Integration Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Pipeline Tasks)"
        A["Trajectory Processing"]
        B["Skill Filtering"]
        C["Cluster Merging"]
    end

    subgraph "Code Entity Space (Utilities)"
        D["AsyncBatchProcessor"]
        E["asyncio.Semaphore"]
        F["setup_logging()"]
        G["get_logger()"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    
    A -.-> G
    B -.-> G
    C -.-> G
    G --> F
```
Sources: [utils/async_utils.py:13-116](), [utils/logging.py:8-47]()

### Implementation Overview

The utilities are designed to be generic and reusable across different benchmark implementations.

| Component | Code Entity | Primary Responsibility |
| :--- | :--- | :--- |
| **Concurrency** | `AsyncBatchProcessor` | Manages `batch_size` and `max_concurrent` tasks [utils/async_utils.py:20-39](). |
| **Progress** | `tqdm` | Provides visual feedback during long-running batch jobs [utils/async_utils.py:70-76](). |
| **Initialization** | `setup_logging` | Configures global `format_str` and `handlers` [utils/logging.py:8-34](). |
| **Isolation** | `asyncio.gather` | Handles exceptions per-item to prevent pipeline crashes [utils/async_utils.py:85-90](). |

**Data Flow: Async Item Processing**
```mermaid
sequenceDiagram
    participant P as Pipeline Module
    participant ABP as AsyncBatchProcessor
    participant S as asyncio.Semaphore
    participant L as Logger

    P->>ABP: process(items, process_func)
    ABP->>L: info("Processing X items in Y batches")
    loop For each Batch
        ABP->>S: acquire()
        Note over ABP: execute process_func() concurrently
        ABP->>S: release()
        alt Error Occurred
            ABP->>L: error("Error processing item")
        end
    end
    ABP->>P: return List[Results]
```
Sources: [utils/async_utils.py:41-116](), [utils/logging.py:36-47]()

---

**Child Pages:**
- [Async Batch Processor](#9.1)
- [Logging](#9.2)

---

# Page: Async Batch Processor

# Async Batch Processor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utils/async_utils.py](utils/async_utils.py)

</details>



The `AsyncBatchProcessor` is a core utility designed to handle large-scale concurrent operations across the SkillX pipeline. It provides a standardized mechanism for processing lists of items—such as trajectories for extraction or skills for filtering—while managing system resources through concurrency limits and providing real-time feedback via progress bars.

By encapsulating `asyncio` complexity, it ensures that high-volume LLM calls or embedding generations do not overwhelm API rate limits or local memory.

## Overview and Implementation

The `AsyncBatchProcessor` class in `utils/async_utils.py` implements a two-tier concurrency model:
1.  **Batching**: Items are divided into chunks of size `batch_size` [utils/async_utils.py:59-61]().
2.  **Semaphore Control**: An `asyncio.Semaphore` limits the number of batches processed simultaneously to `max_concurrent` [utils/async_utils.py:79-82]().

### Data Flow and Execution
When `process()` is called, the processor initializes a `tqdm` progress bar and prepares a list of batch tasks [utils/async_utils.py:69-76](). Each batch task waits for the semaphore before executing its internal items using `asyncio.gather` [utils/async_utils.py:84-85]().

### Logic Flow: Item to Result
The following diagram illustrates how raw items are transformed into results through the batching and semaphore logic.

**Async Processing Lifecycle**
```mermaid
graph TD
    subgraph "Input Space"
        ITEMS["List[T] (Items)"]
    end

    subgraph "AsyncBatchProcessor::process()"
        SPLIT["Chunk items into batches"]
        SEM["asyncio.Semaphore(max_concurrent)"]
        
        subgraph "process_batch(batch)"
            ACQ["Acquire Semaphore"]
            GATHER["asyncio.gather(*tasks)"]
            ERR["Error Isolation (try/except)"]
            REL["Release Semaphore"]
        end
    end

    subgraph "Output Space"
        RES["List[Any] (Results)"]
        LOG["Logging & tqdm Progress"]
    end

    ITEMS --> SPLIT
    SPLIT --> SEM
    SEM --> ACQ
    ACQ --> GATHER
    GATHER --> ERR
    ERR --> REL
    REL --> RES
    RES --> LOG
```
Sources: [utils/async_utils.py:13-117]()

---

## Key Features

### Concurrency and Resource Management
The processor uses a combination of `batch_size` and `max_concurrent` to tune performance. 
*   **`batch_size`**: Determines how many items are grouped into a single `asyncio.gather` call [utils/async_utils.py:31]().
*   **`max_concurrent`**: Limits the number of active `process_batch` coroutines, preventing excessive resource consumption [utils/async_utils.py:32]().

### Error Isolation
A critical feature of the `AsyncBatchProcessor` is its per-item error isolation. It uses `return_exceptions=True` in `asyncio.gather` [utils/async_utils.py:85](). If a specific item fails (e.g., an LLM timeout or parsing error), the processor:
1.  Logs the specific error [utils/async_utils.py:89]().
2.  Appends `None` to the results list for that item [utils/async_utils.py:90]().
3.  Continues processing the remaining items in the batch and subsequent batches.

### Progress Tracking
Integrated `tqdm` support provides a visual progress bar in the console, showing the description (`desc`), total items, and items processed per second [utils/async_utils.py:71-76](). The progress bar is updated incrementally as each item in a batch completes [utils/async_utils.py:94-95]().

Sources: [utils/async_utils.py:13-117]()

---

## Integration in SkillX Pipeline

The `AsyncBatchProcessor` bridges the gap between high-level pipeline logic and low-level asynchronous execution. It is extensively used in stages requiring bulk LLM interactions or data transformations.

**Code Entity Association Map**
```mermaid
graph LR
    subgraph "Pipeline Stages (Natural Language Space)"
        EXT["Extraction Stage"]
        FIL["Filtering Stage"]
        SUM["Summarization Stage"]
    end

    subgraph "Code Entities (Code Space)"
        ABP["AsyncBatchProcessor (utils/async_utils.py)"]
        FE["FunctionalSkillExtractor (extraction/skill_extractor.py)"]
        TSF["TwoStageFilterPipeline (filtering/pipeline.py)"]
        TSM["ToolSummary (extraction/tool_summary.py)"]
    end

    EXT -.-> FE
    FIL -.-> TSF
    SUM -.-> TSM

    FE --> ABP
    TSF --> ABP
    TSM --> ABP
```

### Usage Pattern
Typically, a pipeline component instantiates the processor with specific settings and passes an async processing function (the "worker") to the `process` method.

| Component | Purpose | Item Type (`T`) | Result Type |
| :--- | :--- | :--- | :--- |
| `PlanExtractor` | Extract plans from trajectories | `Trajectory` | `Plan` |
| `TwoStageFilterPipeline` | Validate skills against criteria | `Skill` | `bool` (Pass/Fail) |
| `ToolSummary` | Summarize API responses | `TrajectoryStep` | `str` (Summary) |

Sources: [utils/async_utils.py:41-46](), [utils/async_utils.py:110-116]()

---

# Page: Logging

# Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/settings.py](config/settings.py)
- [utils/logging.py](utils/logging.py)

</details>



The SkillX framework utilizes a structured logging system to provide visibility into the multi-stage pipeline of skill extraction, refinement, and expansion. Logging is centralized via the `utils/logging.py` module and is controlled by global configuration settings. This ensures consistent log formats across different modules, from LLM client interactions to complex clustering operations.

### Logging Architecture

SkillX uses the standard Python `logging` library but wraps it to ensure that all modules follow a unified configuration. The system is designed to support both console output and optional file-based persistence.

#### Data Flow: Configuration to Logger
The following diagram illustrates how configuration settings from the environment or code flow into the logging setup and are subsequently consumed by individual modules.

**Logging Configuration Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        ENV["Environment Variables (SKILLX_LOG_LEVEL)"] --> Settings_from_env["Settings.from_env()"]
        Settings_from_env --> Settings_Class["Settings (dataclass)"]
        Settings_Class --> get_settings["get_settings()"]
    end

    subgraph "Code Entity Space"
        get_settings -- "log_level" --> setup_logging["setup_logging(level, log_file)"]
        setup_logging --> logging_basicConfig["logging.basicConfig()"]
        
        Module_A["extraction/skill_extractor.py"] -- "get_logger(__name__)" --> Logger_Instance["logging.Logger"]
        Module_B["clustering/merger.py"] -- "get_logger(__name__)" --> Logger_Instance
    end

    Logger_Instance -.->|Writes to| StreamHandler["sys.stdout"]
    Logger_Instance -.->|Writes to| FileHandler["Optional log_file"]
```
**Sources:** [config/settings.py:58-60](), [config/settings.py:71-80](), [utils/logging.py:8-33](), [utils/logging.py:36-46]()

---

### Core Logging Functions

The `utils/logging.py` file provides two primary functions to manage logging across the repository.

#### 1. `setup_logging`
This function initializes the global logging configuration. It is typically called at the application entry point (e.g., in a main script or test runner) before any other modules are invoked.

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `level` | `str` | `"INFO"` | The logging threshold (DEBUG, INFO, WARNING, ERROR). |
| `format_str` | `Optional[str]` | `%(asctime)s - %(name)s...` | The structure of the log message. |
| `log_file` | `Optional[str]` | `None` | If provided, logs will be appended to this file. |

The function configures `logging.basicConfig` with a `StreamHandler` targeting `sys.stdout` [utils/logging.py:24-33]().

#### 2. `get_logger`
This is a convenience wrapper around `logging.getLogger(name)`. By convention, developers should pass `__name__` as the argument to ensure that the log output identifies the specific module generating the message [utils/logging.py:36-46]().

**Sources:** [utils/logging.py:8-47]()

---

### Configuration and Settings

Logging behavior is governed by the `Settings` singleton defined in `config/settings.py`.

*   **`log_level`**: A string representing the minimum level of logs to capture (defaulting to `"INFO"`) [config/settings.py:59]().
*   **`verbose`**: A boolean flag that can be used by modules to toggle more detailed output beyond standard logging levels [config/settings.py:60]().

These settings can be populated from environment variables:
*   `SKILLX_LOG_LEVEL`: Maps to `log_level` [config/settings.py:78]().
*   `SKILLX_VERBOSE`: Maps to `verbose` [config/settings.py:79]().

**Sources:** [config/settings.py:35-80]()

---

### Per-Module Logging Convention

The standard pattern for implementing logging in a new SkillX module is as follows:

1.  Import `get_logger` from `utils.logging`.
2.  Initialize a module-level logger using `__name__`.
3.  Use the logger to track execution flow, especially during long-running async operations or LLM calls.

**Module Logger Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        A["Skill Extraction Module"]
        B["Clustering Module"]
        C["LLM Interaction"]
    end

    subgraph "Code Entity Space"
        A --- Logger_Ext["extraction.skill_extractor"]
        B --- Logger_Clust["clustering.merger"]
        C --- Logger_LLM["llm.client"]
    end

    Logger_Ext --> GL["get_logger(__name__)"]
    Logger_Clust --> GL
    Logger_LLM --> GL
```

**Example Implementation Pattern:**
```python
# extraction/skill_extractor.py
from utils.logging import get_logger

logger = get_logger(__name__)

async def extract_skills(...):
    logger.info("Starting skill extraction for batch...")
    # ... logic ...
    logger.debug(f"Extracted {len(skills)} skills from trajectory.")
```

**Sources:** [utils/logging.py:36-47](), [config/settings.py:87-92]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__init__.py](__init__.py)
- [clustering/merger.py](clustering/merger.py)
- [core/skill.py](core/skill.py)
- [core/trajectory.py](core/trajectory.py)
- [expansion/explorer.py](expansion/explorer.py)
- [extraction/skill_extractor.py](extraction/skill_extractor.py)
- [filtering/pipeline.py](filtering/pipeline.py)
- [prompts/registry.py](prompts/registry.py)
- [skillx_db/appworld/vanilla-iter1/func_atomic_skills.json](skillx_db/appworld/vanilla-iter1/func_atomic_skills.json)

</details>



This glossary defines the technical terms, architectural components, and domain-specific concepts used throughout the SkillX codebase. It serves as a reference for understanding the "Three-Pillar" architecture (Extraction, Refinement, Expansion) and the underlying data models.

## Core Data Concepts

### Skill
The fundamental unit of knowledge in SkillX. All skills, regardless of subtype, follow a **Unified 5-key Schema**: `name`, `document`, `content`, `tools`, and `metadata` [core/skill.py:3-9]().
*   **Implementation**: Defined in the `Skill` base class [core/skill.py:57-74]().
*   **Subtypes**:
    *   `FunctionalSkill`: Contains Python-like implementation code for multi-step subroutines [core/skill.py:119-135]().
    *   `AtomicSkill`: Encodes practical tool usage constraints and patterns, typically used in $\tau^2$-Bench [core/skill.py:136-156]().
    *   `PlanSkill`: Represents high-level task decomposition [core/skill.py:158-190]().

### Trajectory
A record of an agent's interaction with an environment to solve a specific task.
*   **Implementation**: `Trajectory` [core/trajectory.py:77-90]().
*   **Components**: Composed of `TrajectoryStep` objects, which pair an assistant action with environment feedback [core/trajectory.py:35-45]().
*   **Reward**: A numerical score (typically 0.0 to 1.0) indicating task success. A trajectory is considered "successful" if the reward exceeds a threshold (default 0.999) [core/trajectory.py:126-128]().

### Skill Library
A persistent container that organizes skills into planning, functional, and atomic categories. It supports versioning and benchmark-specific metadata [core/skill.py:194-207]().

---

## System Architecture: Natural Language to Code Entity Space

The following diagrams map the conceptual framework of SkillX to the specific classes and files responsible for execution.

### Extraction & Refinement Pipeline
This diagram shows how raw Natural Language trajectories are processed into structured code entities.

**Trajectory to Skill Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space (Trajectories)"
        A["User Task String"] --> B["Trajectory (Interaction History)"]
        B --> C["Environment Feedback"]
    end

    subgraph "Code Entity Space (SkillX Core)"
        B -- "PlanExtractor" --> D["PlanSkill (core/skill.py)"]
        D -- "FunctionalSkillExtractor" --> E["FunctionalSkill (core/skill.py)"]
        B -- "AtomicSkillExtractor" --> F["AtomicSkill (core/skill.py)"]
        
        E & F -- "DBSCANClustering" --> G["Skill Clusters"]
        G -- "SkillMerger (clustering/merger.py)" --> H["Merged Skill Objects"]
        H -- "TwoStageFilterPipeline" --> I["SkillLibrary (core/skill.py)"]
    end

    style D stroke-dasharray: 5 5
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [core/skill.py:1-207](), [extraction/skill_extractor.py:21-140](), [clustering/merger.py:13-18](), [filtering/pipeline.py:12-27]()

### Exploratory Expansion
This diagram maps the conceptual "Exploration" phase to the code entities that generate new training data.

**Exploration to Task Synthesis**
```mermaid
graph LR
    subgraph "Discovery Logic"
        EX["ExperienceGuidedExplorer (expansion/explorer.py)"]
        AN["analyze_experience()"]
    end

    subgraph "Code Entity Space"
        EX -- "extracts" --> UT["unexplored_apis (Set[str])"]
        EX -- "extracts" --> FA["failed_apis (Set[str])"]
        
        UT & FA -- "PromptRegistry.get('expansion')" --> LLM["LLM (llm/client.py)"]
        LLM -- "generates" --> TS["TaskSynthesizer (expansion/task_generator.py)"]
        TS -- "outputs" --> NT["New TrajectoryBatch (core/trajectory.py)"]
    end
```
**Sources:** [expansion/explorer.py:16-169](), [core/trajectory.py:181-208](), [prompts/registry.py:10-44]()

---

## Technical Terms & Components

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Omission Detection** | A mechanism in `AtomicSkillExtractor` that identifies tools used in a trajectory that are missing from the current Skill KB. | [extraction/skill_extractor.py:184-191]() |
| **Two-Stage Filtering** | A quality control pipeline. Stage 1 (`GeneralFilter`) checks domain specificity; Stage 2 (`ToolSchemaFilter`) validates tool parameters against JSON schemas. | [filtering/pipeline.py:12-27]() |
| **DBSCAN Clustering** | Density-based clustering used to group similar skills by their embedding distance before merging. | [clustering/dbscan.py]() |
| **Skill Merging** | The process of using an LLM to consolidate a cluster of redundant skills into a single, more comprehensive skill. | [clustering/merger.py:13-18]() |
| **Plan Rewriting** | Adapting a retrieved high-level plan to the specific constraints and entities of a new task at inference time. | [inference/plan_rewriter.py]() |
| **Tool Summarization** | Compressing verbose API responses (e.g., long JSON lists) into concise summaries to fit within LLM context windows during extraction. | [extraction/tool_summary.py]() |
| **Async Batch Processor** | A utility for concurrent execution of LLM calls with semaphore-based rate limiting. | [utils/async_utils.py]() |

---

## Domain Concepts

### Benchmark Support
SkillX is designed to be benchmark-agnostic but provides specialized logic for:
*   **AppWorld**: Focused on complex, multi-step functional skills involving cross-app data flow (e.g., Spotify to FileSystem) [README.md:144]().
*   **BFCL (Berkeley Function Calling Leaderboard)**: Focused on precise tool parameter usage [README.md:145]().
*   **$\tau^2$-Bench**: Focused on tool-centric atomic skills and long-horizon consistency [README.md:146]().

### Iterative Refinement (Epochs)
The Skill KB is built over multiple iterations (epochs). In each epoch, the system:
1.  **Extracts** skills from new or exploratory trajectories.
2.  **Updates** the library using `option: "add"`, `"modify"`, or `"keep"` based on whether a similar skill already exists [extraction/skill_extractor.py:117-121]().
3.  **Refines** the library via clustering, merging, and filtering.

**Sources:** [README.md:45-79](), [core/skill.py:18-27](), [extraction/skill_extractor.py:1-6](), [filtering/pipeline.py:1-27](), [prompts/registry.py:1-44]()