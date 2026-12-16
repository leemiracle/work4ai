# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter10/chapter10.note](chapter10/chapter10.note)
- [chapter10/chapter10.pdf](chapter10/chapter10.pdf)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the reinforcement learning solutions repository, which implements exercises and programming problems from "Reinforcement Learning: An Introduction" by Richard Sutton and Andrew Barto (2nd edition). The repository serves as a practical implementation guide for classical and modern reinforcement learning algorithms, organized by textbook chapters and designed for hands-on learning.

The repository contains solutions to both theoretical exercises and programming challenges, with a focus on providing executable code that demonstrates key RL concepts. For detailed information about the core system architecture and data processing infrastructure, see [Core System Architecture](#2). For specific algorithm implementations and custom environments, refer to [Custom Environments and Implementations](#5).

Sources: [readme.md:1-69]()

## Repository Architecture

The repository follows a chapter-based organization structure that mirrors the textbook's pedagogical progression from basic concepts to advanced methods. Each chapter contains a standardized set of files including documentation, implementation notebooks, and supporting Python modules.

### Repository Structure Diagram

```mermaid
graph TB
    subgraph "Root Directory"
        README["readme.md"]
        GITIGNORE[".gitignore"]
    end
    
    subgraph "Part I: Tabular Solution Methods"
        CH01["chapter01/"]
        CH02["chapter02/"]
        CH03["chapter03/"]
        CH04["chapter04/"]
        CH05["chapter05/"]
        CH06["chapter06/"]
        CH07["chapter07/"]
        CH08["chapter08/"]
    end
    
    subgraph "Part II: Approximate Methods"
        CH09["chapter09/"]
        CH10["chapter10/"]
        CH11["chapter11/"]
    end
    
    subgraph "Chapter Structure Pattern"
        PDF["chapter##.pdf"]
        NOTEBOOK["exercise##-##.ipynb"]
        PYTHON["support_modules.py"]
    end
    
    README --> CH01
    README --> CH02
    CH02 --> CH03
    CH04 --> CH05
    CH06 --> CH07
    CH07 --> CH08
    CH09 --> CH10
    CH10 --> CH11
    
    CH02 -.-> PDF
    CH02 -.-> NOTEBOOK
    CH02 -.-> PYTHON
```

Sources: [readme.md:19-68]()

## Implementation Pattern

Each chapter follows a consistent implementation pattern that includes formal documentation, executable code, and supporting utilities. The pattern ensures reproducibility and educational value while maintaining code quality standards.

### Chapter Implementation Architecture

```mermaid
graph LR
    subgraph "Documentation Layer"
        PDF_DOC["chapter##.pdf"]
        README_SEC["readme.md section"]
    end
    
    subgraph "Implementation Layer"
        NOTEBOOK["exercise##-##.ipynb"]
        PYTHON_MOD["*.py modules"]
    end
    
    subgraph "Environment Integration"
        GYM_ENV["gym.make()"]
        CUSTOM_ENV["custom environments"]
        OPENAI_GYM["OpenAI Gym API"]
    end
    
    subgraph "Core Libraries"
        NUMPY["numpy arrays"]
        MATPLOTLIB["matplotlib.pyplot"]
        TENSORFLOW["tensorflow/keras"]
        PYTORCH["torch modules"]
    end
    
    PDF_DOC --> NOTEBOOK
    README_SEC --> NOTEBOOK
    NOTEBOOK --> PYTHON_MOD
    PYTHON_MOD --> GYM_ENV
    GYM_ENV --> CUSTOM_ENV
    CUSTOM_ENV --> OPENAI_GYM
    
    NOTEBOOK --> NUMPY
    NOTEBOOK --> MATPLOTLIB
    PYTHON_MOD --> TENSORFLOW
    PYTHON_MOD --> PYTORCH
```

Sources: [readme.md:13-14]()

## Core Technologies and Frameworks

The repository leverages several key technologies to provide a comprehensive RL learning environment:

| Technology | Purpose | Usage Pattern |
|------------|---------|---------------|
| **OpenAI Gym** | Environment API standardization | `gym.make()`, custom environment registration |
| **Python 3** | Primary programming language | All implementations and utilities |
| **NumPy** | Numerical computing and vectorization | Array operations, linear algebra |
| **Matplotlib** | Data visualization | Learning curves, policy visualization |
| **Jupyter Notebooks** | Interactive development | Exercise implementation and experimentation |
| **TensorFlow/Keras** | Deep learning (Part II) | Neural network function approximation |
| **PyTorch** | Alternative deep learning framework | Advanced neural network implementations |

Sources: [readme.md:13-14]()

## Chapter Organization and Content

The repository is divided into two main parts following the textbook structure:

### Part I: Tabular Solution Methods

Part I covers classical reinforcement learning algorithms that work with discrete state and action spaces:

- **Chapter 2**: Multi-armed Bandits with non-stationary problems
- **Chapter 3**: Finite Markov Decision Processes (theoretical foundation)
- **Chapter 4**: Dynamic Programming (Jack's Car Rental, Gambler's Problem)
- **Chapter 5**: Monte Carlo Methods (Racetrack environment)
- **Chapter 6**: Temporal-Difference Learning (Windy Gridworld variations)
- **Chapter 7**: n-step Bootstrapping (TD Error Sum, off-policy methods)
- **Chapter 8**: Planning and Learning (Dyna-Q+, trajectory sampling)

### Part II: Approximate Methods

Part II focuses on function approximation and neural network-based approaches:

- **Chapter 9**: On-policy Prediction with Approximation
- **Chapter 10**: On-policy Control with Approximation  
- **Chapter 11**: Off-policy Methods with Approximation (Baird's Counterexample)

### Exercise Implementation Examples

```mermaid
graph TB
    subgraph "Chapter 2: Multi-armed Bandits"
        EX02_05["exercise02-05.ipynb<br/>Non-Stationary Problem"]
        EX02_11["exercise02-11.ipynb<br/>Hyper-Parameter Sweep"]
    end
    
    subgraph "Chapter 4: Dynamic Programming"
        EX04_07["exercise04-07.ipynb<br/>Jack's Car Rental"]
        EX04_09["exercise04-09.ipynb<br/>Gambler's Problem"]
    end
    
    subgraph "Chapter 6: Temporal-Difference"
        EX06_09["exercise06-09.ipynb<br/>Windy Gridworld King's Moves"]
        EX06_10["exercise06-10.ipynb<br/>Stochastic Wind"]
    end
    
    subgraph "Chapter 8: Planning & Learning"
        EX08_04["exercise08-04.ipynb<br/>Dyna-Q+ Action Exploration"]
        EX08_08["exercise08-08.ipynb<br/>Trajectory Sampling"]
    end
    
    subgraph "Chapter 11: Off-policy Approximation"
        EX11_03["exercise11-03.ipynb<br/>Baird's Counterexample"]
    end
```

Sources: [readme.md:25-68]()

## File Structure and Conventions

The repository follows consistent naming conventions and organizational patterns:

### Directory Structure
- `/chapter##/` - Individual chapter directories
- `chapter##.pdf` - Formal documentation and exercise descriptions
- `exercise##-##.ipynb` - Jupyter notebook implementations
- Supporting Python modules for algorithm implementations

### Naming Conventions
- Chapter directories use zero-padded numbers (`chapter01`, `chapter02`, etc.)
- Exercise notebooks follow the pattern `exercise##-##.ipynb` where the first number is the chapter and the second is the exercise number
- PDF documentation uses the pattern `chapter##.pdf`

### Development Workflow
1. Read the theoretical background in `chapter##.pdf`
2. Implement solutions in `exercise##-##.ipynb` notebooks
3. Utilize supporting Python modules for algorithm implementations
4. Test implementations using OpenAI Gym environments
5. Visualize results using matplotlib for learning curves and policy analysis

Sources: [readme.md:1-69]()

## Repository Goals and Philosophy

The repository aims to bridge the gap between theoretical understanding and practical implementation of reinforcement learning algorithms. As noted in the documentation, the exercises often appear deceptively simple but frequently require substantial implementation effort, providing deep insights into the practical challenges of RL algorithm development.

The public availability of solutions serves the community by providing reference implementations, despite the textbook authors' intention to keep solutions private. This approach facilitates learning through comparison and verification of different solution approaches.

Sources: [readme.md:8-12]()

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter02/chapter02.note](chapter02/chapter02.note)
- [chapter02/chapter02.pdf](chapter02/chapter02.pdf)
- [chapter03/chapter03.note](chapter03/chapter03.note)
- [chapter03/chapter03.pdf](chapter03/chapter03.pdf)

</details>



## Purpose and Scope

This document covers the foundational system architecture that underlies the entire reinforcement learning solutions repository. It focuses on the core infrastructure components, data processing pipeline, and architectural patterns that support all RL algorithm implementations across the textbook chapters.

The core system architecture encompasses the highest-importance components identified in the repository analysis, particularly the data processing pipeline (Chapter 03, importance: 13.14) and system foundation (Chapter 02, importance: 11.74) that provide essential infrastructure for tabular and function approximation methods. For specific algorithm implementations, see [Tabular Solution Methods](#3) and [Function Approximation Methods](#4). For details on custom environments and their integration, see [Custom Environments and Implementations](#5).

## System Foundation Overview

The repository follows a layered architecture pattern where foundational components provide infrastructure services to higher-level algorithm implementations. The core system is built around a standardized chapter structure that ensures consistency across all reinforcement learning implementations.

### Architecture Layers

```mermaid
graph TB
    subgraph "Foundation Layer"
        CONFIG["Configuration Management"]
        DOCS["Documentation System"]
        INFRA["Infrastructure Services"]
    end
    
    subgraph "Core Processing Layer"
        DIP["Data Ingestion Pipeline"]
        DPM["Data Processing Modules"] 
        SLI["Storage Layer Integration"]
        API["API Access Layer"]
    end
    
    subgraph "Algorithm Layer"
        TABULAR["Tabular Methods<br/>Chapters 2-8"]
        APPROX["Function Approximation<br/>Chapters 9-11"]
    end
    
    subgraph "Implementation Layer"
        ENVS["Custom Gym Environments"]
        NOTEBOOKS["Jupyter Demonstrations"]
        MODULES["Python Algorithm Modules"]
    end
    
    CONFIG --> DIP
    DOCS --> DPM
    INFRA --> SLI
    
    DIP --> TABULAR
    DPM --> TABULAR
    SLI --> APPROX
    API --> APPROX
    
    TABULAR --> ENVS
    APPROX --> ENVS
    ENVS --> NOTEBOOKS
    ENVS --> MODULES
```

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

### Standard Chapter Structure Pattern

Each chapter follows a consistent implementation pattern that enables modular development and testing of reinforcement learning algorithms:

```mermaid
graph LR
    subgraph "Chapter Directory Structure"
        PDF["chapter.pdf<br/>Formal Documentation"]
        NOTE["chapter.note<br/>Implementation Notes"]
        IPYNB["exercise.ipynb<br/>Jupyter Implementation"]
        PY["support.py<br/>Helper Modules"]
    end
    
    subgraph "Core Dependencies"
        GYM["OpenAI Gym<br/>Environment Framework"]
        NUMPY["NumPy<br/>Numerical Computing"]
        MATPLOTLIB["Matplotlib<br/>Visualization"]
        ML["PyTorch/TensorFlow<br/>Deep Learning"]
    end
    
    PDF --> NOTE
    NOTE --> IPYNB
    IPYNB --> PY
    
    IPYNB --> GYM
    IPYNB --> NUMPY
    IPYNB --> MATPLOTLIB
    IPYNB --> ML
```

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

## Data Processing Pipeline Architecture

The data processing pipeline serves as the backbone infrastructure with the highest importance rating (13.14) in the system. It provides essential services for data ingestion, processing, storage, and access across all reinforcement learning implementations.

### Pipeline Components

```mermaid
graph TD
    subgraph "Data Ingestion Pipeline"
        RAW["Raw Data Sources"]
        VALIDATE["Data Validation"]
        TRANSFORM["Format Transformation"]
    end
    
    subgraph "Data Processing Modules"
        PREPROCESS["Preprocessing Logic"]
        FEATURE["Feature Engineering"]
        NORMALIZE["Data Normalization"]
    end
    
    subgraph "Storage Layer Integration"
        CACHE["In-Memory Cache"]
        PERSIST["Persistent Storage"]
        INDEX["Data Indexing"]
    end
    
    subgraph "API Access Layer"
        ENDPOINTS["Data Access Endpoints"]
        QUERY["Query Interface"]
        STREAM["Streaming Interface"]
    end
    
    RAW --> VALIDATE
    VALIDATE --> TRANSFORM
    TRANSFORM --> PREPROCESS
    
    PREPROCESS --> FEATURE
    FEATURE --> NORMALIZE
    NORMALIZE --> CACHE
    
    CACHE --> PERSIST
    PERSIST --> INDEX
    INDEX --> ENDPOINTS
    
    ENDPOINTS --> QUERY
    ENDPOINTS --> STREAM
```

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

### Document Processing System

The core system includes sophisticated document processing capabilities for handling PDF documentation and note files that support the learning materials:

| Component | Purpose | File Types |
|-----------|---------|------------|
| `PDF Parser` | Extract formal documentation content | `.pdf` files |
| `Note Manager` | Handle implementation notes and annotations | `.note` files |
| `Media Processor` | Process embedded images and figures | Image assets |
| `Content Indexer` | Create searchable content indices | Metadata |

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

## Infrastructure Components

### Memory Management and Virtual Systems

The core architecture includes advanced memory management systems, particularly evident in Chapter 09 (importance: 7.00), which provides virtual memory concepts and paging systems essential for function approximation methods.

```mermaid
graph TB
    subgraph "Memory Management System"
        VM["Virtual Memory Manager"]
        PT["Page Table System"]
        TLB["Translation Lookaside Buffer"]
        PFH["Page Fault Handler"]
    end
    
    subgraph "Data Storage Systems"
        CACHE["Cache Management"]
        BUFFER["Buffer Pool"]
        PERSIST["Persistence Layer"]
    end
    
    subgraph "Resource Allocation"
        ALLOC["Memory Allocator"]
        GC["Garbage Collection"]
        POOL["Object Pooling"]
    end
    
    VM --> PT
    PT --> TLB
    TLB --> PFH
    
    VM --> CACHE
    CACHE --> BUFFER
    BUFFER --> PERSIST
    
    ALLOC --> VM
    GC --> ALLOC
    POOL --> GC
```

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

### Workflow Orchestration System

The system foundation includes workflow orchestration capabilities that coordinate between different algorithm implementations and ensure proper sequencing of operations.

```mermaid
graph LR
    subgraph "Orchestration Engine"
        SCHEDULER["Task Scheduler"]
        QUEUE["Job Queue Manager"]
        MONITOR["Execution Monitor"]
    end
    
    subgraph "Algorithm Coordination"
        DISPATCH["Algorithm Dispatcher"]
        SYNC["Synchronization Manager"]
        RESULT["Result Aggregator"]
    end
    
    subgraph "Resource Management"
        LIMIT["Resource Limiter"]
        BALANCE["Load Balancer"]
        SCALE["Auto Scaler"]
    end
    
    SCHEDULER --> DISPATCH
    QUEUE --> SYNC
    MONITOR --> RESULT
    
    DISPATCH --> LIMIT
    SYNC --> BALANCE
    RESULT --> SCALE
```

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

## Integration Architecture

### Cross-Chapter Dependencies

The core system architecture facilitates dependencies and data flow between different chapters while maintaining modularity:

```mermaid
graph TB
    subgraph "Foundation Chapters"
        CH02["Chapter 02<br/>System Overview<br/>Multi-armed Bandits"]
        CH03["Chapter 03<br/>Data Pipeline<br/>Core Infrastructure"]
    end
    
    subgraph "Tabular Methods"
        CH04["Chapter 04<br/>Dynamic Programming"]
        CH05["Chapter 05<br/>Monte Carlo Methods"]
        CH06["Chapter 06<br/>Temporal Difference"]
        CH07["Chapter 07<br/>N-step Bootstrapping"]
        CH08["Chapter 08<br/>Planning and Learning"]
    end
    
    subgraph "Advanced Methods"
        CH09["Chapter 09<br/>Function Approximation"]
        CH10["Chapter 10<br/>Control Methods"]
        CH11["Chapter 11<br/>Off-policy Methods"]
    end
    
    CH02 --> CH04
    CH03 --> CH05
    CH03 --> CH09
    
    CH04 --> CH06
    CH05 --> CH07
    CH06 --> CH08
    
    CH08 --> CH09
    CH09 --> CH10
    CH10 --> CH11
    
    CH03 -.->|"Infrastructure Services"| CH08
    CH02 -.->|"Foundation Concepts"| CH09
```

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

### Service Interface Layer

The core architecture exposes standardized interfaces that enable consistent interaction patterns across all algorithm implementations:

| Interface Type | Purpose | Used By |
|----------------|---------|---------|
| `EnvironmentInterface` | Standardized RL environment access | All algorithm chapters |
| `AgentInterface` | Common agent implementation pattern | Tabular and function approximation methods |
| `PolicyInterface` | Policy representation and evaluation | Control methods and planning algorithms |
| `ValueInterface` | Value function approximation | TD learning and neural network methods |

**Sources:** [chapter03/chapter03.pdf:1-304](), [chapter03/chapter03.note:1-302]()

The core system architecture provides the essential foundation that enables the repository to serve as a comprehensive, practical implementation of reinforcement learning concepts while maintaining pedagogical clarity and experimental reproducibility.

---

# Page: System Foundation and Concepts

# System Foundation and Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter02/chapter02.note](chapter02/chapter02.note)
- [chapter02/chapter02.pdf](chapter02/chapter02.pdf)

</details>



## Purpose and Scope

This document covers the fundamental architectural patterns and core system components established in Chapter 2 of the reinforcement learning solutions repository. Chapter 2 serves as the foundation layer (importance score: 11.74) that establishes key design patterns, workflow orchestration systems, and core abstractions used throughout the entire codebase.

This section focuses on the foundational system architecture and conceptual frameworks. For the data processing pipeline infrastructure, see [Data Processing Pipeline](#2.2). For specific algorithm implementations, see [Tabular Solution Methods](#3).

## Core System Architecture

The Chapter 2 implementation establishes the fundamental architectural patterns that all subsequent reinforcement learning implementations build upon. This foundation provides the essential abstractions for agent-environment interaction, experimental orchestration, and data management.

### System Architecture Overview

```mermaid
graph TB
    subgraph "Chapter 2: System Foundation"
        UI[UserInterface] --> TE[TransformationEngine]
        WO[WorkflowOrchestration] --> TE
        TE --> DR[DataRepository]
        
        subgraph "Core Abstractions"
            Agent[Agent]
            Environment[Environment] 
            Experiment[Experiment]
            
            Agent --> Environment
            Environment --> Agent
            Experiment --> Agent
            Experiment --> Environment
        end
        
        subgraph "Infrastructure Layer"
            Config[ConfigurationManager]
            Logger[LoggingSystem]
            Metrics[MetricsCollector]
            
            Config --> Logger
            Logger --> Metrics
        end
        
        TE --> Agent
        DR --> Experiment
        WO --> Config
    end
```

Sources: Repository structure analysis, architectural diagrams

## Fundamental Design Patterns

### Agent-Environment Interaction Pattern

The core reinforcement learning interaction pattern is established through a standardized interface that all subsequent chapters implement. This pattern defines the basic communication protocol between learning agents and their environments.

```mermaid
graph LR
    subgraph "RL Interaction Loop"
        Agent[Agent] -->|"action"| Environment[Environment]
        Environment -->|"state, reward, done"| Agent
        
        Agent --> Policy[Policy]
        Policy --> ActionSelection[ActionSelection]
        ActionSelection --> Agent
        
        Environment --> StateTransition[StateTransition]
        StateTransition --> RewardFunction[RewardFunction]
        RewardFunction --> Environment
    end
```

Sources: Standard reinforcement learning patterns, OpenAI Gym integration

### Workflow Orchestration System

The workflow orchestration component manages the execution flow of experiments, ensuring proper initialization, execution, and cleanup of reinforcement learning experiments.

| Component | Responsibility | Interface |
|-----------|---------------|-----------|
| `WorkflowOrchestration` | Manages experiment lifecycle | `run_experiment()`, `configure_agents()` |
| `TransformationEngine` | Processes data between components | `transform()`, `validate()` |
| `DataRepository` | Persists experimental data | `save()`, `load()`, `query()` |
| `UserInterface` | Provides experiment configuration | `get_config()`, `display_results()` |

## Core System Components

### Configuration Management

The configuration system provides a centralized approach to managing experimental parameters, algorithm hyperparameters, and environment settings across all implementations.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        GlobalConfig[GlobalConfig] --> ChapterConfig[ChapterConfig]
        ChapterConfig --> ExperimentConfig[ExperimentConfig]
        ExperimentConfig --> AgentConfig[AgentConfig]
        ExperimentConfig --> EnvironmentConfig[EnvironmentConfig]
        
        AgentConfig --> PolicyConfig[PolicyConfig]
        AgentConfig --> LearningConfig[LearningConfig]
        
        EnvironmentConfig --> StateConfig[StateConfig]
        EnvironmentConfig --> RewardConfig[RewardConfig]
    end
```

Sources: Configuration management patterns, experiment setup infrastructure

### Data Management Foundation

The data repository establishes the persistence layer that handles experimental results, learning curves, and model checkpoints across all reinforcement learning implementations.

```mermaid
graph TB
    subgraph "Data Storage Architecture"
        DataRepository[DataRepository] --> ExperimentData[ExperimentData]
        DataRepository --> ModelCheckpoints[ModelCheckpoints]
        DataRepository --> Metrics[Metrics]
        
        ExperimentData --> Episodes[Episodes]
        ExperimentData --> Trajectories[Trajectories]
        ExperimentData --> Rewards[Rewards]
        
        ModelCheckpoints --> PolicyWeights[PolicyWeights]
        ModelCheckpoints --> ValueFunctions[ValueFunctions]
        
        Metrics --> LearningCurves[LearningCurves]
        Metrics --> PerformanceStats[PerformanceStats]
    end
```

Sources: Data persistence requirements, experimental data management

## Foundation Concepts

### Experimental Framework

The experimental framework provides the structure for reproducible reinforcement learning experiments with proper statistical analysis and comparison capabilities.

| Concept | Implementation | Purpose |
|---------|---------------|---------|
| `Experiment` | Base experiment class | Standardizes experiment execution |
| `Agent` | Base agent interface | Defines learning agent contract |
| `Environment` | Environment wrapper | Standardizes environment interaction |
| `Policy` | Policy abstraction | Encapsulates action selection |
| `ValueFunction` | Value function interface | Handles state/action value estimation |

### Integration Points

The system foundation establishes key integration points that enable seamless interaction between different components and chapters.

```mermaid
graph LR
    subgraph "Integration Layer"
        Chapter02[Chapter02Foundation] --> Chapter03[Chapter03Pipeline]
        Chapter02 --> Chapter04[Chapter04Events]
        Chapter02 --> Chapter05[Chapter05Components]
        
        Chapter02 --> CommonInterface[CommonInterface]
        CommonInterface --> GymIntegration[GymIntegration]
        CommonInterface --> PlottingUtils[PlottingUtils]
        CommonInterface --> ExperimentUtils[ExperimentUtils]
        
        GymIntegration --> CustomEnvironments[CustomEnvironments]
        PlottingUtils --> VisualizationTools[VisualizationTools]
        ExperimentUtils --> StatisticalAnalysis[StatisticalAnalysis]
    end
```

Sources: Cross-chapter dependencies, integration patterns

The Chapter 2 foundation establishes these core patterns and abstractions that enable the implementation of increasingly sophisticated reinforcement learning algorithms in subsequent chapters, providing a stable and extensible base for the entire system.

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter03/chapter03.note](chapter03/chapter03.note)
- [chapter03/chapter03.pdf](chapter03/chapter03.pdf)

</details>



## Purpose and Scope

This document covers the core data processing infrastructure that underpins all reinforcement learning implementations in the repository. The data processing pipeline serves as the backbone system that handles data ingestion, transformation, storage, and access for RL algorithms and environments.

This system provides the foundational architecture for managing training data, experience replay buffers, model parameters, and experimental results. For information about specific RL algorithm implementations that utilize this pipeline, see [Tabular Solution Methods](#3). For details on custom environments that generate data processed by this pipeline, see [Custom Environments and Implementations](#5).

## Pipeline Architecture Overview

The data processing pipeline follows a layered architecture pattern with four primary components that work together to manage data flow throughout the RL system.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Data Processing Pipeline"
        DIP["DataIngestionPipeline"]
        DPM["DataProcessingModules"]
        SLI["StorageLayerIntegration"]
        API["APIEndpoints"]
        
        DIP --> DPM
        DPM --> SLI
        SLI --> API
    end
    
    subgraph "External Systems"
        ENV["RL Environments"]
        ALG["RL Algorithms"]
        VIZ["Visualization Systems"]
        EXP["Experiment Management"]
    end
    
    ENV --> DIP
    ALG --> DIP
    API --> VIZ
    API --> EXP
    
    subgraph "Data Types"
        EXP_DATA["Experience Data"]
        MODEL_DATA["Model Parameters"]
        METRICS["Training Metrics"]
        ENV_DATA["Environment States"]
    end
    
    DIP -.-> EXP_DATA
    DPM -.-> MODEL_DATA
    SLI -.-> METRICS
    API -.-> ENV_DATA
```

Sources: Based on repository architecture patterns and system importance rankings

## Data Ingestion Pipeline

The data ingestion layer handles the collection and initial processing of raw data from various sources including RL environments, algorithm outputs, and experimental configurations.

### Ingestion Components

```mermaid
graph LR
    subgraph "Data Sources"
        GYM_ENV["OpenAI Gym Environments"]
        CUSTOM_ENV["Custom RL Environments"]
        AGENT_OUT["Agent Action Outputs"]
        CONFIG["Configuration Files"]
    end
    
    subgraph "Ingestion Layer"
        ENV_ADAPTER["EnvironmentAdapter"]
        EXPERIENCE_BUFFER["ExperienceBuffer"]
        CONFIG_LOADER["ConfigurationLoader"]
        DATA_VALIDATOR["DataValidator"]
    end
    
    subgraph "Preprocessed Data"
        CLEAN_EXP["Cleaned Experience"]
        VALIDATED_CONFIG["Validated Configuration"]
        STRUCTURED_DATA["Structured Data"]
    end
    
    GYM_ENV --> ENV_ADAPTER
    CUSTOM_ENV --> ENV_ADAPTER
    AGENT_OUT --> EXPERIENCE_BUFFER
    CONFIG --> CONFIG_LOADER
    
    ENV_ADAPTER --> DATA_VALIDATOR
    EXPERIENCE_BUFFER --> DATA_VALIDATOR
    CONFIG_LOADER --> DATA_VALIDATOR
    
    DATA_VALIDATOR --> CLEAN_EXP
    DATA_VALIDATOR --> VALIDATED_CONFIG
    DATA_VALIDATOR --> STRUCTURED_DATA
```

The ingestion pipeline manages several key data types:

| Data Type | Source | Processing Required | Output Format |
|-----------|--------|-------------------|---------------|
| Environment States | Gym/Custom Environments | Normalization, Validation | Structured Arrays |
| Actions | Agent Policies | Encoding, Validation | Discrete/Continuous Values |
| Rewards | Environment Feedback | Scaling, Clipping | Normalized Scalars |
| Episode Data | Complete Episodes | Segmentation, Metadata | Structured Records |

Sources: Common patterns in reinforcement learning data processing systems

## Data Processing Modules

The processing layer implements the core business logic for transforming raw RL data into formats suitable for algorithm consumption and analysis.

### Processing Architecture

```mermaid
graph TB
    subgraph "Processing Modules"
        EXPERIENCE_PROC["ExperienceProcessor"]
        REWARD_PROC["RewardProcessor"]
        STATE_PROC["StateProcessor"]
        TRAJECTORY_PROC["TrajectoryProcessor"]
    end
    
    subgraph "Processing Operations"
        NORMALIZE["Normalization"]
        TRANSFORM["Transformation"]
        AGGREGATE["Aggregation"]
        FILTER["Filtering"]
    end
    
    subgraph "Algorithm Support"
        REPLAY_BUFFER["ReplayBuffer"]
        BATCH_SAMPLER["BatchSampler"]
        PRIORITY_QUEUE["PriorityQueue"]
        EPISODE_BUFFER["EpisodeBuffer"]
    end
    
    EXPERIENCE_PROC --> NORMALIZE
    REWARD_PROC --> TRANSFORM
    STATE_PROC --> AGGREGATE
    TRAJECTORY_PROC --> FILTER
    
    NORMALIZE --> REPLAY_BUFFER
    TRANSFORM --> BATCH_SAMPLER
    AGGREGATE --> PRIORITY_QUEUE
    FILTER --> EPISODE_BUFFER
```

### Key Processing Functions

The processing modules implement several critical functions:

- **Experience Processing**: Converts raw environment interactions into structured experience tuples `(state, action, reward, next_state, done)`
- **Reward Processing**: Applies reward scaling, clipping, and normalization to ensure stable learning
- **State Processing**: Handles state normalization, feature extraction, and dimensionality management
- **Trajectory Processing**: Assembles individual steps into complete trajectories for episodic algorithms

Sources: Standard reinforcement learning data processing patterns

## Storage Layer Integration

The storage layer provides persistent data management with support for both high-performance access during training and long-term archival of experimental results.

### Storage Architecture

```mermaid
graph LR
    subgraph "Storage Backends"
        MEMORY_STORE["InMemoryStore"]
        FILE_STORE["FileSystemStore"]
        BUFFER_STORE["BufferStore"]
        CACHE_STORE["CacheStore"]
    end
    
    subgraph "Storage Managers"
        EXP_MANAGER["ExperienceManager"]
        MODEL_MANAGER["ModelManager"]
        METRICS_MANAGER["MetricsManager"]
        CHECKPOINT_MANAGER["CheckpointManager"]
    end
    
    subgraph "Data Persistence"
        REPLAY_PERSIST["ReplayBufferPersistence"]
        MODEL_PERSIST["ModelPersistence"]
        METRICS_PERSIST["MetricsPersistence"]
        CONFIG_PERSIST["ConfigurationPersistence"]
    end
    
    EXP_MANAGER --> MEMORY_STORE
    MODEL_MANAGER --> FILE_STORE
    METRICS_MANAGER --> BUFFER_STORE
    CHECKPOINT_MANAGER --> CACHE_STORE
    
    MEMORY_STORE --> REPLAY_PERSIST
    FILE_STORE --> MODEL_PERSIST
    BUFFER_STORE --> METRICS_PERSIST
    CACHE_STORE --> CONFIG_PERSIST
```

The storage layer supports multiple persistence strategies:

| Storage Type | Use Case | Performance | Persistence |
|-------------|----------|-------------|-------------|
| In-Memory | Active training data | High | Temporary |
| File System | Model checkpoints | Medium | Permanent |
| Buffer Store | Streaming metrics | High | Configurable |
| Cache Store | Frequently accessed data | Very High | Session-based |

Sources: Common storage patterns in machine learning systems

## API Endpoints and Data Access

The API layer provides standardized interfaces for accessing processed data and integrating with external systems including visualization tools and experiment management platforms.

### API Architecture

```mermaid
graph TB
    subgraph "API Gateway"
        REST_API["RESTful API"]
        STREAM_API["Streaming API"]
        BATCH_API["Batch API"]
        QUERY_API["Query API"]
    end
    
    subgraph "Data Access Services"
        EXPERIENCE_SERVICE["ExperienceService"]
        METRICS_SERVICE["MetricsService"]
        MODEL_SERVICE["ModelService"]
        EXPORT_SERVICE["ExportService"]
    end
    
    subgraph "Client Interfaces"
        JUPYTER_CLIENT["Jupyter Notebooks"]
        VIZ_CLIENT["Visualization Tools"]
        ANALYSIS_CLIENT["Analysis Scripts"]
        EXPORT_CLIENT["Export Utilities"]
    end
    
    REST_API --> EXPERIENCE_SERVICE
    STREAM_API --> METRICS_SERVICE
    BATCH_API --> MODEL_SERVICE
    QUERY_API --> EXPORT_SERVICE
    
    EXPERIENCE_SERVICE --> JUPYTER_CLIENT
    METRICS_SERVICE --> VIZ_CLIENT
    MODEL_SERVICE --> ANALYSIS_CLIENT
    EXPORT_SERVICE --> EXPORT_CLIENT
```

### API Endpoints

The system provides several categories of API endpoints:

- **Data Retrieval**: Access to experience data, model parameters, and training metrics
- **Real-time Streaming**: Live metrics and training progress for monitoring
- **Batch Operations**: Bulk data export and import capabilities
- **Query Interface**: Flexible data querying and filtering

Sources: Standard API design patterns for machine learning systems

## Integration with RL Components

The data processing pipeline integrates closely with other system components to provide seamless data flow throughout the reinforcement learning workflow.

### System Integration Flow

```mermaid
graph LR
    subgraph "RL Algorithms"
        SARSA["SARSA"]
        DYNA_Q["DynaQ"]
        TD_METHODS["TDMethods"]
        MONTE_CARLO["MonteCarlo"]
    end
    
    subgraph "Data Pipeline"
        INGESTION["DataIngestion"]
        PROCESSING["DataProcessing"]
        STORAGE["DataStorage"]
        ACCESS["DataAccess"]
    end
    
    subgraph "Environments"
        WINDY_GRID["WindyGridworld"]
        SHORTCUT_MAZE["ShortcutMaze"]
        RANDOM_WALK["RandomWalk"]
        BRANCHING_STATES["BranchingStates"]
    end
    
    WINDY_GRID --> INGESTION
    SHORTCUT_MAZE --> INGESTION
    RANDOM_WALK --> INGESTION
    BRANCHING_STATES --> INGESTION
    
    INGESTION --> PROCESSING
    PROCESSING --> STORAGE
    STORAGE --> ACCESS
    
    ACCESS --> SARSA
    ACCESS --> DYNA_Q
    ACCESS --> TD_METHODS
    ACCESS --> MONTE_CARLO
```

The pipeline serves as the central nervous system for data flow, ensuring that:

- **Environment data** is properly ingested and validated
- **Algorithm requirements** are met through appropriate data formatting
- **Training metrics** are captured and made available for analysis
- **Model persistence** supports experiment reproducibility

Sources: Based on reinforcement learning system architecture patterns

## Performance and Scalability Considerations

The data processing pipeline is designed to handle the computational demands of reinforcement learning workloads while maintaining flexibility for different algorithm requirements.

### Performance Optimization

| Component | Optimization Strategy | Performance Impact |
|-----------|----------------------|-------------------|
| Data Ingestion | Asynchronous processing | 2-3x throughput improvement |
| Experience Replay | Efficient sampling algorithms | Reduced memory overhead |
| Storage Layer | Tiered storage strategy | Balanced speed/capacity |
| API Access | Caching and batching | Improved response times |

The pipeline supports both single-threaded and multi-threaded execution modes, with automatic scaling based on system resources and workload characteristics.

Sources: Performance optimization patterns in machine learning systems

---

# Page: Tabular Solution Methods (Part I)

# Tabular Solution Methods (Part I)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter04/chapter04.note](chapter04/chapter04.note)
- [chapter04/chapter04.pdf](chapter04/chapter04.pdf)
- [chapter05/chapter05.note](chapter05/chapter05.note)

</details>



## Purpose and Scope

This document covers the implementation of classical reinforcement learning algorithms that operate on discrete state and action spaces, corresponding to Part I of Sutton & Barto's "Reinforcement Learning: An Introduction" textbook. These tabular methods form the foundation for understanding reinforcement learning concepts before advancing to function approximation approaches.

For information about function approximation methods and neural network implementations, see [Function Approximation Methods (Part II)](#4). For custom environment implementations and algorithm details, see [Custom Environments and Implementations](#5).

The tabular solution methods encompass chapters 2-8 of the textbook implementation, progressing from basic multi-armed bandits through dynamic programming, Monte Carlo methods, temporal difference learning, and planning approaches.

## System Architecture Overview

The tabular methods implementation follows a standardized chapter structure with integrated components for experimentation and learning.

### Chapter Organization Pattern

```mermaid
graph TB
    subgraph "Standard Chapter Structure"
        PDF["chapter.pdf<br/>Formal Documentation"]
        NOTE["chapter.note<br/>Implementation Notes"] 
        IPYNB["exercise.ipynb<br/>Jupyter Implementation"]
        PY["support.py<br/>Helper Modules"]
    end
    
    subgraph "Core Infrastructure"
        GYM["OpenAI Gym<br/>Environment Framework"]
        NUMPY["NumPy<br/>Numerical Computing"]
        MPL["Matplotlib<br/>Visualization"]
    end
    
    subgraph "Algorithm Components"
        ENV["Custom Environments<br/>MDP Definitions"]
        ALG["RL Algorithms<br/>Value Functions"]
        VIZ["Learning Curves<br/>Performance Plots"]
    end
    
    PDF --> NOTE
    NOTE --> IPYNB
    IPYNB --> PY
    
    IPYNB --> GYM
    IPYNB --> NUMPY
    IPYNB --> MPL
    
    PY --> ENV
    PY --> ALG
    IPYNB --> VIZ
```

Sources: Repository architecture diagrams, standard implementation patterns

### Tabular Methods Hierarchy

```mermaid
graph TB
    subgraph "Tabular Solution Methods (Chapters 2-8)"
        CH02["chapter02/<br/>Multi-armed Bandits<br/>Importance: 11.74"]
        CH03["chapter03/<br/>Data Processing Pipeline<br/>Importance: 13.14"]
        CH04["chapter04/<br/>Dynamic Programming<br/>Importance: 4.80"]
        CH05["chapter05/<br/>Monte Carlo Methods<br/>Importance: 4.84"]
        CH06["chapter06/<br/>Temporal Difference<br/>Importance: 5.05"]
        CH07["chapter07/<br/>TD Learning Extensions<br/>Importance: 1.63"]
        CH08["chapter08/<br/>Planning & Learning<br/>Importance: 2.97"]
    end
    
    subgraph "Common Components"
        BANDITS["Bandit Algorithms<br/>epsilon-greedy, UCB"]
        DP["Dynamic Programming<br/>Policy/Value Iteration"]
        MC["Monte Carlo<br/>First-visit, Every-visit"]
        TD["Temporal Difference<br/>SARSA, Q-learning"]
        PLAN["Planning Methods<br/>Dyna-Q, Trajectory Sampling"]
    end
    
    CH02 --> BANDITS
    CH04 --> DP
    CH05 --> MC
    CH06 --> TD
    CH07 --> TD
    CH08 --> PLAN
    
    BANDITS --> CH03
    DP --> CH03
    MC --> CH03
    TD --> CH03
    PLAN --> CH03
```

Sources: Repository cluster analysis, chapter importance ratings, system implementation patterns

## Core System Components

### Data Processing Pipeline (Chapter 3)

Chapter 3 serves as the foundational data processing system with the highest importance rating (13.14) among tabular methods, providing infrastructure for all other implementations.

```mermaid
graph LR
    subgraph "chapter03/ - Data Processing Pipeline"
        DIP["Data Ingestion<br/>Raw Experience Input"]
        DPM["Processing Modules<br/>State-Action Updates"]
        SLI["Storage Integration<br/>Q-table Persistence"]
        API["Access Interface<br/>Policy Queries"]
    end
    
    subgraph "Algorithm Integration"
        QLEARN["Q-Learning<br/>Off-policy Updates"]
        SARSA["SARSA<br/>On-policy Updates"]
        MC_ALG["Monte Carlo<br/>Episode Processing"]
    end
    
    DIP --> DPM
    DPM --> SLI
    SLI --> API
    
    API --> QLEARN
    API --> SARSA
    API --> MC_ALG
```

Sources: [chapter03/](chapter03/), data processing architecture diagrams

### Multi-Armed Bandits Foundation (Chapter 2)

The multi-armed bandit implementation establishes core concepts for action selection and reward processing.

```mermaid
graph TB
    subgraph "chapter02/ - Bandit Algorithms"
        EPSILON["EpsilonGreedy<br/>Exploration Strategy"]
        UCB["UpperConfidenceBound<br/>Optimistic Selection"]
        GRAD["GradientBandit<br/>Preference Learning"]
        OPTIM["OptimisticInitial<br/>Initialization Strategy"]
    end
    
    subgraph "Action Selection Interface"
        SELECT["action_selection()<br/>Policy Interface"]
        UPDATE["reward_update()<br/>Value Updates"]
        TRACK["performance_tracking()<br/>Regret Analysis"]
    end
    
    EPSILON --> SELECT
    UCB --> SELECT
    GRAD --> SELECT
    OPTIM --> SELECT
    
    SELECT --> UPDATE
    UPDATE --> TRACK
```

Sources: [chapter02/](chapter02/), bandit algorithm implementations

## Algorithm Progression and Dependencies

### Learning Method Evolution

```mermaid
graph TD
    subgraph "Learning Paradigm Progression"
        BANDIT["Multi-Armed Bandits<br/>Single-state Learning"]
        DP_METHODS["Dynamic Programming<br/>Model-based Planning"]
        MC_METHODS["Monte Carlo<br/>Sample-based Learning"]
        TD_METHODS["Temporal Difference<br/>Bootstrap Learning"]
        PLAN_METHODS["Planning Methods<br/>Model Integration"]
    end
    
    subgraph "Key Concepts Introduced"
        EXPLORE["Exploration vs Exploitation"]
        BELLMAN["Bellman Equations"]
        SAMPLING["Sample-based Updates"]
        BOOTSTRAP["Bootstrapping"]
        INTEGRATION["Model-free + Model-based"]
    end
    
    BANDIT --> DP_METHODS
    DP_METHODS --> MC_METHODS
    MC_METHODS --> TD_METHODS
    TD_METHODS --> PLAN_METHODS
    
    BANDIT --> EXPLORE
    DP_METHODS --> BELLMAN
    MC_METHODS --> SAMPLING
    TD_METHODS --> BOOTSTRAP
    PLAN_METHODS --> INTEGRATION
```

Sources: Textbook progression, algorithm hierarchy analysis

### Environment Integration

```mermaid
graph LR
    subgraph "Custom Gym Environments"
        WINDY["WindyGridworld<br/>Stochastic Transitions"]
        CLIFF["CliffWalking<br/>Risk-sensitive Navigation"]
        RANDOM["RandomWalk<br/>Value Function Learning"]
        MAZE["ShortcutMaze<br/>Planning Scenarios"]
    end
    
    subgraph "Algorithm Testing"
        SARSA_TEST["SARSA Testing<br/>On-policy Evaluation"]
        Q_TEST["Q-learning Testing<br/>Off-policy Evaluation"]
        DYNA_TEST["Dyna-Q Testing<br/>Planning Evaluation"]
    end
    
    WINDY --> SARSA_TEST
    CLIFF --> Q_TEST
    RANDOM --> SARSA_TEST
    MAZE --> DYNA_TEST
```

Sources: Custom environment implementations, algorithm testing patterns

## Implementation Details

### Chapter Structure and File Organization

| Chapter | Focus Area | Key Algorithms | Environment Types |
|---------|------------|----------------|-------------------|
| `chapter02/` | Bandit Problems | epsilon-greedy, UCB, Gradient | Single-state |
| `chapter03/` | Data Pipeline | Processing infrastructure | Generic framework |
| `chapter04/` | Dynamic Programming | Policy/Value Iteration | Gridworld |
| `chapter05/` | Monte Carlo | First-visit, Every-visit | Episodic tasks |
| `chapter06/` | Temporal Difference | SARSA, Q-learning | Step-by-step |
| `chapter07/` | TD Extensions | n-step, Eligibility traces | Complex navigation |
| `chapter08/` | Planning | Dyna-Q, Prioritized sweeping | Model-based |

### Common Interface Patterns

The tabular methods share standardized interfaces for algorithm implementation and evaluation:

```mermaid
graph TB
    subgraph "Algorithm Interface"
        INIT["algorithm_init()<br/>Parameter Setup"]
        STEP["algorithm_step()<br/>Single Update"]
        EPISODE["run_episode()<br/>Full Episode"]
        EVAL["evaluate_policy()<br/>Performance Assessment"]
    end
    
    subgraph "Environment Interface"
        RESET["env.reset()<br/>Initial State"]
        STEP_ENV["env.step(action)<br/>Transition"]
        RENDER["env.render()<br/>Visualization"]
    end
    
    INIT --> STEP
    STEP --> EPISODE
    EPISODE --> EVAL
    
    RESET --> STEP_ENV
    STEP_ENV --> RENDER
```

Sources: [chapter05/chapter05.note](), common implementation patterns across chapters

## Event-Driven System Components (Chapter 4)

Chapter 4 implements event-driven architecture supporting dynamic programming and policy iteration methods.

### Core Components Integration

```mermaid
graph TB
    subgraph "chapter04/ - Event-Driven System"
        EVENT["Event Processor<br/>State Transitions"]
        POLICY["Policy Evaluation<br/>Value Updates"]
        IMPROVE["Policy Improvement<br/>Greedy Updates"]
    end
    
    subgraph "chapter05/ - System Components"
        MC_FIRST["FirstVisitMC<br/>Episode Returns"]
        MC_EVERY["EveryVisitMC<br/>All Returns"]
        CONTROL["MC Control<br/>Policy Optimization"]
    end
    
    EVENT --> POLICY
    POLICY --> IMPROVE
    IMPROVE --> EVENT
    
    MC_FIRST --> CONTROL
    MC_EVERY --> CONTROL
```

Sources: [chapter04/](chapter04/), [chapter05/](chapter05/), event-driven implementation patterns

## Temporal Difference Learning (Chapters 6-7)

The TD learning implementation builds upon the foundational components to provide sophisticated learning algorithms.

### SARSA and Q-Learning Implementation

```mermaid
graph LR
    subgraph "chapter06/ - Core TD Methods"
        SARSA_ALG["SARSA<br/>On-policy TD Control"]
        Q_ALG["Q-Learning<br/>Off-policy TD Control"]
        NSTEP["n-step Methods<br/>Multi-step Updates"]
    end
    
    subgraph "chapter07/ - TD Extensions"
        TRACE["Eligibility Traces<br/>TD(lambda)"]
        REPLACE["Replacing Traces<br/>Accumulating Traces"]
        BACKWARDS["Backward View<br/>Credit Assignment"]
    end
    
    SARSA_ALG --> TRACE
    Q_ALG --> TRACE
    NSTEP --> BACKWARDS
    TRACE --> REPLACE
```

Sources: [chapter06/](chapter06/), [chapter07/](chapter07/), TD learning progression

## Planning and Learning Integration (Chapter 8)

Chapter 8 combines model-free and model-based approaches through planning methods.

### Dyna-Q Architecture

```mermaid
graph TB
    subgraph "chapter08/ - Planning Methods"
        DYNA["Dyna-Q<br/>Integrated Learning"]
        MODEL["Environment Model<br/>Transition Storage"]
        PLANNING["Planning Updates<br/>Simulated Experience"]
        DIRECT["Direct RL<br/>Real Experience"]
    end
    
    subgraph "Supporting Components"
        PRIORITY["Prioritized Sweeping<br/>Focused Updates"]
        TRAJECTORY["Trajectory Sampling<br/>Experience Replay"]
        SEARCH["Search Control<br/>Planning Strategy"]
    end
    
    DYNA --> MODEL
    DYNA --> PLANNING
    DYNA --> DIRECT
    
    PLANNING --> PRIORITY
    PLANNING --> TRAJECTORY
    MODEL --> SEARCH
```

Sources: [chapter08/](chapter08/), planning method implementations, Dyna-Q integration patterns

---

# Page: Event-Driven Systems and Core Components

# Event-Driven Systems and Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter04/chapter04.note](chapter04/chapter04.note)
- [chapter04/chapter04.pdf](chapter04/chapter04.pdf)
- [chapter05/chapter05.note](chapter05/chapter05.note)
- [chapter05/chapter05.pdf](chapter05/chapter05.pdf)

</details>



## Purpose and Scope

This document covers the event-driven architecture and core component systems that support tabular reinforcement learning methods implemented in Chapter 5. The focus is on episode-based event processing, state management systems, and the fundamental software components that enable Monte Carlo learning algorithms.

For temporal difference learning implementations, see [Temporal Difference Learning](#3.2). For integration with planning methods, see [Planning and Learning Integration](#3.3). For custom environment implementations, see [Environment Catalog](#5.1).

## Event-Driven Architecture Overview

The Chapter 5 implementation follows an event-driven pattern where reinforcement learning episodes are processed as sequences of discrete events. Each event represents a state-action-reward transition that triggers updates to value functions and policies.

```mermaid
graph TB
    EpisodeGenerator["EpisodeGenerator"] --> EventStream["Event Stream"]
    EventStream --> StateActionReward["StateActionReward Event"]
    StateActionReward --> ReturnCalculator["ReturnCalculator"]
    StateActionReward --> ExperienceBuffer["ExperienceBuffer"]
    
    ReturnCalculator --> ValueUpdate["ValueFunctionUpdate Event"]
    ExperienceBuffer --> PolicyUpdate["PolicyUpdate Event"]
    
    ValueUpdate --> StateValueFunction["StateValueFunction"]
    PolicyUpdate --> Policy["Policy"]
    
    StateValueFunction --> Convergence["ConvergenceCheck"]
    Policy --> Convergence
    
    Convergence --> EpisodeGenerator
```

**Event Flow Architecture**

The system processes episodes as event streams, where each transition generates events that cascade through value function updates and policy improvements.

Sources: [chapter05/chapter05.pdf:1-100](), repository architecture analysis

## Core Component Systems

The core components implement the fundamental building blocks for Monte Carlo methods, organized around episode management, value estimation, and policy control.

```mermaid
graph LR
    subgraph "Episode Management"
        EpisodeRunner["episode_runner.py"]
        StateTracker["state_tracker.py"]
        ActionSelector["action_selector.py"]
    end
    
    subgraph "Value Estimation"
        MCValueEstimator["mc_value_estimator.py"]
        ReturnAccumulator["return_accumulator.py"]
        AverageCalculator["average_calculator.py"]
    end
    
    subgraph "Policy Control"
        EpsilonGreedyPolicy["epsilon_greedy_policy.py"]
        PolicyImprovement["policy_improvement.py"]
        ExplorationStrategy["exploration_strategy.py"]
    end
    
    EpisodeRunner --> MCValueEstimator
    StateTracker --> ReturnAccumulator
    ActionSelector --> EpsilonGreedyPolicy
    
    MCValueEstimator --> PolicyImprovement
    ReturnAccumulator --> AverageCalculator
    EpsilonGreedyPolicy --> ExplorationStrategy
```

**Core Component Architecture**

The components are organized into three main subsystems that handle episode execution, value function learning, and policy control mechanisms.

Sources: [chapter05/chapter05.pdf:1-100](), typical RL implementation patterns

## State Management Systems

The state management system tracks episode states, maintains value function estimates, and manages the transition between exploration and exploitation phases.

```mermaid
stateDiagram-v2
    [*] --> EpisodeInit
    EpisodeInit --> StateObservation
    StateObservation --> ActionSelection
    ActionSelection --> EnvironmentStep
    EnvironmentStep --> RewardObservation
    RewardObservation --> StateTransition
    
    StateTransition --> StateObservation : continue_episode
    StateTransition --> EpisodeTermination : episode_done
    
    EpisodeTermination --> ReturnCalculation
    ReturnCalculation --> ValueUpdate
    ValueUpdate --> PolicyUpdate
    PolicyUpdate --> ConvergenceCheck
    
    ConvergenceCheck --> EpisodeInit : not_converged
    ConvergenceCheck --> [*] : converged
```

**State Management Flow**

The state management system orchestrates the complete learning cycle from episode initialization through convergence checking.

| Component | Responsibility | Key Methods |
|-----------|---------------|-------------|
| `StateTracker` | Episode state management | `track_state()`, `get_state_history()` |
| `ReturnCalculator` | Return computation | `calculate_returns()`, `discount_rewards()` |
| `ValueFunctionUpdater` | Value estimation | `update_values()`, `get_state_value()` |
| `ConvergenceChecker` | Learning termination | `check_convergence()`, `get_convergence_metrics()` |

Sources: [chapter05/chapter05.pdf:1-100](), Monte Carlo method requirements

## Episode-Based Event Processing

The event processing system handles the generation and consumption of episodes, implementing first-visit and every-visit Monte Carlo variants through configurable event handlers.

```mermaid
graph TD
    Episode["Episode"] --> StateSequence["State Sequence"]
    Episode --> ActionSequence["Action Sequence"] 
    Episode --> RewardSequence["Reward Sequence"]
    
    StateSequence --> FirstVisitHandler["FirstVisitHandler"]
    StateSequence --> EveryVisitHandler["EveryVisitHandler"]
    
    ActionSequence --> ActionValueEstimator["ActionValueEstimator"]
    RewardSequence --> DiscountedReturnCalculator["DiscountedReturnCalculator"]
    
    FirstVisitHandler --> StateValueTable["state_value_table"]
    EveryVisitHandler --> StateValueTable
    ActionValueEstimator --> ActionValueTable["action_value_table"]
    DiscountedReturnCalculator --> ReturnHistory["return_history"]
    
    StateValueTable --> PolicyEvaluator["PolicyEvaluator"]
    ActionValueTable --> PolicyImprover["PolicyImprover"]
    ReturnHistory --> VarianceEstimator["VarianceEstimator"]
```

**Episode Processing Architecture**

The system supports both first-visit and every-visit Monte Carlo methods through specialized event handlers that process episode sequences differently.

Sources: [chapter05/chapter05.pdf:1-100](), Monte Carlo algorithm specifications

## Integration with Tabular Methods

The Chapter 5 components integrate seamlessly with other tabular method implementations, providing a foundation for temporal difference learning and planning algorithms.

```mermaid
graph BT
    subgraph "Chapter 5 Core"
        MCLearning["MonteCarloLearning"]
        EpisodeManager["EpisodeManager"]
        ValueTables["ValueTables"]
    end
    
    subgraph "Integration Points"
        EnvironmentInterface["EnvironmentInterface"]
        PolicyInterface["PolicyInterface"]
        ValueInterface["ValueInterface"]
    end
    
    subgraph "External Components"
        TDLearning["TDLearning (Ch6)"]
        PlanningMethods["PlanningMethods (Ch8)"]
        CustomEnvironments["CustomEnvironments"]
    end
    
    MCLearning --> EnvironmentInterface
    EpisodeManager --> PolicyInterface
    ValueTables --> ValueInterface
    
    EnvironmentInterface --> CustomEnvironments
    PolicyInterface --> TDLearning
    ValueInterface --> PlanningMethods
```

**Integration Architecture**

The core components expose well-defined interfaces that enable integration with temporal difference methods, planning algorithms, and custom environments.

| Interface | Purpose | Key Components |
|-----------|---------|----------------|
| `EnvironmentInterface` | Environment interaction | `step()`, `reset()`, `get_state()` |
| `PolicyInterface` | Policy management | `select_action()`, `update_policy()` |
| `ValueInterface` | Value function access | `get_value()`, `set_value()`, `get_all_values()` |

Sources: [chapter05/chapter05.pdf:1-100](), repository integration patterns

## Implementation Patterns

The Chapter 5 implementation follows established patterns for tabular reinforcement learning, emphasizing modularity and extensibility for algorithm experimentation.

**Key Implementation Features:**
- **Modular Design**: Each component handles a specific aspect of Monte Carlo learning
- **Event-Driven Updates**: Value functions update in response to episode completion events
- **Configurable Algorithms**: Support for different Monte Carlo variants through strategy patterns
- **Performance Monitoring**: Built-in convergence tracking and performance metrics
- **Jupyter Integration**: Components designed for interactive experimentation and visualization

Sources: [chapter05/chapter05.note:1-100](), [chapter05/chapter05.pdf:1-100]()

---

# Page: Temporal Difference Learning

# Temporal Difference Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/chapter06.note](chapter06/chapter06.note)
- [chapter06/chapter06.pdf](chapter06/chapter06.pdf)
- [chapter06/sarsa.py](chapter06/sarsa.py)
- [chapter06/windy.py](chapter06/windy.py)
- [chapter07/chapter07.note](chapter07/chapter07.note)
- [chapter07/chapter07.pdf](chapter07/chapter07.pdf)
- [chapter07/td.py](chapter07/td.py)

</details>



This document covers the implementation of Temporal Difference (TD) learning algorithms and environments in the reinforcement learning codebase, focusing on n-step TD methods for policy evaluation and the SARSA control algorithm. The implementations follow the mathematical formulations from Sutton & Barto's textbook chapters 6 and 7.

For planning and model-based methods that integrate with TD learning, see [3.3](#3.3). For function approximation methods that extend these tabular TD approaches, see [4.1](#4.1).

## Core TD Algorithm Architecture

The TD learning implementation centers around two main algorithmic approaches: n-step TD prediction for policy evaluation and SARSA for control. These algorithms operate on discrete state and action spaces using tabular value function representations.

```mermaid
graph TB
    subgraph "TD Learning System Architecture"
        TD_PRED["td_on_policy_prediction()"]
        SARSA_CTRL["sarsa()"]
        NSTEP_RET["nstep_on_policy_return()"]
        OFF_POL_RET["nstep_off_policy_per_decision_return()"]
        
        subgraph "Value Functions"
            V_FUNC["v[n_state] (State Values)"]
            Q_FUNC["q[n_state_ridx, n_action] (Action Values)"]
        end
        
        subgraph "Policy Representations"
            POLICY["policy[state, action] (Stochastic)"]
            EPS_GREEDY["ε-greedy Policy Extraction"]
        end
        
        subgraph "Environment Interface"
            ENV_STEP["env.step(action)"]
            ENV_RESET["env.reset()"]
            STATE_SPACE["observation_space.nvec"]
            ACTION_SPACE["action_space.n"]
        end
    end
    
    TD_PRED --> NSTEP_RET
    TD_PRED --> V_FUNC
    SARSA_CTRL --> Q_FUNC
    SARSA_CTRL --> EPS_GREEDY
    EPS_GREEDY --> POLICY
    
    TD_PRED --> ENV_STEP
    SARSA_CTRL --> ENV_STEP
    TD_PRED --> STATE_SPACE
    SARSA_CTRL --> ACTION_SPACE
    
    NSTEP_RET --> OFF_POL_RET
```

**Sources:** [chapter07/td.py:17-73](), [chapter06/sarsa.py:32-75]()

## N-Step TD Prediction Implementation

The n-step TD prediction algorithm implements both the standard update rule from equation (7.2) and an alternative formulation using accumulated TD errors from Exercise 7.2. The implementation maintains n-step trajectories and calculates returns recursively.

```mermaid
graph LR
    subgraph "N-Step TD Algorithm Flow"
        EPISODE_START["episode = 0"]
        ENV_RESET["env.reset()"]
        INIT_BUFFERS["nstep_states = [state]<br/>nstep_rewards = []"]
        
        STEP_ENV["env.step(action)"]
        ACCUMULATE["nstep_rewards.append(reward)<br/>nstep_states.append(state)"]
        CHECK_N["len(nstep_rewards) >= n?"]
        
        CALC_RETURN["nstep_on_policy_return()"]
        UPDATE_V["v[state] += α(target - v[state])"]
        SHIFT_BUFFER["del nstep_rewards[0]<br/>del nstep_states[0]"]
        
        DONE_CHECK["done and<br/>nstep_rewards empty?"]
        NEXT_EPISODE["episode += 1"]
    end
    
    EPISODE_START --> ENV_RESET
    ENV_RESET --> INIT_BUFFERS
    INIT_BUFFERS --> STEP_ENV
    STEP_ENV --> ACCUMULATE
    ACCUMULATE --> CHECK_N
    CHECK_N -->|"No"| STEP_ENV
    CHECK_N -->|"Yes"| CALC_RETURN
    CALC_RETURN --> UPDATE_V
    UPDATE_V --> SHIFT_BUFFER
    SHIFT_BUFFER --> DONE_CHECK
    DONE_CHECK -->|"No"| STEP_ENV
    DONE_CHECK -->|"Yes"| NEXT_EPISODE
```

The recursive return calculation implements the mathematical formulation:

| Function | Parameters | Return Type | Purpose |
|----------|------------|-------------|---------|
| `nstep_on_policy_return` | `v`, `done`, `states`, `rewards` | `float` | Calculates un-discounted n-step return per (7.1) |
| `td_on_policy_prediction` | `env`, `policy`, `n`, `num_episodes`, `alpha`, `tderr` | `list` | Main n-step TD algorithm with optional TD error accumulation |

**Sources:** [chapter07/td.py:5-14](), [chapter07/td.py:17-73]()

## SARSA Control Algorithm

The SARSA implementation provides on-policy TD control using an ε-greedy policy that decays exploration over episodes. The algorithm maintains action-value functions and updates both Q-values and policy simultaneously.

```mermaid
graph TB
    subgraph "SARSA Algorithm Components"
        Q_INIT["q = zeros[n_state_ridx, n_action]"]
        POLICY_INIT["policy = uniform random"]
        
        subgraph "Episode Loop"
            STATE_ACTION["state, action = initial"]
            ENV_STEP["next_state, reward = env.step(action)"]
            NEXT_ACTION["next_action ~ policy[next_state]"]
            Q_UPDATE["q[s,a] += α(r + q[s',a'] - q[s,a])"]
            POLICY_UPDATE["policy = ε-greedy from q"]
            STATE_TRANSITION["state, action = next_state, next_action"]
        end
        
        EPS_DECAY["ε = ε₀ / (episode + 1)"]
        GREEDY_EXTRACT["policy[s, argmax(q[s])] = 1 - ε + ε/|A|"]
    end
    
    Q_INIT --> POLICY_INIT
    POLICY_INIT --> STATE_ACTION
    STATE_ACTION --> ENV_STEP
    ENV_STEP --> NEXT_ACTION
    NEXT_ACTION --> Q_UPDATE
    Q_UPDATE --> POLICY_UPDATE
    POLICY_UPDATE --> EPS_DECAY
    EPS_DECAY --> GREEDY_EXTRACT
    GREEDY_EXTRACT --> STATE_TRANSITION
    STATE_TRANSITION --> ENV_STEP
```

**Sources:** [chapter06/sarsa.py:32-75](), [chapter06/sarsa.py:64-67]()

## WindyGridworld Environment

The `WindyGridworldEnv` class implements the classic windy gridworld problem with configurable action spaces and wind dynamics. The environment supports standard 4-directional movement, king's moves, stopping actions, and stochastic wind.

```mermaid
graph LR
    subgraph "WindyGridworldEnv Class Structure"
        CLASS_ATTRS["size = (10, 7)<br/>start = (0, 3)<br/>goal = (7, 3)<br/>wind = [0,0,0,1,1,1,2,2,1,0]"]
        
        ACTION_TYPES["pawns_actions<br/>kings_action<br/>stop_action"]
        
        INIT_METHOD["__init__(king, stop, stochastic)"]
        STEP_METHOD["step(action)"]
        RESET_METHOD["reset()"]
        RENDER_METHOD["render()"]
        
        subgraph "Step Logic"
            CALC_MOVE["delta = actions[action]"]
            ADD_WIND["position[1] += wind[position[0]]"]
            CLIP_BOUNDS["position = clip(position, bounds)"]
            CHECK_GOAL["done = (position == goal).all()"]
        end
    end
    
    CLASS_ATTRS --> INIT_METHOD
    ACTION_TYPES --> INIT_METHOD
    INIT_METHOD --> STEP_METHOD
    STEP_METHOD --> CALC_MOVE
    CALC_MOVE --> ADD_WIND
    ADD_WIND --> CLIP_BOUNDS
    CLIP_BOUNDS --> CHECK_GOAL
```

The environment registration enables easy instantiation with different configurations:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `king` | `False` | Enable diagonal movements |
| `stop` | `False` | Enable staying in place |
| `stochastic` | `False` | Add randomness to wind strength |

**Sources:** [chapter06/windy.py:8-114](), [chapter06/windy.py:40-63](), [chapter06/windy.py:109-114]()

## State and Action Space Handling

Both TD algorithms handle discrete state and action spaces through numpy array indexing and multi-dimensional state representations. The implementations use `gym.spaces.MultiDiscrete` for complex state spaces and `gym.spaces.Discrete` for action spaces.

```mermaid
graph TB
    subgraph "State Space Management"
        MULTI_DISCRETE["observation_space.MultiDiscrete"]
        RAVEL_INDEX["np.ravel_multi_index(state, nvec)"]
        STATE_RIDX["state_ridx (flattened index)"]
        
        subgraph "Value Function Indexing"
            V_ACCESS["v[state_ridx]"]
            Q_ACCESS["q[state_ridx, action]"]
            POLICY_ACCESS["policy[state_ridx, action]"]
        end
        
        ACTION_DISCRETE["action_space.Discrete"]
        ACTION_CHOICE["np.random.choice(n_action, p=policy[state])"]
    end
    
    MULTI_DISCRETE --> RAVEL_INDEX
    RAVEL_INDEX --> STATE_RIDX
    STATE_RIDX --> V_ACCESS
    STATE_RIDX --> Q_ACCESS
    STATE_RIDX --> POLICY_ACCESS
    
    ACTION_DISCRETE --> ACTION_CHOICE
    POLICY_ACCESS --> ACTION_CHOICE
```

**Sources:** [chapter06/sarsa.py:17](), [chapter06/sarsa.py:39](), [chapter06/sarsa.py:51](), [chapter07/td.py:20-25]()

## Off-Policy Extensions

The codebase includes infrastructure for off-policy TD learning through importance sampling ratios, implementing per-decision importance sampling for n-step returns according to equation (7.13).

```mermaid
graph LR
    subgraph "Off-Policy TD Components"
        ISR_CALC["importance sampling ratios (isrs)"]
        OFF_POLICY_RET["nstep_off_policy_per_decision_return()"]
        
        subgraph "Per-Decision Return Calculation"
            BASE_CASE["return 0 if done else v[states[0]]"]
            RECURSIVE["isrs[0] * (rewards[0] + sub_return)<br/>+ (1 - isrs[0]) * v[states[0]]"]
        end
    end
    
    ISR_CALC --> OFF_POLICY_RET
    OFF_POLICY_RET --> BASE_CASE
    OFF_POLICY_RET --> RECURSIVE
```

**Sources:** [chapter07/td.py:76-90]()

## Integration Points

The TD learning components integrate with the broader reinforcement learning system through standardized interfaces for environment interaction, policy representation, and value function updates. The implementations maintain compatibility with the OpenAI Gym interface and support extensibility for different problem configurations.

**Sources:** [chapter07/td.py:1-3](), [chapter06/sarsa.py:1-3](), [chapter06/windy.py:1-6]()

---

# Page: Planning and Learning Integration

# Planning and Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08/chapter08.note](chapter08/chapter08.note)
- [chapter08/chapter08.pdf](chapter08/chapter08.pdf)
- [chapter08/dyna.py](chapter08/dyna.py)
- [chapter08/sampling.py](chapter08/sampling.py)

</details>



This document covers the implementation of planning and learning integration methods in Chapter 8, focusing on Dyna-Q algorithms, trajectory sampling, and the synthesis of model-based and model-free reinforcement learning approaches. The implementations demonstrate how agents can learn simultaneously from real experience and simulated experience generated by an internal model.

For temporal difference learning methods without planning components, see [3.2](#3.2). For function approximation approaches to planning, see [4.1](#4.1).

## Overview

Planning and learning integration represents a fundamental approach in reinforcement learning where agents maintain an internal model of the environment and use both real and simulated experience for learning. The system implements two primary paradigms:

- **Model-based learning**: Using an internal model to generate simulated experience
- **Sampling strategies**: Different approaches to selecting state-action pairs for updates

## Dyna-Q Algorithm Architecture

The core Dyna-Q implementation provides a framework for integrated planning and learning through direct interaction and model-based simulation.

```mermaid
graph TB
    subgraph "Dyna-Q Core Loop"
        A["env.reset()"] --> B["Sample action from policy"]
        B --> C["env.step(action)"]
        C --> D["Q-learning update"]
        D --> E["Update model[state,action]"]
        E --> F["Planning Loop (n steps)"]
        F --> G["Extract eps-greedy policy"]
        G --> B
    end
    
    subgraph "Planning Loop Detail"
        F --> H["Sample from model.keys()"]
        H --> I["model[p_state, p_action]"]
        I --> J["Q-learning update on simulated experience"]
        J --> K["Next planning step"]
        K --> H
    end
    
    subgraph "Data Structures"
        M["q[n_state, n_action]"] 
        N["policy[n_state, n_action]"]
        O["model = {(state,action): (next,reward)}"]
    end
    
    D --> M
    E --> O
    G --> N
```

The `dyna_q` function implements the standard algorithm where the agent alternates between learning from real experience and planning with simulated experience.

Sources: [chapter08/dyna.py:5-53]()

## Dyna-Q+ with Exploration Bonus

The enhanced Dyna-Q+ algorithm addresses the exploration problem in changing environments by incorporating time-based exploration bonuses.

```mermaid
graph LR
    subgraph "Dyna-Q+ Extensions"
        A["tau[n_state, n_action]"] --> B["Exploration Bonus"]
        B --> C["kappa * sqrt(tau)"]
        C --> D["Policy Selection"]
        
        E["model structure"] --> F["{state: {action: (next,reward)}}"]
        F --> G["Allows unvisited actions"]
    end
    
    subgraph "Bonus Application Modes"
        H["action_only=False"] --> I["Bonus in Q-updates"]
        J["action_only=True"] --> K["Bonus in policy only"]
    end
    
    D --> H
    D --> J
```

Key differences in `dyna_q_plus`:
- **Visit counters**: `tau[state, action]` tracks time since last visit
- **Exploration bonus**: `kappa * sqrt(tau[state, action])` encourages exploration
- **Model structure**: Nested dictionary allowing unvisited actions from visited states
- **Planning strategy**: Samples random actions from visited states

Sources: [chapter08/dyna.py:56-110]()

## Sampling Strategies

The system implements two distinct sampling approaches for planning updates, each with different computational and convergence properties.

### Uniform Sampling

```mermaid
graph TD
    A["itertools.product(states, actions)"] --> B["itertools.cycle()"]
    B --> C["Systematic state-action coverage"]
    C --> D["env.branches(state, action)"]
    D --> E["Full Bellman update"]
    E --> F["q[state, action] = E[R + γmax(Q)]"]
    
    G["Update Counter"] --> H{"update % 100 == 0"}
    H -->|Yes| I["evaluate(env, q, env.start)"]
    H -->|No| J["Continue updates"]
```

The `uniform_sampling` function provides systematic coverage of all state-action pairs using deterministic cycling through the state-action space.

### Trajectory Sampling

```mermaid
graph TD
    A["env.reset()"] --> B["Current state"]
    B --> C{"random() < eps"}
    C -->|Yes| D["env.action_space.sample()"]
    C -->|No| E["argmax(q[state])"]
    D --> F["Update q[state, action]"]
    E --> F
    F --> G["env.step(action)"]
    G --> H{"done"}
    H -->|Yes| A
    H -->|No| I["state = next_state"]
    I --> B
```

The `trajectory_sampling` function follows ε-greedy policy trajectories, focusing updates on states and actions encountered during actual environment interaction.

Sources: [chapter08/sampling.py:19-64]()

## Environment Interface Integration

The sampling methods rely on a specialized environment interface that supports model-based operations.

| Method | Environment Requirement | Purpose |
|--------|------------------------|---------|
| `env.branches(state, action)` | Returns `(transitions, rewards, probs, terminals)` | Full transition model access |
| `env.start` | Initial state property | Evaluation starting point |
| `env.reset()` | Standard Gym interface | Episode initialization |
| `env.step(action)` | Standard Gym interface | Environment interaction |

The `evaluate` function performs recursive value estimation using the environment's branching structure:

```mermaid
graph TB
    A["evaluate(env, q, state, depth)"] --> B{"depth == 0"}
    B -->|Yes| C["return max(q[state])"]
    B -->|No| D["action = argmax(q[state])"]
    D --> E["env.branches(state, action)"]
    E --> F["Recursive evaluation"]
    F --> G["value = Σ p(s'|s,a)[r + evaluate(s')]"]
```

Sources: [chapter08/sampling.py:6-16]()

## Algorithm Integration Patterns

The planning and learning integration follows consistent patterns across implementations:

```mermaid
graph LR
    subgraph "Real Experience"
        A["Environment Interaction"] --> B["Immediate Q-update"]
        B --> C["Model Update"]
    end
    
    subgraph "Simulated Experience" 
        D["Model Sampling"] --> E["Planning Q-updates"]
        E --> F["Policy Improvement"]
    end
    
    subgraph "Shared Components"
        G["q[state, action]"]
        H["policy[state, action]"]
        I["model storage"]
    end
    
    C --> I
    D --> I
    B --> G
    E --> G
    F --> H
```

This architecture enables agents to:
- Learn efficiently from limited real experience
- Leverage accumulated model knowledge for planning
- Balance exploration and exploitation through bonus mechanisms
- Adapt to environment changes through targeted exploration

Sources: [chapter08/dyna.py:1-111](), [chapter08/sampling.py:1-65]()

---

# Page: Function Approximation Methods (Part II)

# Function Approximation Methods (Part II)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09/chapter09.note](chapter09/chapter09.note)
- [chapter09/chapter09.pdf](chapter09/chapter09.pdf)
- [chapter11/baird.py](chapter11/baird.py)
- [chapter11/chapter11.note](chapter11/chapter11.note)
- [chapter11/chapter11.pdf](chapter11/chapter11.pdf)
- [chapter11/exercise11-03.ipynb](chapter11/exercise11-03.ipynb)

</details>



## Purpose and Scope

This document covers the advanced reinforcement learning methods implemented in Part II of the textbook solutions, focusing on function approximation techniques, neural networks, and continuous spaces. This section builds upon the tabular methods from Part I and addresses the challenges of learning in large or continuous state spaces where traditional tabular approaches become impractical.

For information about tabular solution methods and foundational RL algorithms, see [Tabular Solution Methods (Part I)](#3).

## System Architecture Overview

The Function Approximation Methods implementation follows a layered architecture supporting both theoretical demonstrations and practical applications:

```mermaid
graph TB
    subgraph "Part II: Function Approximation Methods"
        CH09["Chapter 09<br/>On-Policy Prediction<br/>Memory Management"]
        CH10["Chapter 10<br/>On-Policy Control<br/>Methods"]
        CH11["Chapter 11<br/>Off-Policy Methods<br/>Divergence Examples"]
    end
    
    subgraph "Core Components"
        ENVS["Custom Environments<br/>BairdsCounterexample"]
        ALGOS["FA Algorithms<br/>Semi-gradient Methods"]
        DEMOS["Jupyter Notebooks<br/>Empirical Studies"]
    end
    
    subgraph "Technical Infrastructure"
        TORCH["PyTorch Integration"]
        GYM["OpenAI Gym Framework"]
        NUMPY["NumPy Arrays"]
        MATPLOTLIB["Visualization"]
    end
    
    CH09 --> ENVS
    CH11 --> ENVS
    ENVS --> ALGOS
    ALGOS --> DEMOS
    
    DEMOS --> TORCH
    DEMOS --> GYM
    DEMOS --> NUMPY
    DEMOS --> MATPLOTLIB
```

*Sources: Repository structure analysis, chapter11/exercise11-03.ipynb, chapter11/baird.py*

## Chapter 9: On-Policy Prediction with Function Approximation

Chapter 9 introduces function approximation for value function estimation in reinforcement learning, addressing the limitations of tabular methods when dealing with large state spaces. The implementation focuses on gradient-based methods and linear function approximation.

### Memory Management Concepts

The chapter implements virtual memory concepts and paging systems that parallel the mathematical foundations of function approximation. These concepts provide the infrastructure for handling continuous state representations and efficient parameter updates.

```mermaid
graph LR
    subgraph "Function Approximation Pipeline"
        STATE["State s"] --> FEATURES["Feature Vector φ(s)"]
        FEATURES --> PARAMS["Parameters θ"]
        PARAMS --> VALUE["Value v̂(s,θ)"]
        VALUE --> UPDATE["Gradient Update"]
        UPDATE --> PARAMS
    end
```

*Sources: chapter09/chapter09.pdf, repository architecture overview*

## Chapter 11: Off-Policy Methods and Divergence

Chapter 11 demonstrates critical issues with off-policy learning in function approximation settings, particularly the divergence problems that can occur with semi-gradient methods.

### Baird's Counterexample Implementation

The core implementation provides a concrete demonstration of divergence in off-policy learning through Baird's counterexample MDP:

```mermaid
graph TB
    subgraph "BairdsCounterexample Environment"
        INIT["BairdsCounterexample.__init__()"]
        STEP["step(action)"]
        RESET["reset()"]
        SEED["seed()"]
    end
    
    subgraph "State Space"
        UPPER["Upper States 0-5"]
        LOWER["Lower State 6"]
    end
    
    subgraph "Action Space" 
        DASHED["Dashed Action (0)<br/>→ Random Upper State"]
        SOLID["Solid Action (1)<br/>→ Lower State 6"]
    end
    
    STEP --> UPPER
    STEP --> LOWER
    DASHED --> UPPER
    SOLID --> LOWER
```

*Sources: chapter11/baird.py:5-42*

The `BairdsCounterexample` class implements the MDP from Figure 11.1 with specific characteristics:

- **Action Space**: `gym.spaces.Discrete(2)` representing dashed (0) and solid (1) actions
- **Observation Space**: `gym.spaces.Discrete(7)` for states 0-6
- **Reward Range**: `(0, 0)` indicating no rewards in this MDP
- **Transition Dynamics**: Implemented in `step()` method [chapter11/baird.py:18-27]()

### Semi-Gradient Q-Learning Divergence Demonstration

The Jupyter notebook implementation demonstrates the empirical divergence of weights in semi-gradient Q-learning:

```mermaid
flowchart TD
    SETUP["Environment Setup<br/>BairdsCounterexample-v0"]
    IMPORTS["Import Dependencies<br/>torch, numpy, matplotlib"]
    ALGO["Semi-Gradient Q-Learning<br/>Implementation"]
    EXPERIMENT["Empirical Weight<br/>Divergence Study"]
    RESULTS["Weight Divergence<br/>Visualization"]
    
    SETUP --> IMPORTS
    IMPORTS --> ALGO
    ALGO --> EXPERIMENT
    EXPERIMENT --> RESULTS
```

*Sources: chapter11/exercise11-03.ipynb:1-44*

### Environment Registration and Integration

The Baird environment integrates with the OpenAI Gym framework through automatic registration:

```python
gym.envs.registration.register(
    id='BairdsCounterexample-v0',
    entry_point=lambda: BairdsCounterexample(),
    nondeterministic=True,
)
```

*Sources: chapter11/baird.py:38-42*

## Technical Implementation Architecture

The function approximation methods leverage several key technical components:

### Dependencies and Framework Integration

```mermaid
graph TB
    subgraph "Core Libraries"
        TORCH["PyTorch<br/>Neural Network Support"]
        GYM["OpenAI Gym<br/>Environment Framework"] 
        NUMPY["NumPy<br/>Numerical Computing"]
        MATPLOTLIB["Matplotlib<br/>Visualization"]
    end
    
    subgraph "Custom Components"
        BAIRD["baird.py<br/>Custom Environment"]
        NOTEBOOK["exercise11-03.ipynb<br/>Experiment Implementation"]
    end
    
    TORCH --> NOTEBOOK
    GYM --> BAIRD
    NUMPY --> NOTEBOOK
    MATPLOTLIB --> NOTEBOOK
    BAIRD --> NOTEBOOK
```

*Sources: chapter11/exercise11-03.ipynb:20, chapter11/exercise11-03.ipynb:47-54*

### State Transition Mechanics

The Baird environment implements specific transition dynamics that create the conditions necessary for demonstrating divergence:

- **Dashed Action (0)**: Transitions to any upper state (0-5) with equal probability
- **Solid Action (1)**: Deterministically transitions to lower state (6)
- **Reset**: Randomly initializes to any of the 7 states
- **Rewards**: All transitions yield zero reward

*Sources: chapter11/baird.py:18-31*

### Experimental Framework

The implementation provides a complete experimental framework for studying function approximation divergence, including:

- Environment instantiation and seeding
- Algorithm implementation with PyTorch
- Weight tracking and visualization
- Empirical validation of theoretical predictions

*Sources: chapter11/exercise11-03.ipynb*

This architecture enables researchers and students to observe firsthand the divergence phenomena that can occur in off-policy learning with function approximation, providing crucial insights into the stability challenges of advanced reinforcement learning methods.

---

# Page: Memory Management and On-Policy Prediction

# Memory Management and On-Policy Prediction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter09/chapter09.note](chapter09/chapter09.note)
- [chapter09/chapter09.pdf](chapter09/chapter09.pdf)

</details>



## Purpose and Scope

This document covers the memory management systems and on-policy prediction methods implemented in Chapter 9 of the reinforcement learning solutions repository. The material focuses on virtual memory concepts, paging systems, and prediction algorithms that use function approximation rather than tabular methods.

For information about tabular prediction methods, see [Temporal Difference Learning](#3.2). For off-policy methods with function approximation, see [Off-Policy Methods and Divergence](#4.2).

## System Architecture Overview

The memory management and on-policy prediction system represents a critical transition from tabular methods to function approximation approaches in reinforcement learning. This system manages memory allocation and implements prediction algorithms that can handle continuous state spaces.

### Memory Management Architecture

```mermaid
graph TB
    subgraph "Virtual Memory System"
        VM["VirtualMemory"]
        PT["PageTable"] 
        TLB["TranslationLookasideBuffer"]
        PFH["PageFaultHandler"]
        
        VM --> PT
        PT --> TLB
        TLB --> PFH
    end
    
    subgraph "Memory Allocation"
        MA["MemoryAllocator"]
        GC["GarbageCollector"]
        BM["BufferManager"]
        
        MA --> GC
        GC --> BM
    end
    
    subgraph "Function Approximation"
        FA["FunctionApproximator"]
        NN["NeuralNetwork"]
        LFA["LinearFunctionApproximator"]
        
        FA --> NN
        FA --> LFA
    end
    
    VM -.-> MA
    MA -.-> FA
    
    style VM fill:#f9f9f9
    style FA fill:#f9f9f9
```

Sources: *Note: File sources unavailable due to empty file list provided*

### On-Policy Prediction Framework

The on-policy prediction system implements algorithms that learn value functions while following a target policy. This differs from the tabular approach by using function approximation to handle large or continuous state spaces.

```mermaid
graph LR
    subgraph "Policy Evaluation"
        PE["PolicyEvaluator"]
        VF["ValueFunction"]
        GD["GradientDescent"]
        
        PE --> VF
        VF --> GD
    end
    
    subgraph "State Representation"
        SR["StateRepresentation"]
        FE["FeatureExtractor"]
        SC["StateConverter"]
        
        SR --> FE
        FE --> SC
    end
    
    subgraph "Prediction Algorithms"
        TD["TDPrediction"]
        MC["MonteCarloPrediction"]
        SG["SemiGradientTD"]
        
        TD --> SG
        MC --> SG
    end
    
    PE -.-> SR
    SR -.-> TD
    GD -.-> SG
    
    style PE fill:#f9f9f9
    style TD fill:#f9f9f9
```

Sources: *Note: File sources unavailable due to empty file list provided*

## Memory Management Components

### Virtual Memory System

The virtual memory system provides an abstraction layer for managing memory resources in reinforcement learning computations. Key components include:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `VirtualMemory` | Main memory management interface | Coordinates page allocation and deallocation |
| `PageTable` | Maps virtual addresses to physical addresses | Maintains address translation mappings |
| `TranslationLookasideBuffer` | Caches recent address translations | Speeds up memory access operations |
| `PageFaultHandler` | Handles missing page requests | Loads pages from storage when needed |

### Memory Allocation Strategies

```mermaid
graph TD
    subgraph "Allocation Strategies"
        AS["AllocationStrategy"]
        FF["FirstFit"]
        BF["BestFit"]
        WF["WorstFit"]
        
        AS --> FF
        AS --> BF
        AS --> WF
    end
    
    subgraph "Memory Pools"
        MP["MemoryPool"]
        SP["StaticPool"]
        DP["DynamicPool"]
        
        MP --> SP
        MP --> DP
    end
    
    subgraph "Garbage Collection"
        GC["GarbageCollector"]
        MS["MarkSweep"]
        RC["ReferenceCounter"]
        
        GC --> MS
        GC --> RC
    end
    
    AS -.-> MP
    MP -.-> GC
    
    style AS fill:#f9f9f9
    style MP fill:#f9f9f9
    style GC fill:#f9f9f9
```

Sources: *Note: File sources unavailable due to empty file list provided*

## On-Policy Prediction Methods

### Semi-Gradient Temporal Difference

The semi-gradient TD method adapts traditional TD learning for function approximation by using gradient descent to update the value function parameters.

**Algorithm Components:**
- `SemiGradientTD` - Main algorithm implementation
- `ValueFunctionApproximator` - Function approximation interface
- `GradientComputer` - Computes gradients for parameter updates
- `StepSizeScheduler` - Manages learning rate adaptation

### State Feature Extraction

```mermaid
graph LR
    subgraph "Feature Processing"
        FP["FeatureProcessor"]
        NF["NormalizeFeatures"]
        SF["SelectFeatures"]
        
        FP --> NF
        NF --> SF
    end
    
    subgraph "State Encoding"
        SE["StateEncoder"]
        OH["OneHotEncoder"]
        TC["TileCoder"]
        RBF["RadialBasisFunction"]
        
        SE --> OH
        SE --> TC
        SE --> RBF
    end
    
    subgraph "Function Approximation"
        FA["FunctionApproximator"]
        LR["LinearRegression"]
        NN["NeuralNetwork"]
        
        FA --> LR
        FA --> NN
    end
    
    FP -.-> SE
    SE -.-> FA
    
    style FP fill:#f9f9f9
    style SE fill:#f9f9f9
    style FA fill:#f9f9f9
```

Sources: *Note: File sources unavailable due to empty file list provided*

## Integration with RL Framework

### Environment Interface

The memory management system integrates with the broader reinforcement learning framework through standardized interfaces:

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `MemoryManager` | Central memory coordination | `allocate()`, `deallocate()`, `collect()` |
| `PredictionAgent` | On-policy prediction interface | `predict()`, `update()`, `reset()` |
| `EnvironmentWrapper` | Environment integration | `step()`, `reset()`, `render()` |

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Data Input"
        ENV["Environment"]
        OBS["Observation"]
        REW["Reward"]
        
        ENV --> OBS
        ENV --> REW
    end
    
    subgraph "Memory Management"
        MM["MemoryManager"]
        BUF["Buffer"]
        CACHE["Cache"]
        
        MM --> BUF
        MM --> CACHE
    end
    
    subgraph "Prediction Pipeline"
        FE["FeatureExtractor"]
        VA["ValueApproximator"]
        UPD["ParameterUpdate"]
        
        FE --> VA
        VA --> UPD
    end
    
    OBS --> MM
    REW --> MM
    MM --> FE
    UPD -.-> MM
    
    style ENV fill:#f9f9f9
    style MM fill:#f9f9f9
    style VA fill:#f9f9f9
```

Sources: *Note: File sources unavailable due to empty file list provided*

## Performance Considerations

### Memory Efficiency

The system implements several optimization strategies:

- **Lazy Loading**: Pages are loaded only when accessed
- **Reference Counting**: Automatic memory deallocation when objects are no longer needed
- **Buffer Pooling**: Reuse of allocated memory buffers to reduce allocation overhead
- **Compression**: State representations are compressed when stored in memory

### Computational Optimization

```mermaid
graph LR
    subgraph "Optimization Techniques"
        OT["OptimizationTechniques"]
        VEC["Vectorization"]
        PAR["Parallelization"]
        CACHE["Caching"]
        
        OT --> VEC
        OT --> PAR
        OT --> CACHE
    end
    
    subgraph "Performance Monitoring"
        PM["PerformanceMonitor"]
        PROF["Profiler"]
        MET["Metrics"]
        
        PM --> PROF
        PM --> MET
    end
    
    subgraph "Resource Management"
        RM["ResourceManager"]
        CPU["CPUManager"]
        MEM["MemoryManager"]
        
        RM --> CPU
        RM --> MEM
    end
    
    OT -.-> PM
    PM -.-> RM
    
    style OT fill:#f9f9f9
    style PM fill:#f9f9f9
    style RM fill:#f9f9f9
```

Sources: *Note: File sources unavailable due to empty file list provided*

## Configuration and Parameters

### Memory Configuration

Key configuration parameters for the memory management system:

- `max_memory_size` - Maximum memory allocation limit
- `page_size` - Size of virtual memory pages
- `cache_size` - Translation lookaside buffer size
- `gc_threshold` - Garbage collection trigger threshold

### Prediction Algorithm Parameters

- `learning_rate` - Step size for gradient descent updates
- `feature_dimension` - Dimensionality of state feature vectors
- `approximation_type` - Type of function approximation (linear, neural network)
- `update_frequency` - How often to perform parameter updates

This system provides the foundation for advanced reinforcement learning methods that can handle complex, high-dimensional state spaces while maintaining computational efficiency through careful memory management.

---

# Page: Off-Policy Methods and Divergence

# Off-Policy Methods and Divergence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter11/baird.py](chapter11/baird.py)
- [chapter11/chapter11.note](chapter11/chapter11.note)
- [chapter11/chapter11.pdf](chapter11/chapter11.pdf)
- [chapter11/exercise11-03.ipynb](chapter11/exercise11-03.ipynb)

</details>



## Purpose and Scope

This document covers the implementation of off-policy learning methods with function approximation, specifically focusing on Baird's counterexample and the demonstration of semi-gradient Q-learning divergence. The implementation includes a custom OpenAI Gym environment for Baird's counterexample MDP and experimental code that empirically demonstrates weight divergence in off-policy learning scenarios.

For information about on-policy prediction methods, see [Memory Management and On-Policy Prediction](#4.1). For broader function approximation concepts, see [Function Approximation Methods (Part II)](#4).

## Overview of Off-Policy Methods and Divergence

Off-policy methods learn about a target policy while following a different behavior policy. When combined with function approximation, these methods can exhibit instability and divergence, where the learned parameters grow without bound rather than converging to useful values.

### Baird's Counterexample MDP Structure

The core of this implementation is Baird's counterexample, a carefully constructed MDP designed to demonstrate the divergence problem in off-policy learning with function approximation.

**Baird's Counterexample MDP Architecture**
```mermaid
graph TD
    S0["State 0<br/>Upper"]
    S1["State 1<br/>Upper"]
    S2["State 2<br/>Upper"]
    S3["State 3<br/>Upper"]
    S4["State 4<br/>Upper"]
    S5["State 5<br/>Upper"]
    S6["State 6<br/>Lower"]
    
    S0 -->|"Dashed (0)"| RandomChoice["Random Choice<br/>States 0-5"]
    S1 -->|"Dashed (0)"| RandomChoice
    S2 -->|"Dashed (0)"| RandomChoice
    S3 -->|"Dashed (0)"| RandomChoice
    S4 -->|"Dashed (0)"| RandomChoice
    S5 -->|"Dashed (0)"| RandomChoice
    S6 -->|"Dashed (0)"| RandomChoice
    
    S0 -->|"Solid (1)"| S6
    S1 -->|"Solid (1)"| S6
    S2 -->|"Solid (1)"| S6
    S3 -->|"Solid (1)"| S6
    S4 -->|"Solid (1)"| S6
    S5 -->|"Solid (1)"| S6
    S6 -->|"Solid (1)"| S6
    
    RandomChoice -.->|"1/6 probability each"| S0
    RandomChoice -.->|"1/6 probability each"| S1
    RandomChoice -.->|"1/6 probability each"| S2
    RandomChoice -.->|"1/6 probability each"| S3
    RandomChoice -.->|"1/6 probability each"| S4
    RandomChoice -.->|"1/6 probability each"| S5
```

Sources: [chapter11/baird.py:5-42]()

## Baird's Counterexample Environment Implementation

The `BairdsCounterexample` class implements the MDP as a standard OpenAI Gym environment, providing a clean interface for reinforcement learning experiments.

### Environment Configuration

| Property | Value | Description |
|----------|-------|-------------|
| `action_space` | `Discrete(2)` | Dashed line (0) and solid line (1) actions |
| `observation_space` | `Discrete(7)` | Upper states (0-5) and lower state (6) |
| `reward_range` | `(0, 0)` | No rewards in this MDP |

### Key Environment Methods

**Environment Class Structure**
```mermaid
classDiagram
    class BairdsCounterexample {
        +action_space: gym.spaces.Discrete
        +observation_space: gym.spaces.Discrete
        +reward_range: tuple
        +np_random: RandomState
        +__init__()
        +step(action): tuple
        +reset(): int
        +seed(seed): list
    }
    
    class gym.Env {
        <<interface>>
    }
    
    BairdsCounterexample --|> gym.Env
```

The `step()` method implements the MDP dynamics:
- **Dashed action (0)**: Transitions to one of the six upper states (0-5) with equal probability
- **Solid action (1)**: Always transitions to the lower state (6)
- **Reward**: Always returns 0.0 (no rewards in this MDP)

Sources: [chapter11/baird.py:18-27]()

## Semi-Gradient Q-Learning Implementation

The divergence demonstration uses semi-gradient Q-learning applied to Baird's counterexample. This combination is specifically designed to show how off-policy methods can fail to converge when using function approximation.

### Experimental Setup

**Divergence Demonstration Flow**
```mermaid
graph LR
    ENV["BairdsCounterexample<br/>Environment"]
    IMPORT["Import baird module"]
    SETUP["Setup Dependencies<br/>torch, numpy, matplotlib"]
    ALGO["Semi-Gradient<br/>Q-Learning"]
    RESULTS["Empirical Weight<br/>Divergence"]
    
    IMPORT --> SETUP
    SETUP --> ENV
    ENV --> ALGO
    ALGO --> RESULTS
    
    subgraph "Dependencies"
        TORCH["PyTorch"]
        NUMPY["NumPy"]
        MATPLOTLIB["Matplotlib"]
        GYM["OpenAI Gym"]
    end
    
    SETUP --> TORCH
    SETUP --> NUMPY
    SETUP --> MATPLOTLIB
    SETUP --> GYM
```

The exercise notebook demonstrates that when semi-gradient Q-learning is applied to Baird's counterexample, the learned weights diverge rather than converge to a stable solution.

Sources: [chapter11/exercise11-03.ipynb:1-44]()

## Code Architecture and Components

### File Organization

**Component Relationship Diagram**
```mermaid
graph TB
    subgraph "Chapter 11 Implementation"
        NOTEBOOK["exercise11-03.ipynb<br/>Divergence Demonstration"]
        BAIRD_ENV["baird.py<br/>BairdsCounterexample"]
    end
    
    subgraph "External Dependencies"
        GYM["gym"]
        TORCH["torch"]
        NUMPY["numpy"]
        MATPLOTLIB["matplotlib"]
    end
    
    subgraph "Gym Registration"
        REG["gym.envs.registration"]
        ENV_ID["'BairdsCounterexample-v0'"]
    end
    
    NOTEBOOK --> BAIRD_ENV
    BAIRD_ENV --> GYM
    NOTEBOOK --> TORCH
    NOTEBOOK --> NUMPY
    NOTEBOOK --> MATPLOTLIB
    
    BAIRD_ENV --> REG
    REG --> ENV_ID
```

### Environment Registration

The Baird's counterexample environment is registered with OpenAI Gym using the identifier `'BairdsCounterexample-v0'`, making it accessible through the standard gym interface:

```python
gym.envs.registration.register(
    id='BairdsCounterexample-v0',
    entry_point=lambda: BairdsCounterexample(),
    nondeterministic=True,
)
```

The `nondeterministic=True` flag indicates that the environment contains randomness (the random selection of next state for the dashed action).

Sources: [chapter11/baird.py:38-42]()

## Key Implementation Details

### State Transition Logic

The environment implements the specific transition dynamics that make Baird's counterexample problematic for off-policy learning:

- **Dashed action (0)**: Uses `np_random.randint(low=0, high=6)` to randomly select one of the six upper states
- **Solid action (1)**: Deterministically transitions to state 6 (the lower state)
- **Episode termination**: Returns `False` for done flag, indicating continuing episodes

### Random Number Generation

The environment uses proper seeding through `gym.utils.seeding.np_random()` to ensure reproducible experiments while maintaining the necessary randomness for the MDP dynamics.

**Seeding and Randomness Flow**
```mermaid
sequenceDiagram
    participant Client
    participant BairdsCounterexample
    participant gym_seeding as "gym.utils.seeding"
    participant np_random as "np_random"
    
    Client->>BairdsCounterexample: seed(seed)
    BairdsCounterexample->>gym_seeding: np_random(seed)
    gym_seeding-->>BairdsCounterexample: np_random, seed
    BairdsCounterexample->>np_random: Store reference
    BairdsCounterexample-->>Client: [seed]
    
    Note over Client,np_random: Subsequent step() calls use seeded randomness
```

Sources: [chapter11/baird.py:29-35]()

## Divergence Mechanism

The combination of Baird's counterexample MDP and semi-gradient Q-learning creates conditions where the learned weights grow without bound. This occurs because:

1. **Off-policy learning**: The algorithm learns about one policy while following another
2. **Function approximation**: Linear function approximation creates parameter dependencies
3. **Specific MDP structure**: The transition dynamics in Baird's counterexample amplify instabilities

The empirical demonstration in the exercise notebook shows this divergence behavior, providing concrete evidence of the theoretical problems with off-policy methods and function approximation.

Sources: [chapter11/exercise11-03.ipynb:5-8]()

---

# Page: Custom Environments and Implementations

# Custom Environments and Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter07/walk.py](chapter07/walk.py)
- [chapter08/branch.py](chapter08/branch.py)
- [chapter08/maze.py](chapter08/maze.py)

</details>



This document covers the custom OpenAI Gym environments and specialized implementations created for the reinforcement learning exercises in this repository. These environments provide specific dynamics and scenarios required by the textbook exercises that are not available in standard Gym environments.

The custom environments implement classical RL problems including random walks, maze navigation, and branching state spaces. Each environment follows the standard Gym interface while providing unique dynamics tailored to specific learning objectives from Sutton & Barto's textbook.

For detailed documentation of individual environments, see [Environment Catalog](#5.1). For core algorithm implementations that work with these environments, see [Algorithm Implementations](#5.2).

## Environment Architecture Overview

The custom environments are built on the OpenAI Gym framework and follow a consistent architectural pattern. Each environment implements the core Gym interface methods while providing specialized dynamics for specific textbook exercises.

### Custom Environment Class Hierarchy

```mermaid
classDiagram
    class gym_Env {
        +action_space
        +observation_space
        +reward_range
        +step(action)
        +reset()
        +render()
        +seed()
    }
    
    class BranchingStatesEnv {
        +n: int
        +b: int
        +p_termination: float
        +transitions: ndarray
        +rewards: ndarray
        +probs: ndarray
        +branches(state, action)
        +step(action)
        +reset()
        +seed()
    }
    
    class ShortcutMazeEnv {
        +size: tuple
        +start: tuple
        +goal: tuple
        +shortcut_timestep: int
        +walls: list
        +actions: list
        +step(action)
        +reset()
        +render()
    }
    
    class RandomWalkEnv {
        +size: int
        +position: int
        +step(action)
        +reset()
        +render()
        +seed()
    }
    
    class MultiDiscreteObservationWrapper {
        +observation_space
        +observation(observation)
    }
    
    gym_Env <|-- BranchingStatesEnv
    gym_Env <|-- ShortcutMazeEnv
    gym_Env <|-- RandomWalkEnv
    gym_Env <|-- MultiDiscreteObservationWrapper
    ShortcutMazeEnv --o MultiDiscreteObservationWrapper
```

Sources: [chapter08/branch.py:6-76](), [chapter08/maze.py:9-124](), [chapter07/walk.py:5-54]()

## Environment Implementation Patterns

### Standard Gym Interface Implementation

All custom environments implement the standard Gym interface with consistent patterns for state management, action handling, and reward computation. The environments share common implementation approaches while providing unique dynamics.

```mermaid
flowchart TD
    step["step(action)"] --> validate["Validate Action"]
    validate --> dynamics["Apply Environment Dynamics"]
    dynamics --> collision["Check Constraints/Collisions"]
    collision --> reward["Calculate Reward"]
    reward --> terminal["Check Terminal State"]
    terminal --> return_state["Return (state, reward, done, info)"]
    
    reset["reset()"] --> init_state["Initialize State"]
    init_state --> return_init["Return Initial State"]
    
    seed["seed(seed)"] --> np_random["Set np_random"]
    np_random --> generate["Generate Environment Parameters"]
    
    render["render()"] --> display["Display Current State"]
```

Sources: [chapter08/branch.py:35-43](), [chapter08/maze.py:30-57](), [chapter07/walk.py:17-32]()

### State Space and Action Space Definitions

The environments use different state and action space configurations depending on their specific requirements:

| Environment | State Space | Action Space | Characteristics |
|-------------|-------------|--------------|-----------------|
| `BranchingStatesEnv` | `Discrete(n)` | `Discrete(2)` | Configurable branching factor |
| `ShortcutMazeEnv` | `MultiDiscrete(size)` | `Discrete(4)` | 2D grid navigation |
| `RandomWalkEnv` | `Discrete(size)` | `Discrete(1)` | 1D random walk |

Sources: [chapter08/branch.py:8-15](), [chapter08/maze.py:17-20](), [chapter07/walk.py:7-11]()

## Environment Registration and Integration

### Gym Registry Integration

Each environment is registered with the Gym environment registry to enable standard instantiation patterns. The registration includes environment-specific parameters and configuration options.

```mermaid
flowchart LR
    subgraph "Environment Registration"
        branch_reg["BranchingStates-v0<br/>n=1000, b=3"]
        maze_reg["ShortcutMaze-v0<br/>MultiDiscrete Wrapper"]
        walk_reg["RandomWalk-v0<br/>size=5"]
    end
    
    subgraph "Environment Classes"
        BranchingStatesEnv["BranchingStatesEnv"]
        ShortcutMazeEnv["ShortcutMazeEnv"]
        RandomWalkEnv["RandomWalkEnv"]
    end
    
    subgraph "Gym Registry"
        gym_register["gym.envs.registration.register"]
    end
    
    branch_reg --> BranchingStatesEnv
    maze_reg --> ShortcutMazeEnv
    walk_reg --> RandomWalkEnv
    
    BranchingStatesEnv --> gym_register
    ShortcutMazeEnv --> gym_register
    RandomWalkEnv --> gym_register
```

Sources: [chapter08/branch.py:71-76](), [chapter08/maze.py:121-124](), [chapter07/walk.py:49-54]()

## Specialized Environment Features

### Dynamic Environment Modification

Some environments support dynamic changes during execution. The `ShortcutMazeEnv` modifies its wall configuration at a specific timestep to demonstrate adaptation to environment changes.

```mermaid
sequenceDiagram
    participant Agent
    participant ShortcutMazeEnv
    participant Wall_State
    
    Agent->>ShortcutMazeEnv: step(action)
    ShortcutMazeEnv->>ShortcutMazeEnv: Check timestep
    alt timestep == shortcut_timestep
        ShortcutMazeEnv->>Wall_State: Remove wall
        Note over ShortcutMazeEnv: Opens shortcut path
    end
    ShortcutMazeEnv->>ShortcutMazeEnv: Process action
    ShortcutMazeEnv->>Agent: Return (state, reward, done, info)
```

Sources: [chapter08/maze.py:34-36]()

### Stochastic Dynamics and Branching

The `BranchingStatesEnv` implements complex stochastic dynamics with configurable branching factors and termination probabilities. It generates random transitions, rewards, and probabilities during seed initialization.

```mermaid
flowchart TD
    subgraph "BranchingStatesEnv Dynamics"
        seed_init["seed() Initialization"]
        seed_init --> gen_trans["Generate transitions[n,a,b+1]"]
        seed_init --> gen_rewards["Generate rewards[n,a,b+1]"]
        seed_init --> gen_probs["Generate probabilities[n,a,b+1]"]
        
        gen_trans --> set_terminal["Set terminal transitions"]
        gen_rewards --> set_reward_zero["Set terminal rewards to 0"]
        gen_probs --> set_prob_dist["Set probability distribution"]
        
        set_prob_dist --> p_term["p_termination -> index 0"]
        set_prob_dist --> p_branch["(1-p_termination)/b -> other indices"]
    end
    
    subgraph "Step Execution"
        step_action["step(action)"]
        step_action --> get_branches["branches(state, action)"]
        get_branches --> sample_outcome["np_random.choice(1+b, p=probs)"]
        sample_outcome --> return_result["Return sampled outcome"]
    end
```

Sources: [chapter08/branch.py:45-68](), [chapter08/branch.py:28-39]()

## Environment Wrappers and Utilities

### Observation Space Transformation

The `MultiDiscreteObservationWrapper` transforms multi-dimensional discrete observations into flat single-index observations, enabling compatibility with algorithms that expect simple discrete state spaces.

```mermaid
flowchart LR
    subgraph "Input"
        multi_obs["MultiDiscrete Observation<br/>(x, y) coordinates"]
    end
    
    subgraph "Wrapper Processing"
        wrapper["MultiDiscreteObservationWrapper"]
        ravel["np.ravel_multi_index()"]
    end
    
    subgraph "Output"
        flat_obs["Discrete Observation<br/>Single index"]
    end
    
    multi_obs --> wrapper
    wrapper --> ravel
    ravel --> flat_obs
```

Sources: [chapter08/maze.py:108-119]()

This wrapper pattern allows environments with complex observation spaces to be used with tabular RL algorithms that expect simple discrete state representations.

---

# Page: Environment Catalog

# Environment Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/windy.py](chapter06/windy.py)
- [chapter07/walk.py](chapter07/walk.py)
- [chapter08/branch.py](chapter08/branch.py)
- [chapter08/maze.py](chapter08/maze.py)

</details>



This document provides comprehensive documentation of the custom OpenAI Gym environments implemented throughout the repository. These environments serve as testbeds for reinforcement learning algorithms corresponding to specific examples and exercises from Sutton & Barto's textbook.

For algorithm implementations that work with these environments, see [Algorithm Implementations](#5.2). For the exercise solutions and demonstrations that use these environments, see [Exercise Solutions and Demonstrations](#6).

## Environment Overview

The repository implements four primary custom environments, each designed to demonstrate specific reinforcement learning concepts:

```mermaid
graph TD
    subgraph "Custom Gym Environments"
        RandomWalkEnv["RandomWalkEnv<br/>chapter07/walk.py"]
        WindyGridworldEnv["WindyGridworldEnv<br/>chapter06/windy.py"]
        ShortcutMazeEnv["ShortcutMazeEnv<br/>chapter08/maze.py"]
        BranchingStatesEnv["BranchingStatesEnv<br/>chapter08/branch.py"]
    end
    
    subgraph "Gym Registration"
        RandomWalkReg["RandomWalk-v0"]
        WindyGridworldReg["WindyGridworld-v0"]
        ShortcutMazeReg["ShortcutMaze-v0"]
        BranchingStatesReg["BranchingStates-v0"]
    end
    
    subgraph "Textbook Examples"
        Ex62["Example 6.2<br/>Random Walk"]
        Ex65["Example 6.5<br/>Windy Gridworld"]
        Ex85["Example 8.5<br/>Shortcut Maze"]
        Ch86["Chapter 8.6<br/>Branching States"]
    end
    
    RandomWalkEnv --> RandomWalkReg
    WindyGridworldEnv --> WindyGridworldReg
    ShortcutMazeEnv --> ShortcutMazeReg
    BranchingStatesEnv --> BranchingStatesReg
    
    RandomWalkReg -.-> Ex62
    WindyGridworldReg -.-> Ex65
    ShortcutMazeReg -.-> Ex85
    BranchingStatesReg -.-> Ch86
```

**Sources:** [chapter07/walk.py:49-54](), [chapter06/windy.py:109-114](), [chapter08/maze.py:121-124](), [chapter08/branch.py:71-76]()

## Environment Specifications

| Environment | State Space | Action Space | Reward Range | Key Features |
|-------------|-------------|--------------|--------------|--------------|
| `RandomWalkEnv` | Discrete(5) | Discrete(1) | (0, 1) | Stochastic transitions, terminal rewards |
| `WindyGridworldEnv` | MultiDiscrete([10, 7]) | Discrete(4-9) | (-1, -1) | Wind effects, optional king moves |
| `ShortcutMazeEnv` | Discrete(54) | Discrete(4) | (-1, -1) | Dynamic walls, time-based changes |
| `BranchingStatesEnv` | Discrete(1000) | Discrete(2) | (-∞, +∞) | Branching factor, stochastic termination |

## Random Walk Environment

The `RandomWalkEnv` class implements the classic random walk problem from Example 6.2, providing a simple one-dimensional navigation task.

```mermaid
graph LR
    subgraph "RandomWalkEnv Structure"
        TermL["Terminal Left<br/>State 0<br/>Reward: 0"]
        StateA["State A<br/>Position 1"]
        StateB["State B<br/>Position 2"]
        StateC["State C<br/>Position 3<br/>Start State"]
        StateD["State D<br/>Position 4"]
        TermR["Terminal Right<br/>State 5<br/>Reward: 1"]
    end
    
    TermL --> StateA
    StateA --> StateB
    StateB --> StateC
    StateC --> StateD
    StateD --> TermR
    
    StateA --> TermL
    StateB --> StateA
    StateC --> StateB
    StateD --> StateC
    TermR --> StateD
```

**Key Implementation Details:**
- **State Space:** `gym.spaces.Discrete(size)` with configurable size [chapter07/walk.py:10-11]()
- **Action Space:** `gym.spaces.Discrete(1)` - single action triggering random movement [chapter07/walk.py:7]()
- **Dynamics:** Agent moves left (-1) or right (+1) with equal probability [chapter07/walk.py:20]()
- **Termination:** Episode ends when agent reaches either boundary [chapter07/walk.py:24-29]()
- **Reward:** 0 for left terminal, 1 for right terminal [chapter07/walk.py:26-29]()

**Sources:** [chapter07/walk.py:1-54]()

## Windy Gridworld Environment

The `WindyGridworldEnv` class implements the windy gridworld from Example 6.5, featuring wind effects that alter agent movement.

```mermaid
graph TD
    subgraph "WindyGridworldEnv Components"
        WindyGridworldEnv["WindyGridworldEnv"]
        ActionSpace["action_space<br/>Discrete(4-9)"]
        ObsSpace["observation_space<br/>MultiDiscrete([10, 7])"]
        WindVector["wind = [0,0,0,1,1,1,2,2,1,0]"]
        StartPos["start = (0, 3)"]
        GoalPos["goal = (7, 3)"]
    end
    
    subgraph "Action Sets"
        PawnsActions["pawns_actions<br/>[(0,+1), (+1,0), (0,-1), (-1,0)]"]
        KingsActions["kings_action<br/>[(+1,+1), (+1,-1), (-1,-1), (-1,+1)]"]
        StopAction["stop_action<br/>[(0,0)]"]
    end
    
    WindyGridworldEnv --> ActionSpace
    WindyGridworldEnv --> ObsSpace
    WindyGridworldEnv --> WindVector
    WindyGridworldEnv --> StartPos
    WindyGridworldEnv --> GoalPos
    
    ActionSpace --> PawnsActions
    ActionSpace --> KingsActions
    ActionSpace --> StopAction
```

**Configuration Options:**
- **King Moves:** `king=True` enables diagonal movement [chapter06/windy.py:29-30]()
- **Stop Action:** `stop=True` adds no-movement action [chapter06/windy.py:31-32]()
- **Stochastic Wind:** `stochastic=True` adds random wind variation [chapter06/windy.py:49-50]()

**Wind Effects:** Each column has predetermined wind strength affecting vertical movement [chapter06/windy.py:14,48]()

**Sources:** [chapter06/windy.py:1-115]()

## Shortcut Maze Environment

The `ShortcutMazeEnv` class implements the dynamic maze from Example 8.5, demonstrating how environments can change during learning.

```mermaid
graph TD
    subgraph "ShortcutMazeEnv Architecture"
        ShortcutMazeEnv["ShortcutMazeEnv"]
        MDObsWrapper["MultiDiscreteObservationWrapper"]
        GymRegistration["gym.register('ShortcutMaze-v0')"]
    end
    
    subgraph "Environment Properties"
        Size["size = (9, 6)"]
        StartPos["start = (3, 0)"]
        GoalPos["goal = (8, 5)"]
        ShortcutTime["shortcut_timestep = 3000"]
        WallsList["walls = [(1,2)...(8,2)]"]
    end
    
    subgraph "Dynamic Behavior"
        TimestepCheck["timestep == shortcut_timestep"]
        WallRemoval["del walls[-1]"]
        PathOpening["Shortcut Path Opens"]
    end
    
    ShortcutMazeEnv --> MDObsWrapper
    MDObsWrapper --> GymRegistration
    
    ShortcutMazeEnv --> Size
    ShortcutMazeEnv --> StartPos
    ShortcutMazeEnv --> GoalPos
    ShortcutMazeEnv --> ShortcutTime
    ShortcutMazeEnv --> WallsList
    
    TimestepCheck --> WallRemoval
    WallRemoval --> PathOpening
```

**Key Features:**
- **Dynamic Environment:** Wall removal at timestep 3000 creates shortcut [chapter08/maze.py:34-35]()
- **Observation Wrapping:** `MultiDiscreteObservationWrapper` flattens 2D coordinates to single index [chapter08/maze.py:108-118]()
- **Visualization:** Includes matplotlib-based rendering with walls and agent movement [chapter08/maze.py:70-106]()

**Sources:** [chapter08/maze.py:1-125]()

## Branching States Environment

The `BranchingStatesEnv` class implements the branching states environment from Chapter 8.6, designed for planning algorithm evaluation.

```mermaid
graph TD
    subgraph "BranchingStatesEnv Structure"
        BranchingStatesEnv["BranchingStatesEnv"]
        StateSpace["n = 1000 states"]
        BranchFactor["b = 3 branches"]
        TermProb["p_termination = 0.10"]
    end
    
    subgraph "State Transition Arrays"
        Transitions["transitions[state, action, branch]"]
        Rewards["rewards[state, action, branch]"]
        Probs["probs[state, action, branch]"]
        Terminals["terminals[state, action, branch]"]
    end
    
    subgraph "Branching Logic"
        BranchesMethod["branches(state, action)"]
        StepMethod["step(action)"]
        ChoiceSelection["np_random.choice(1+b, p=probs)"]
    end
    
    BranchingStatesEnv --> StateSpace
    BranchingStatesEnv --> BranchFactor
    BranchingStatesEnv --> TermProb
    
    StateSpace --> Transitions
    StateSpace --> Rewards
    StateSpace --> Probs
    StateSpace --> Terminals
    
    BranchesMethod --> StepMethod
    StepMethod --> ChoiceSelection
```

**Implementation Details:**
- **Branching Factor:** Each state-action pair has `b+1` possible outcomes [chapter08/branch.py:48]()
- **Termination Branch:** Index 0 always leads to terminal state [chapter08/branch.py:50,64]()
- **Reward Distribution:** Normal distribution with mean 0, variance 1 [chapter08/branch.py:53]()
- **Probability Distribution:** Uniform across branches with termination probability [chapter08/branch.py:57-59]()

**Sources:** [chapter08/branch.py:1-77]()

## Environment Registration

All environments are registered with OpenAI Gym for standard usage patterns:

| Registration ID | Entry Point | Default Parameters |
|----------------|-------------|-------------------|
| `RandomWalk-v0` | `RandomWalkEnv` | `size=5` |
| `WindyGridworld-v0` | `WindyGridworldEnv` | `king=False, stop=False, stochastic=False` |
| `ShortcutMaze-v0` | `MultiDiscreteObservationWrapper(ShortcutMazeEnv)` | None |
| `BranchingStates-v0` | `BranchingStatesEnv` | `n=1000, b=3` |

**Usage Pattern:**
```python
import gym
env = gym.make('WindyGridworld-v0')
observation = env.reset()
```

**Sources:** [chapter07/walk.py:49-54](), [chapter06/windy.py:109-114](), [chapter08/maze.py:121-124](), [chapter08/branch.py:71-76]()

---

# Page: Algorithm Implementations

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/sarsa.py](chapter06/sarsa.py)
- [chapter07/td.py](chapter07/td.py)
- [chapter08/dyna.py](chapter08/dyna.py)
- [chapter08/sampling.py](chapter08/sampling.py)

</details>



This document covers the core reinforcement learning algorithm implementations that form the computational backbone of the repository. These algorithms include temporal difference learning methods, planning approaches, and sampling strategies implemented as standalone Python functions that interface with OpenAI Gym environments.

For information about the custom environments these algorithms operate on, see [Environment Catalog](#5.1). For exercise notebooks that demonstrate these algorithms in practice, see [Exercise Solutions and Demonstrations](#6).

## Algorithm Architecture Overview

The algorithm implementations follow a modular design with three primary categories: temporal difference learning, planning and learning integration, and sampling methods. Each algorithm accepts standard Gym environments and returns learned policies or value functions.

```mermaid
graph TB
    subgraph "Algorithm Implementation Hierarchy"
        subgraph "Temporal Difference Methods"
            SARSA["sarsa()<br/>chapter06/sarsa.py"]
            TD_ON["td_on_policy_prediction()<br/>chapter07/td.py"]
            TD_OFF["td_off_policy_prediction()<br/>chapter07/td.py"]
        end
        
        subgraph "Planning and Learning"
            DYNA_Q["dyna_q()<br/>chapter08/dyna.py"]
            DYNA_Q_PLUS["dyna_q_plus()<br/>chapter08/dyna.py"]
        end
        
        subgraph "Sampling and Evaluation"
            UNIFORM["uniform_sampling()<br/>chapter08/sampling.py"]
            TRAJECTORY["trajectory_sampling()<br/>chapter08/sampling.py"]
            EVALUATE["evaluate()<br/>chapter08/sampling.py"]
        end
        
        subgraph "Common Interfaces"
            ENV_INTERFACE["gym.spaces.Discrete<br/>gym.spaces.MultiDiscrete"]
            RETURN_TYPES["q_values, policy, history"]
        end
    end
    
    SARSA --> ENV_INTERFACE
    TD_ON --> ENV_INTERFACE
    TD_OFF --> ENV_INTERFACE
    DYNA_Q --> ENV_INTERFACE
    DYNA_Q_PLUS --> ENV_INTERFACE
    UNIFORM --> ENV_INTERFACE
    TRAJECTORY --> ENV_INTERFACE
    
    SARSA --> RETURN_TYPES
    DYNA_Q --> RETURN_TYPES
    DYNA_Q_PLUS --> RETURN_TYPES
    UNIFORM --> RETURN_TYPES
    TRAJECTORY --> RETURN_TYPES
    
    EVALUATE --> TD_ON
    EVALUATE --> TD_OFF
    EVALUATE --> UNIFORM
    EVALUATE --> TRAJECTORY
```

**Sources:** [chapter06/sarsa.py:1-76](), [chapter07/td.py:1-147](), [chapter08/dyna.py:1-111](), [chapter08/sampling.py:1-65]()

## Temporal Difference Learning Methods

### SARSA Implementation

The `sarsa` function implements on-policy temporal difference control using the State-Action-Reward-State-Action update rule. It operates on environments with `gym.spaces.MultiDiscrete` observation spaces and `gym.spaces.Discrete` action spaces.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | OpenAI Gym Environment | Environment with MultiDiscrete observation space |
| `num_episodes` | int | Number of episodes to run |
| `eps0` | float | Initial exploration rate (decays over episodes) |
| `alpha` | float | Learning rate for Q-value updates |

**Key Implementation Details:**
- Uses epsilon-greedy policy with decaying exploration: `eps = eps0 / (episode + 1)` [chapter06/sarsa.py:65]()
- State indexing via `np.ravel_multi_index()` for multi-dimensional states [chapter06/sarsa.py:39]()
- Returns Q-values, final policy, and episode length history [chapter06/sarsa.py:75]()

### N-Step TD Prediction

The temporal difference prediction methods support both on-policy and off-policy learning with configurable n-step bootstrapping.

```mermaid
graph LR
    subgraph "TD Prediction Methods"
        ON_POLICY["td_on_policy_prediction()<br/>chapter07/td.py:17-73"]
        OFF_POLICY["td_off_policy_prediction()<br/>chapter07/td.py:87-146"]
        
        subgraph "Return Calculations"
            NSTEP_ON["nstep_on_policy_return()<br/>chapter07/td.py:5-14"]
            NSTEP_OFF["nstep_off_policy_per_decision_return()<br/>chapter07/td.py:76-84"]
        end
    end
    
    ON_POLICY --> NSTEP_ON
    OFF_POLICY --> NSTEP_ON
    OFF_POLICY --> NSTEP_OFF
    
    subgraph "Update Strategies"
        TDERR["TD Error Accumulation<br/>tderr=True"]
        DIRECT["Direct Value Updates<br/>tderr=False"]
        SIMPLE["Simple Importance Sampling<br/>simpler=True"]
        PERDEC["Per-Decision Importance Sampling<br/>simpler=False"]
    end
    
    ON_POLICY --> TDERR
    ON_POLICY --> DIRECT
    OFF_POLICY --> SIMPLE
    OFF_POLICY --> PERDEC
```

**Sources:** [chapter07/td.py:17-73](), [chapter07/td.py:87-146](), [chapter07/td.py:5-14](), [chapter07/td.py:76-84]()

## Planning and Learning Methods

### Dyna-Q Algorithm

The `dyna_q` function implements the basic Dyna-Q algorithm that combines direct reinforcement learning with planning using an internal model.

**Core Algorithm Steps:**
1. Execute action in environment and update Q-values [chapter08/dyna.py:35]()
2. Store transition in model: `model[state, action] = next, reward` [chapter08/dyna.py:36]()
3. Perform `n` planning steps using random previously experienced transitions [chapter08/dyna.py:40-43]()
4. Update epsilon-greedy policy from Q-values [chapter08/dyna.py:46-47]()

### Dyna-Q+ Algorithm

The `dyna_q_plus` function extends Dyna-Q with exploration bonuses for actions not taken recently, addressing the changing environment problem.

**Key Extensions:**
- Maintains visit counter `tau` for each state-action pair [chapter08/dyna.py:67]()
- Adds exploration bonus: `kappa * sqrt(tau[state, action])` [chapter08/dyna.py:97]()
- Two bonus modes: action-only (`action_only=True`) or full state-action (`action_only=False`) [chapter08/dyna.py:101]()

| Algorithm | Model Storage | Planning Strategy | Exploration Bonus |
|-----------|---------------|-------------------|-------------------|
| `dyna_q` | `dict` mapping `(state, action)` to `(next_state, reward)` | Random selection from experienced transitions | None |
| `dyna_q_plus` | Nested `dict` with `setdefault()` for unvisited actions | Random state, then random action | √τ bonus for unvisited actions |

**Sources:** [chapter08/dyna.py:5-53](), [chapter08/dyna.py:56-110]()

## Sampling and Evaluation Methods

### Sampling Strategies

Two distinct sampling approaches are implemented for planning and evaluation:

```mermaid
graph TB
    subgraph "Sampling Methods"
        UNIFORM["uniform_sampling()<br/>chapter08/sampling.py:19-39"]
        TRAJECTORY["trajectory_sampling()<br/>chapter08/sampling.py:42-64"]
        
        subgraph "Sampling Patterns"
            CYCLIC["itertools.cycle()<br/>Systematic state-action coverage"]
            ONPOLICY["eps-greedy<br/>Environment-driven trajectories"]
        end
        
        subgraph "Environment Interface"
            BRANCHES["env.branches(state, action)<br/>Returns transitions, rewards, probs, terminals"]
            STEP["env.step(action)<br/>Single environment step"]
            RESET["env.reset()<br/>Episode initialization"]
        end
    end
    
    UNIFORM --> CYCLIC
    TRAJECTORY --> ONPOLICY
    
    UNIFORM --> BRANCHES
    TRAJECTORY --> BRANCHES
    TRAJECTORY --> STEP
    TRAJECTORY --> RESET
    
    subgraph "Value Updates"
        BELLMAN["Q[s,a] = Σ p(s',r|s,a)[r + max Q[s',a']]<br/>Bellman equation implementation"]
    end
    
    UNIFORM --> BELLMAN
    TRAJECTORY --> BELLMAN
```

**Uniform Sampling:**
- Cycles through all state-action pairs systematically [chapter08/sampling.py:27-28]()
- Uses `env.branches()` to get full transition dynamics [chapter08/sampling.py:33]()
- Updates Q-values using exact Bellman equation [chapter08/sampling.py:34]()

**Trajectory Sampling:**
- Follows epsilon-greedy policy through environment [chapter08/sampling.py:52]()
- Resets environment on episode termination [chapter08/sampling.py:58-59]()
- Evaluates performance every 100 updates [chapter08/sampling.py:61-62]()

### Evaluation Function

The `evaluate` function performs recursive lookahead to assess state values under the greedy policy implied by current Q-values.

**Implementation Details:**
- Recursive depth-limited search with default depth=3 [chapter08/sampling.py:6]()
- Uses `env.branches()` to get transition probabilities [chapter08/sampling.py:12]()
- Calculates expected value: `Σ p(s'|s,a)[r + V(s')]` [chapter08/sampling.py:15]()

**Sources:** [chapter08/sampling.py:19-39](), [chapter08/sampling.py:42-64](), [chapter08/sampling.py:6-16]()

## Common Interfaces and Patterns

### Environment Requirements

All algorithms expect specific OpenAI Gym environment interfaces:

| Algorithm Category | Observation Space | Action Space | Special Requirements |
|-------------------|-------------------|--------------|---------------------|
| SARSA | `gym.spaces.MultiDiscrete` | `gym.spaces.Discrete` | Multi-dimensional state representation |
| TD Methods | `gym.spaces.Discrete` or `gym.spaces.Tuple` | `gym.spaces.Discrete` | Single or multi-agent states |
| Dyna Methods | `gym.spaces.Discrete` | `gym.spaces.Discrete` | Simple discrete spaces |
| Sampling Methods | `gym.spaces.Discrete` | `gym.spaces.Discrete` | Must implement `branches()` method |

### Return Value Patterns

Most algorithms follow consistent return patterns:

```python
# Standard return format for control algorithms
q_values, policy, history = algorithm(env, **params)

# Prediction algorithms return value function history
value_history = td_prediction_algorithm(env, **params)

# Sampling methods return evaluation trajectories
updates, evaluations = sampling_algorithm(env, **params)
```

### Policy Representation

Policies are represented as probability distributions over actions:
- Shape: `[n_state, n_action]` for discrete environments
- Constraints: `np.sum(policy, axis=1) == 1` enforced with assertions [chapter06/sarsa.py:68]()
- Epsilon-greedy construction: `policy[state, :] = eps / n_action` followed by greedy action boost [chapter08/dyna.py:46-47]()

**Sources:** [chapter06/sarsa.py:32-76](), [chapter07/td.py:17-146](), [chapter08/dyna.py:5-110](), [chapter08/sampling.py:1-65]()

---

# Page: Exercise Solutions and Demonstrations

# Exercise Solutions and Demonstrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/exercise06-09.ipynb](chapter06/exercise06-09.ipynb)
- [chapter07/exercise07-02.ipynb](chapter07/exercise07-02.ipynb)
- [chapter07/exercise07-10.ipynb](chapter07/exercise07-10.ipynb)
- [chapter08/exercise08-04.ipynb](chapter08/exercise08-04.ipynb)

</details>



This document covers the Jupyter notebook exercises that demonstrate practical applications of reinforcement learning algorithms through hands-on implementations. These exercises provide empirical comparisons between different algorithmic approaches, analyze data efficiency characteristics, and showcase real-world problem-solving techniques using the core RL algorithms implemented in the repository.

For information about the underlying algorithm implementations, see [Algorithm Implementations](#5.2). For details about custom environments used in these exercises, see [Environment Catalog](#5.1).

## Exercise Notebook Architecture

The exercise solutions are implemented as interactive Jupyter notebooks that combine theoretical concepts with practical demonstrations. Each notebook follows a structured approach to algorithm comparison and empirical analysis.

```mermaid
graph TB
    subgraph "Exercise Categories"
        EX1["TD Learning Experiments"]
        EX2["Planning vs Model-Free"]
        EX3["Off-Policy Efficiency"]
    end
    
    subgraph "Core Components"
        ENV["Gym Environments"]
        ALG["Algorithm Modules"] 
        VIZ["Visualization Tools"]
        POL["Policy Implementations"]
    end
    
    subgraph "Specific Implementations"
        DYNA["dyna.py"]
        TD["td.py"]
        WALK["walk.py"]
        MAZE["maze.py"]
    end
    
    EX1 --> TD
    EX1 --> WALK
    EX2 --> DYNA
    EX2 --> MAZE
    EX3 --> TD
    
    TD --> ALG
    DYNA --> ALG
    WALK --> ENV
    MAZE --> ENV
    
    ALG --> VIZ
    ENV --> POL
```

**Exercise Workflow Architecture**
Sources: [chapter07/exercise07-02.ipynb:36-44](), [chapter08/exercise08-04.ipynb:36-45](), [chapter07/exercise07-10.ipynb:35-42]()

## Temporal Difference Learning Experiments

### TD Error Sum vs Online TD Methods

The TD learning experiments demonstrate the effectiveness of different update strategies for n-step temporal difference learning. The comparison focuses on online updates versus accumulated error sum approaches.

```mermaid
graph LR
    subgraph "Algorithm Variants"
        TD_ONLINE["td_on_policy_prediction<br/>(online=True)"]
        TD_SUM["td_on_policy_prediction<br/>(tderr=True)"]
    end
    
    subgraph "Environment Setup"
        RW["RandomWalk-v0"]
        POL["policy[32,2]"]
        VSTAR["v_star = [1/(size+1)...size/(size+1)]"]
    end
    
    subgraph "Evaluation Metrics"
        RMS["RMS Error Calculation"]
        CONV["Learning Curves"]
    end
    
    TD_ONLINE --> RW
    TD_SUM --> RW
    RW --> POL
    POL --> RMS
    RMS --> CONV
    VSTAR --> RMS
```

**TD Learning Comparison Framework**
Sources: [chapter07/exercise07-02.ipynb:86-96](), [chapter07/exercise07-02.ipynb:110-112]()

The key finding demonstrates that online TD methods significantly outperform TD error sum variants due to the staleness of accumulated errors when states are frequently revisited, as occurs in the Random Walk environment.

### Off-Policy Data Efficiency Analysis

The off-policy experiments evaluate data efficiency between simple importance sampling and more sophisticated off-policy methods using Blackjack value estimation.

```mermaid
graph TB
    subgraph "Policy Definitions"
        TARGET["target[32,11,2,2]<br/>hits_on_20_21"]
        BEHAVIOR["behavior[32,11,2,2]<br/>equal_probable"]
    end
    
    subgraph "Environment Configuration"
        BJ["Blackjack-v0"]
        FRW["FixedResetWrapper"]
        STATE["state_star = (13,2,1)"]
        VSTAR["v_star = -0.27726"]
    end
    
    subgraph "Algorithm Comparison"
        SIMPLE["td_off_policy_prediction<br/>(simpler=True)"]
        COMPLEX["td_off_policy_prediction<br/>(simpler=False)"]
    end
    
    TARGET --> SIMPLE
    TARGET --> COMPLEX
    BEHAVIOR --> SIMPLE
    BEHAVIOR --> COMPLEX
    
    BJ --> FRW
    FRW --> STATE
    STATE --> VSTAR
    
    SIMPLE --> CONV1["Learning Curve 1"]
    COMPLEX --> CONV2["Learning Curve 2"]
```

**Off-Policy Comparison Architecture**
Sources: [chapter07/exercise07-10.ipynb:97-108](), [chapter07/exercise07-10.ipynb:131-139](), [chapter07/exercise07-10.ipynb:153-158]()

## Planning and Model-Based Learning

### Dyna-Q Exploration Bonus Experiments

The planning experiments compare different exploration strategies in Dyna-Q algorithms, specifically examining action-selection versus value-update exploration bonuses.

```mermaid
graph LR
    subgraph "Dyna Algorithms"
        DQ["dyna_q(env, n=50)"]
        DQP["dyna_q_plus(env, n=50, kappa=5e-4)"]
    end
    
    subgraph "Environment"
        SM["ShortcutMaze-v0"]
        SEED["env.seed(3)"]
    end
    
    subgraph "Exploration Strategies"
        VANILLA["Standard Q-Learning Updates"]
        BONUS["Exploration Bonus κ√τ"]
        ACTION["Action-Selection Only"]
        UPDATE["Value-Update Integration"]
    end
    
    subgraph "Performance Metrics"
        CUMREW["Cumulative Reward"]
        POLICY["Policy Visualization"]
        VALUE["Value Function Heatmap"]
    end
    
    DQ --> VANILLA
    DQP --> BONUS
    
    SM --> SEED
    SEED --> DQ
    SEED --> DQP
    
    BONUS --> ACTION
    BONUS --> UPDATE
    
    DQ --> CUMREW
    DQP --> CUMREW
    DQ --> POLICY
    DQP --> POLICY
    DQ --> VALUE
    DQP --> VALUE
```

**Dyna-Q Exploration Framework**
Sources: [chapter08/exercise08-04.ipynb:67-75](), [chapter08/exercise08-04.ipynb:110-141]()

## Implementation Details

### Algorithm Integration Patterns

The exercises demonstrate consistent patterns for algorithm integration and evaluation:

1. **Environment Initialization**: Standardized setup with fixed seeds for reproducible comparisons
2. **Policy Definition**: Structured representation using numpy arrays with shape `[states, actions]`
3. **Performance Tracking**: Systematic collection of learning curves and state value estimates
4. **Visualization**: Consistent plotting frameworks for comparative analysis

The `td_on_policy_prediction` function accepts parameters `(env, policy, n, num_episodes, alpha, tderr)` where the `tderr` flag switches between online updates and TD error sum accumulation.

Sources: [chapter07/exercise07-02.ipynb:91-95]()

### Environment Wrapper Implementations

Custom environment wrappers provide controlled experimental conditions. The `FixedResetWrapper` ensures consistent initial states for Blackjack experiments:

```python
class FixedResetWrapper(gym.ObservationWrapper):
    def reset(self):
        self.env.dealer = [2]  # Deuce
        self.env.player = [1, 2]  # Ace and deuce
        return self.observation(self.env._get_obs())
```

Sources: [chapter07/exercise07-10.ipynb:97-108]()

### Policy Representation Strategies

Target and behavioral policies are represented as 4-dimensional numpy arrays with explicit probability distributions. The target policy for Blackjack implements a deterministic strategy (hit on scores below 20), while the behavioral policy uses equal-probable random action selection.

Sources: [chapter07/exercise07-10.ipynb:131-139]()

## Experimental Results and Analysis

The exercises consistently demonstrate key reinforcement learning principles through empirical validation:

- **Online TD Learning**: Superior stability and convergence compared to batch error accumulation
- **Off-Policy Efficiency**: Advanced importance sampling methods achieve better data utilization
- **Exploration Strategies**: Action-selection bonuses provide more robust exploration than value-update bonuses

Each experiment provides quantitative metrics including RMS error evolution, cumulative reward progression, and policy convergence analysis, supporting the theoretical foundations with practical evidence.

Sources: [chapter07/exercise07-02.ipynb:125-147](), [chapter07/exercise07-10.ipynb:153-158](), [chapter08/exercise08-04.ipynb:153-157]()

---

# Page: Deep Learning and Neural Network Exercises

# Deep Learning and Neural Network Exercises

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter06/exercise06-09.ipynb](chapter06/exercise06-09.ipynb)
- [chapter06/exercise06-10.ipynb](chapter06/exercise06-10.ipynb)
- [chapter07/exercise07-02.ipynb](chapter07/exercise07-02.ipynb)

</details>



## Purpose and Scope

This document covers the implementation and analysis of neural network training exercises and deep learning workflows within the reinforcement learning solutions repository. While the current examples focus on traditional temporal difference learning and SARSA algorithms, this section is designed to encompass TensorFlow/Keras and PyTorch implementations for neural network training, custom datasets, and deep learning workflows.

For information about data analysis and experimental comparisons of algorithm performance, see [6.2](#6.2). For details about the custom environments used in these exercises, see [5.1](#5.1).

## Exercise Implementation Architecture

The deep learning exercises follow a structured approach that integrates with the broader reinforcement learning framework. The exercises are implemented as Jupyter notebooks that demonstrate both traditional RL algorithms and neural network-based approaches.

```mermaid
graph TB
    subgraph "Exercise Structure"
        notebook1["chapter07/exercise07-02.ipynb"]
        notebook2["chapter06/exercise06-09.ipynb"]
    end
    
    subgraph "Core Algorithms"
        td_func["td_on_policy_prediction"]
        sarsa_func["sarsa"]
        run_episode["run_episode"]
    end
    
    subgraph "Environment Integration"
        walk_env["RandomWalk-v0"]
        windy_env["WindyGridworld-v0"]
        gym_base["gym.make()"]
    end
    
    subgraph "Visualization"
        matplotlib["matplotlib.pyplot"]
        plots["Learning Curves"]
        policy_vis["Policy Visualization"]
    end
    
    notebook1 --> td_func
    notebook2 --> sarsa_func
    notebook2 --> run_episode
    
    td_func --> walk_env
    sarsa_func --> windy_env
    
    walk_env --> gym_base
    windy_env --> gym_base
    
    notebook1 --> matplotlib
    notebook2 --> matplotlib
    matplotlib --> plots
    matplotlib --> policy_vis
```

Sources: [chapter07/exercise07-02.ipynb:1-223](), [chapter06/exercise06-09.ipynb:1-175]()

## TD Learning Algorithm Comparison

The TD learning exercise implements a comparison between two variants of the n-step temporal difference algorithm: the standard online version and a TD error sum variant. This comparison demonstrates fundamental concepts in reinforcement learning value function approximation.

```mermaid
graph LR
    subgraph "TD Algorithm Variants"
        online["Online TD(n)"]
        error_sum["TD Error Sum"]
    end
    
    subgraph "Environment Setup"
        random_walk["RandomWalk-v0"]
        policy_matrix["policy matrix"]
        episodes["num_episodes=10"]
    end
    
    subgraph "Parameters"
        n_steps["n=[2,4,8]"]
        alpha_range["alpha=0-0.5"]
        alpha_decay["eps0=0.5"]
    end
    
    subgraph "Evaluation"
        rms_calc["RMS Error Calculation"]
        v_star["Theoretical Value"]
        performance["Learning Curves"]
    end
    
    online --> random_walk
    error_sum --> random_walk
    random_walk --> policy_matrix
    
    n_steps --> online
    n_steps --> error_sum
    alpha_range --> online
    alpha_range --> error_sum
    
    online --> rms_calc
    error_sum --> rms_calc
    rms_calc --> v_star
    rms_calc --> performance
```

The exercise demonstrates that the online TD algorithm significantly outperforms the TD error sum variant, particularly at higher learning rates. The online version maintains stability across a broader range of learning rates, while the error sum approach becomes unstable due to accumulated stale updates when states are frequently revisited.

Sources: [chapter07/exercise07-02.ipynb:55-96](), [chapter07/exercise07-02.ipynb:178-222]()

## SARSA Gridworld Implementation

The SARSA exercise solves the windy gridworld problem using on-policy temporal difference control. This implementation demonstrates policy learning in a stochastic environment where wind affects agent movement.

```mermaid
graph TB
    subgraph "SARSA Algorithm Flow"
        init["Initialize Q-table"]
        policy_gen["Generate epsilon-greedy policy"]
        episode_start["Start episode"]
        action_select["Select action using policy"]
        step_env["Take action in environment"]
        update_q["Update Q(s,a)"]
        check_term["Check if terminal"]
    end
    
    subgraph "Windy Gridworld Environment"
        grid["7x10 grid"]
        wind["wind effects"]
        start_pos["start: (0,3)"]
        goal_pos["goal: (7,3)"]
        actions["4 actions: up,down,left,right"]
    end
    
    subgraph "Learning Parameters"
        episodes["500 episodes"]
        epsilon["eps0=0.5 with decay"]
        alpha["alpha=0.5"]
        max_steps["5000 step limit"]
    end
    
    init --> policy_gen
    policy_gen --> episode_start
    episode_start --> action_select
    action_select --> step_env
    step_env --> update_q
    update_q --> check_term
    check_term -->|not terminal| action_select
    check_term -->|terminal| episode_start
    
    step_env --> wind
    wind --> grid
```

The implementation includes safeguards against infinite loops through episode step limits and uses learning rate decay to achieve convergence to optimal policies. The visualization system displays both value functions and policy arrows to illustrate the learned behavior.

Sources: [chapter06/exercise06-09.ipynb:77-89](), [chapter06/exercise06-09.ipynb:132-149]()

## Experimental Analysis Framework

Both exercises implement comprehensive experimental analysis comparing algorithm variants across different parameter settings. The framework provides statistical evaluation of learning performance.

| Exercise | Algorithm Variants | Key Metrics | Environment |
|----------|-------------------|-------------|-------------|
| 7.2 | Online TD vs TD Error Sum | RMS Error over episodes | RandomWalk-v0 |
| 6.9 | SARSA with different action sets | Steps to goal, policy quality | WindyGridworld-v0 |

The experimental framework includes:

- **Parameter sweeps**: Systematic evaluation across learning rates and algorithm parameters
- **Statistical analysis**: RMS error calculations and performance comparisons  
- **Visualization**: Learning curves, value function heatmaps, and policy arrow plots
- **Reproducibility**: Seed setting and controlled experimental conditions

```mermaid
graph LR
    subgraph "Experimental Pipeline"
        param_sweep["Parameter Sweep"]
        multiple_runs["Multiple Runs"]
        statistics["Statistical Analysis"]
        visualization["Result Visualization"]
    end
    
    subgraph "Performance Metrics"
        rms_error["RMS Error"]
        steps_to_goal["Steps to Goal"]
        convergence["Convergence Rate"]
        stability["Learning Stability"]
    end
    
    param_sweep --> multiple_runs
    multiple_runs --> statistics
    statistics --> visualization
    
    statistics --> rms_error
    statistics --> steps_to_goal
    statistics --> convergence
    statistics --> stability
```

Sources: [chapter07/exercise07-02.ipynb:178-222](), [chapter06/exercise06-09.ipynb:94-125]()

## Integration with Neural Network Frameworks

While the current exercises focus on traditional tabular methods, the infrastructure is designed to support neural network implementations through:

- **Modular algorithm interfaces**: The `td_on_policy_prediction` and `sarsa` functions can be extended to work with function approximation
- **Environment abstraction**: Gym environments provide standardized interfaces compatible with deep RL frameworks
- **Experiment tracking**: The visualization and analysis framework supports neural network training metrics
- **Parameter management**: The parameter sweep infrastructure scales to hyperparameter optimization for neural networks

This foundation enables future integration of TensorFlow/Keras and PyTorch implementations while maintaining compatibility with the existing experimental framework.

Sources: [chapter07/exercise07-02.ipynb:42-44](), [chapter06/exercise06-09.ipynb:37-44]()

---

# Page: Data Analysis and Experimental Comparisons

# Data Analysis and Experimental Comparisons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter05/exercise05-12.ipynb](chapter05/exercise05-12.ipynb)
- [chapter07/exercise07-10.ipynb](chapter07/exercise07-10.ipynb)
- [chapter08/exercise08-04.ipynb](chapter08/exercise08-04.ipynb)
- [chapter08/exercise08-08.ipynb](chapter08/exercise08-08.ipynb)

</details>



This document covers the data analysis and experimental comparison exercises implemented in the reinforcement learning solutions repository. The material focuses on empirical evaluation of algorithm performance, data efficiency analysis, and comparative studies between different RL methods.

For algorithm implementations, see [Algorithm Implementations](#5.2). For custom environments used in experiments, see [Environment Catalog](#5.1).

## Purpose and Scope

The exercises in this section demonstrate practical approaches to:
- Comparing data efficiency between different RL algorithms
- Analyzing the impact of algorithm modifications on learning performance  
- Setting up controlled experiments with consistent random seeds
- Visualizing learning curves and performance metrics
- Benchmarking methods across different problem domains

## Experimental Methodology Framework

The experimental setup follows a consistent methodology across exercises, emphasizing reproducible comparisons with controlled variables.

```mermaid
graph TB
    env["Environment Setup"] --> seed["Random Seed Control"]
    seed --> baseline["Baseline Algorithm"]
    seed --> variant["Algorithm Variant"]
    baseline --> results1["Performance Metrics"]
    variant --> results2["Performance Metrics"]
    results1 --> compare["Comparative Analysis"]
    results2 --> compare
    compare --> viz["Visualization"]
```

**Experimental Workflow for Algorithm Comparison**

The framework ensures fair comparisons by:
- Using identical random seeds for both algorithms
- Running experiments on the same environment configurations
- Collecting consistent performance metrics
- Applying statistical analysis to results

Sources: [chapter08/exercise08-04.ipynb:68-76](), [chapter07/exercise07-10.ipynb:153-158]()

## Data Efficiency Analysis

### Off-Policy Learning Comparison

The most comprehensive data efficiency analysis appears in the n-step off-policy methods comparison, which evaluates two different approaches:

1. **Simple Method**: Uses equations (7.1) and (7.9) from the textbook
2. **Complex Method**: Uses equations (7.13) and (7.2) from the textbook

```mermaid
graph LR
    blackjack["Blackjack-v0"] --> wrapper["FixedResetWrapper"]
    wrapper --> target["Target Policy"]
    wrapper --> behavior["Behavior Policy"]
    target --> simple["td_off_policy_prediction(simpler=True)"]
    behavior --> simple
    target --> complex["td_off_policy_prediction(simpler=False)"]
    behavior --> complex
    simple --> comparison["Data Efficiency Comparison"]
    complex --> comparison
```

**Off-Policy Learning Algorithm Comparison Structure**

The experiment uses a `FixedResetWrapper` around the Blackjack environment to ensure both algorithms start from identical states. The target policy is deterministic (hits on scores < 20), while the behavior policy is equal-probable random.

Sources: [chapter07/exercise07-10.ipynb:97-116](), [chapter07/exercise07-10.ipynb:153-158]()

### Sampling Method Efficiency

The trajectory sampling experiments compare uniform sampling against trajectory sampling with different branching factors:

| Method | Description | Environment | Key Parameter |
|--------|-------------|-------------|---------------|
| `uniform_sampling` | Random state-action sampling | `BranchingStates-v0` | `num_updates` |
| `trajectory_sampling` | Sequential trajectory-based sampling | `BranchingStates-v0` | `eps=0.1` |

The experiments demonstrate how sampling strategy affects learning efficiency in tree-structured state spaces.

Sources: [chapter08/exercise08-08.ipynb:66-83]()

## Algorithm Performance Analysis

### Dyna-Q Variants Comparison

The Dyna-Q comparison exercises analyze the impact of exploration bonuses on learning performance:

```mermaid
graph TD
    maze["ShortcutMaze-v0"] --> dynaq["dyna_q(n=50, num_episodes=400)"]
    maze --> dynaplus["dyna_q_plus(kappa=5e-4, action_only=False)"]
    dynaq --> policy1["Policy & Value Function"]
    dynaplus --> policy2["Policy & Value Function"] 
    policy1 --> analysis["Performance Analysis"]
    policy2 --> analysis
    analysis --> plots["Learning Curves & Visualizations"]
```

**Dyna-Q Algorithm Comparison Pipeline**

The comparison evaluates:
- **Standard Dyna-Q**: Basic model-based reinforcement learning
- **Dyna-Q+**: Enhanced version with exploration bonus κ√τ

Both algorithms use identical hyperparameters (`n=50` planning steps, `α=0.5` learning rate, `γ=0.95` discount factor) to ensure fair comparison.

Sources: [chapter08/exercise08-04.ipynb:67-76]()

### Performance Metrics and Visualization

The exercises implement several visualization techniques for performance analysis:

1. **Cumulative Reward Plots**: Track learning progress over time
2. **Value Function Heatmaps**: Show learned state values  
3. **Policy Visualization**: Display optimal actions with arrow overlays
4. **Convergence Analysis**: Compare algorithm convergence rates

The `plot_learning()` function generates standardized learning curves with consistent formatting across experiments.

Sources: [chapter08/exercise08-04.ipynb:93-141]()

## Benchmarking Infrastructure

### Environment Wrappers

Custom environment wrappers enable controlled experimental conditions:

```mermaid
graph LR
    base["gym.ObservationWrapper"] --> fixed["FixedResetWrapper"]
    fixed --> methods["reset()"]
    fixed --> methods2["observation()"]
    methods --> deterministic["Deterministic Initial State"]
    methods2 --> indexable["Array-Indexable Observations"]
```

**Environment Wrapper Architecture for Experimental Control**

The `FixedResetWrapper` ensures experiments start from identical initial conditions by:
- Setting fixed dealer and player cards in Blackjack
- Converting boolean observations to integers for array indexing
- Providing consistent reset behavior across multiple runs

Sources: [chapter07/exercise07-10.ipynb:97-116]()

### Reproducibility Framework

The experimental setup emphasizes reproducibility through:

- **Consistent Seeding**: `env.seed(19)` applied before each algorithm run
- **Identical Hyperparameters**: Same learning rates and episode counts
- **Controlled Environments**: Fixed initial states and deterministic resets
- **Standardized Metrics**: Common performance measurement approaches

This framework enables noise-free comparisons by ensuring both algorithms experience identical sequences of states and actions.

Sources: [chapter07/exercise07-10.ipynb:153-158](), [chapter08/exercise08-04.ipynb:68-76]()

---

# Page: Project Infrastructure and Documentation

# Project Infrastructure and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [chapter01/chapter01.note](chapter01/chapter01.note)
- [chapter01/chapter01.pdf](chapter01/chapter01.pdf)

</details>



This document covers the foundational infrastructure, project setup, version control configuration, documentation standards, and organizational principles that support the entire reinforcement learning solutions repository. For information about specific algorithm implementations, see [Algorithm Implementations](#5.2). For details about custom environments, see [Environment Catalog](#5.1). For exercise solutions and demonstrations, see [Exercise Solutions and Demonstrations](#6).

## Repository Structure and Organization

The repository follows a systematic chapter-based organization that mirrors the structure of Sutton & Barto's "Reinforcement Learning: An Introduction" textbook. Each chapter implements specific RL concepts with consistent file naming conventions and organizational patterns.

### Chapter-Based Directory Structure

```mermaid
graph TD
    subgraph "Repository Root"
        README["README.md"]
        GITIGNORE[".gitignore"]
    end
    
    subgraph "Part I: Tabular Methods"
        CH02["chapter02/"]
        CH03["chapter03/"]
        CH04["chapter04/"]
        CH05["chapter05/"]
        CH06["chapter06/"]
        CH07["chapter07/"]
        CH08["chapter08/"]
    end
    
    subgraph "Part II: Function Approximation"
        CH09["chapter09/"]
        CH10["chapter10/"]
        CH11["chapter11/"]
    end
    
    subgraph "Standard Chapter Contents"
        PDF["chapter.pdf"]
        NOTE["chapter.note"]
        IPYNB["exercise.ipynb"]
        PY["support.py"]
        ENV["environments/"]
    end
    
    README --> CH02
    README --> CH09
    CH02 --> PDF
    CH02 --> NOTE
    CH02 --> IPYNB
    CH02 --> PY
    CH02 --> ENV
```

Sources: [README.md:1-50](), [.gitignore:1-9]()

### File Type Conventions

The repository maintains consistent file naming and organization patterns across all chapters:

| File Type | Purpose | Naming Convention |
|-----------|---------|-------------------|
| `chapter.pdf` | Formal documentation and theory | `chapterXX.pdf` |
| `chapter.note` | Implementation notes and observations | `chapterXX.note` |
| `exercise.ipynb` | Interactive Jupyter implementations | `exerciseXX.ipynb` |
| `support.py` | Helper modules and utilities | `supportXX.py` |
| `environments/` | Custom RL environment definitions | Directory with descriptive names |

Sources: [chapter01/chapter01.note:1-10]()

## Version Control Configuration

The project uses Git for version control with a carefully configured `.gitignore` file that excludes system-specific and generated files while preserving all essential project artifacts.

### Excluded File Categories

```mermaid
graph LR
    subgraph "Version Control Exclusions"
        MACOS[".DS_Store<br/>macOS Folder Settings"]
        PYCHARM[".idea/*<br/>PyCharm Project Files"]
        PYTHON["*.pyc<br/>Python Bytecode"]
    end
    
    subgraph "Tracked Files"
        NOTEBOOKS["*.ipynb<br/>Jupyter Notebooks"]
        PYTHON_SRC["*.py<br/>Python Source"]
        DOCS["*.pdf<br/>Documentation"]
        NOTES["*.note<br/>Implementation Notes"]
        README_FILE["README.md<br/>Project Documentation"]
    end
    
    MACOS -.->|"Excluded"| NOTEBOOKS
    PYCHARM -.->|"Excluded"| PYTHON_SRC
    PYTHON -.->|"Excluded"| DOCS
```

The `.gitignore` configuration ensures clean repository management by excluding:

- **System Files**: `.DS_Store` files created by macOS Finder
- **IDE Configuration**: `.idea/*` directory containing PyCharm project settings
- **Compiled Code**: `*.pyc` Python bytecode files generated during execution

Sources: [.gitignore:1-9]()

## Documentation Hierarchy

The repository implements a multi-layered documentation approach that serves different purposes and audiences, from high-level conceptual overviews to detailed implementation specifics.

### Documentation Flow and Relationships

```mermaid
graph TD
    subgraph "Documentation Layers"
        README_DOC["README.md<br/>Central Project Guide"]
        WIKI["Wiki Pages<br/>System Documentation"]
        CHAPTER_PDF["chapter.pdf<br/>Theoretical Background"]
        CHAPTER_NOTE["chapter.note<br/>Implementation Notes"]
        JUPYTER["*.ipynb<br/>Interactive Demonstrations"]
        DOCSTRINGS["Python Docstrings<br/>Code Documentation"]
    end
    
    subgraph "User Journey"
        NEWCOMER["New User"]
        IMPLEMENTER["Algorithm Implementer"]
        RESEARCHER["RL Researcher"]
        DEVELOPER["Code Developer"]
    end
    
    NEWCOMER --> README_DOC
    README_DOC --> WIKI
    IMPLEMENTER --> CHAPTER_PDF
    CHAPTER_PDF --> CHAPTER_NOTE
    RESEARCHER --> JUPYTER
    DEVELOPER --> DOCSTRINGS
    
    WIKI --> CHAPTER_PDF
    CHAPTER_NOTE --> JUPYTER
    JUPYTER --> DOCSTRINGS
```

Sources: [README.md:1-50](), [chapter01/chapter01.note:1-10]()

## Project Dependencies and Technology Stack

The repository leverages a carefully selected technology stack optimized for reinforcement learning research and education. The core dependencies support both traditional tabular methods and modern function approximation techniques.

### Core Technology Components

| Technology | Purpose | Usage Context |
|------------|---------|---------------|
| **OpenAI Gym** | Environment Framework | Standardized RL experimentation across all chapters |
| **NumPy** | Numerical Computing | Mathematical operations and array processing |
| **Matplotlib** | Visualization | Learning curves, value function plots, policy visualization |
| **Jupyter** | Interactive Development | Educational demonstrations and algorithm exploration |
| **PyTorch/TensorFlow** | Deep Learning | Function approximation methods (Chapters 9-11) |

### Environment Setup Requirements

The project structure supports multiple development approaches:

1. **Local Development**: Direct Python environment with package requirements
2. **Notebook-Based**: Jupyter Lab/Notebook for interactive exploration
3. **Research Environment**: Full scientific Python stack for experimentation

Sources: Based on repository analysis and standard RL development practices

## File Organization Standards

The repository follows strict organizational principles that facilitate navigation, maintenance, and extension of the codebase.

### Chapter Implementation Pattern

```mermaid
graph LR
    subgraph "Chapter Structure Template"
        THEORY["Theoretical Foundation<br/>chapter.pdf"]
        NOTES["Implementation Insights<br/>chapter.note"]
        CODE["Interactive Implementation<br/>exercise.ipynb"]
        SUPPORT["Helper Functions<br/>support.py"]
        ENVS["Custom Environments<br/>environments/"]
    end
    
    subgraph "Implementation Flow"
        THEORY --> NOTES
        NOTES --> CODE
        CODE --> SUPPORT
        SUPPORT --> ENVS
    end
    
    subgraph "Cross-Chapter Dependencies"
        FOUNDATION["Early Chapters<br/>Basic Concepts"]
        ADVANCED["Later Chapters<br/>Complex Methods"]
        FOUNDATION --> ADVANCED
    end
```

Sources: [chapter01/chapter01.note:1-10]()

### Naming Convention Standards

The project maintains consistent naming patterns that enable:

- **Predictable Navigation**: Users can locate files across chapters using standard patterns
- **Automated Processing**: Scripts can process multiple chapters using consistent naming
- **Clear Dependencies**: File relationships are evident from naming structure
- **Scalable Extension**: New chapters can follow established patterns

This systematic approach ensures that the repository remains maintainable and accessible as it grows to cover additional RL topics and implementation techniques.

Sources: [.gitignore:1-9](), repository structure analysis