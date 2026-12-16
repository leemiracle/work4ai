# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Awesome Reinforcement Learning Library repository serves as a centralized discovery hub for the reinforcement learning community, providing a curated catalog of over 100 RL libraries and accelerated environments. This document covers the overall architecture and organization of the repository's catalog system.

For detailed information about the RL libraries section, see [RL Libraries Catalog](#2). For information about accelerated environments, see [Accelerated Environments Catalog](#3). For technical implementation details of the catalog system, see [Catalog Architecture and Design](#4).

## Repository Architecture

The repository implements a single-file catalog system that integrates static documentation with dynamic external metadata to create a comprehensive resource discovery platform.

```mermaid
graph TB
    subgraph "Repository Structure"
        README["README.md<br/>Single Catalog File"]
    end
    
    subgraph "Catalog Sections"
        LibrarySection["RL Library Section<br/>Lines 7-149"]
        EnvironmentSection["RL Accelerated Environment<br/>Lines 153-166"]
        TOC["Table of Contents<br/>Lines 3-5"]
    end
    
    subgraph "External Integrations"
        GitHubAPI["GitHub API<br/>Badges & Metadata"]
        ArXivRepo["arXiv Repository<br/>Academic Papers"]
        ExternalRepos["External RL Repositories<br/>100+ Libraries & Environments"]
    end
    
    README --> TOC
    README --> LibrarySection
    README --> EnvironmentSection
    
    LibrarySection --> GitHubAPI
    EnvironmentSection --> GitHubAPI
    EnvironmentSection --> ArXivRepo
    
    LibrarySection --> ExternalRepos
    EnvironmentSection --> ExternalRepos
```

Sources: [README.md:1-167]()

## Catalog Structure and Organization

The repository organizes RL resources into two primary catalogs, each with distinct classification schemes and metadata systems.

### RL Libraries Classification System

```mermaid
graph LR
    subgraph "Library Table Structure"
        StarColumn["Star Column<br/>GitHub Stars Badge"]
        UpdateColumn["Last Update Column<br/>GitHub Last Commit Badge"]
        NameColumn["Name Column<br/>Repository Links"]
        BackendColumn["Backend Column<br/>Framework Classification"]
    end
    
    subgraph "Backend Framework Categories"
        PyTorch["pytorch<br/>Most Popular"]
        TensorFlow2["tensorflow-2.x<br/>Modern TF"]
        TensorFlow1["tesorflow-1.x<br/>Legacy TF"]
        JAX["jax<br/>High Performance"]
        Others["keras, paddle, chainer<br/>Specialized Frameworks"]
    end
    
    BackendColumn --> PyTorch
    BackendColumn --> TensorFlow2
    BackendColumn --> TensorFlow1
    BackendColumn --> JAX
    BackendColumn --> Others
    
    StarColumn -.-> "img.shields.io/github/stars"
    UpdateColumn -.-> "img.shields.io/github/last-commit"
```

Sources: [README.md:9-10](), [README.md:11-149]()

### Accelerated Environments Classification System

```mermaid
graph LR
    subgraph "Environment Table Structure"
        EnvStarColumn["Star Column<br/>GitHub Stars Badge"]
        ArXivColumn["arXiv Column<br/>Academic Paper Links"]
        EnvUpdateColumn["Last Update Column<br/>GitHub Last Commit Badge"]
        EnvNameColumn["Name Column<br/>Repository Links"]
        AccelerateColumn["Accelerate Type Column<br/>Performance Classification"]
        PropertyColumn["Property Column<br/>Domain Classification"]
    end
    
    subgraph "Acceleration Types"
        GPU["gpu<br/>CUDA Acceleration"]
        CPP["cpp<br/>Native C++ Performance"]
        JIT["jit+xla<br/>Just-in-Time Compilation"]
        Subproc["subproc<br/>Subprocess Vectorization"]
    end
    
    subgraph "Domain Properties"
        Atari["Atari<br/>Classic Game Environments"]
        Robot["robot<br/>Robotics Simulation"]
        MultiAgent["multiagent<br/>Multi-Agent Systems"]
        Physics["physics lightweight simulation<br/>Physics Engines"]
        Combinatorial["Game / Combinatorial<br/>Optimization Problems"]
    end
    
    AccelerateColumn --> GPU
    AccelerateColumn --> CPP
    AccelerateColumn --> JIT
    AccelerateColumn --> Subproc
    
    PropertyColumn --> Atari
    PropertyColumn --> Robot
    PropertyColumn --> MultiAgent
    PropertyColumn --> Physics
    PropertyColumn --> Combinatorial
```

Sources: [README.md:155-156](), [README.md:158-166]()

## Metadata Integration System

The catalog employs a hybrid static-dynamic architecture where static markdown tables integrate live metadata from external services.

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant README as "README.md Static File"
    participant GitHub as "GitHub Shields API"
    participant ArXiv as "arXiv Badge Service"
    
    User->>README: "Load catalog page"
    
    par GitHub Metadata Integration
        README->>GitHub: "img.shields.io/github/stars/{owner}/{repo}"
        GitHub-->>README: "Dynamic star count badge"
        README->>GitHub: "img.shields.io/github/last-commit/{owner}/{repo}"
        GitHub-->>README: "Dynamic last commit badge"
    end
    
    par Academic Paper Integration
        README->>ArXiv: "img.shields.io/badge/arXiv-{paper_id}"
        ArXiv-->>README: "Static arXiv paper badge"
    end
    
    README-->>User: "Rendered catalog with live metadata"
    
    User->>README: "Click repository link"
    README->>GitHub: "Navigate to external repository"
```

Sources: [README.md:11](), [README.md:158]()

## Resource Discovery and Navigation Flow

The catalog serves as a discovery hub that connects users to the broader RL ecosystem through structured navigation patterns.

```mermaid
graph TB
    subgraph "User Entry Points"
        TOCNav["Table of Contents Navigation<br/>Lines 3-5"]
        DirectBrowse["Direct Section Browsing<br/>Sequential Reading"]
    end
    
    subgraph "Discovery Mechanisms"
        LibraryTable["Library Comparison Table<br/>100+ RL Libraries"]
        EnvironmentTable["Environment Comparison Table<br/>Accelerated Environments"]
        MetadataFilter["Metadata-Based Filtering<br/>Stars, Updates, Backends"]
    end
    
    subgraph "External Navigation"
        RepoLinks["Repository Links<br/>GitHub.com Navigation"]
        PaperLinks["arXiv Paper Links<br/>Academic Context"]
        BadgeLinks["Badge Click-through<br/>GitHub Repository Pages"]
    end
    
    TOCNav --> LibraryTable
    TOCNav --> EnvironmentTable
    DirectBrowse --> LibraryTable
    DirectBrowse --> EnvironmentTable
    
    LibraryTable --> MetadataFilter
    EnvironmentTable --> MetadataFilter
    
    LibraryTable --> RepoLinks
    EnvironmentTable --> RepoLinks
    EnvironmentTable --> PaperLinks
    
    MetadataFilter --> BadgeLinks
```

Sources: [README.md:3-5](), [README.md:7](), [README.md:153]()

The repository functions as a sophisticated information architecture system that bridges the gap between researchers seeking RL resources and the distributed ecosystem of external repositories. Through its structured metadata and classification systems, it enables efficient discovery and comparison of RL tools across multiple dimensions including technical backend, performance characteristics, and application domains.

---

# Page: RL Libraries Catalog

# RL Libraries Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the RL Libraries Catalog system, which comprises the primary content of the repository's `README.md` file. The catalog serves as a comprehensive directory of reinforcement learning libraries, organized in a structured table format with integrated metadata from GitHub and categorized by backend deep learning frameworks.

For information about accelerated environments, see [Accelerated Environments Catalog](#3). For details about the overall catalog architecture and external integrations, see [Catalog Architecture and Design](#4).

## Catalog Structure and Organization

The RL Libraries Catalog is implemented as a single markdown table spanning [README.md:9-149](), containing over 140 curated reinforcement learning libraries. The table structure provides four key metadata dimensions for each library entry.

### Table Schema and Metadata Fields

```mermaid
graph TB
    subgraph "Table Structure (README.md:9-149)"
        TableHeader["Table Header Row (line 9)"]
        StarColumn["Star Column"]
        UpdateColumn["Last Update Column"]
        NameColumn["Name Column"]
        BackendColumn["Backend Column"]
    end
    
    subgraph "GitHub Integration"
        StarBadge["GitHub Stars Badge"]
        CommitBadge["GitHub Last Commit Badge"]
        RepoLink["Repository Link"]
    end
    
    subgraph "Library Metadata"
        LibraryName["Library Name"]
        BackendFramework["Backend Framework"]
        PopularityMetric["Popularity Metric"]
        MaintenanceStatus["Maintenance Status"]
    end
    
    TableHeader --> StarColumn
    TableHeader --> UpdateColumn
    TableHeader --> NameColumn
    TableHeader --> BackendColumn
    
    StarColumn --> StarBadge
    UpdateColumn --> CommitBadge
    NameColumn --> RepoLink
    NameColumn --> LibraryName
    BackendColumn --> BackendFramework
    
    StarBadge --> PopularityMetric
    CommitBadge --> MaintenanceStatus
```

**Catalog Table Schema Analysis**

The table implementation uses the following structure for each library entry:

| Field | Implementation | Purpose |
|-------|----------------|---------|
| **Star** | `[![GitHub stars](https://img.shields.io/github/stars/{org}/{repo})]({repo_url}/stargazers)` | Dynamic popularity indicator |
| **Last Update** | `![GitHub last commit](https://img.shields.io/github/last-commit/{org}/{repo}?label=last%20update)` | Active maintenance indicator |
| **Name** | `[{library_name}]({repo_url})` | Library identification and navigation |
| **Backend** | `{framework_list}` | Technology stack classification |

Sources: [README.md:9-149]()

### Dynamic Metadata Integration System

The catalog implements a hybrid static-dynamic system where library metadata is automatically updated through GitHub's badge service integration.

```mermaid
sequenceDiagram
    participant Reader as "Catalog Reader"
    participant README as "README.md"
    participant GitHubBadges as "GitHub Badge Service"
    participant GitHubAPI as "GitHub Repository"
    
    Reader->>README: "Load catalog page"
    README->>GitHubBadges: "Request star count badge"
    README->>GitHubBadges: "Request last commit badge"
    
    par Badge Rendering
        GitHubBadges->>GitHubAPI: "Fetch repository stars"
        GitHubAPI-->>GitHubBadges: "Return star count"
        GitHubBadges-->>README: "Render star badge"
    and
        GitHubBadges->>GitHubAPI: "Fetch last commit date"
        GitHubAPI-->>GitHubBadges: "Return commit timestamp"
        GitHubBadges-->>README: "Render commit badge"
    end
    
    README-->>Reader: "Display updated catalog"
```

**Badge URL Pattern Analysis**

Each library entry follows consistent URL patterns for metadata integration:

- **Star Badge**: `https://img.shields.io/github/stars/{owner}/{repo}`
- **Commit Badge**: `https://img.shields.io/github/last-commit/{owner}/{repo}?label=last%20update`
- **Repository Link**: Direct GitHub repository URL for navigation

Sources: [README.md:11-149]()

## Backend Framework Taxonomy

The catalog organizes libraries by their underlying deep learning framework backends, providing a clear technology stack classification system.

### Framework Distribution Analysis

```mermaid
graph TD
    subgraph "Primary Backends"
        PyTorch["PyTorch<br/>~60+ libraries"]
        TensorFlow2["TensorFlow 2.x<br/>~20+ libraries"]
        TensorFlow1["TensorFlow 1.x<br/>~15+ libraries"]
        JAX["JAX<br/>~12+ libraries"]
    end
    
    subgraph "Specialized Backends"
        Keras["Keras<br/>~2 libraries"]
        Chainer["Chainer<br/>~2 libraries"]
        Paddle["PaddlePaddle<br/>~2 libraries"]
        Other["Other Frameworks<br/>nnabla, mindspore, theano"]
    end
    
    subgraph "Multi-Backend Libraries"
        MultiPT["PyTorch + TensorFlow"]
        MultiJAX["JAX + PyTorch"]
        MultiOther["Other Combinations"]
    end
    
    PyTorch --> MultiPT
    TensorFlow2 --> MultiPT
    JAX --> MultiJAX
    PyTorch --> MultiJAX
```

**Backend Framework Categories**

| Framework Category | Libraries | Characteristics |
|-------------------|-----------|-----------------|
| **pytorch** | 60+ entries | Dominant framework, active development |
| **tensorflow-2.x** | 20+ entries | Modern TensorFlow, eager execution |
| **tensorflow-1.x** | 15+ entries | Legacy TensorFlow, graph-based |
| **jax** | 12+ entries | High-performance computing, functional |
| **keras** | 2 entries | High-level API, user-friendly |
| **chainer** | 2 entries | Dynamic neural networks |
| **paddle** | 2 entries | Chinese deep learning framework |

Sources: [README.md:11-149]()

### Multi-Backend Library Support

Several libraries support multiple backend frameworks, indicating framework interoperability:

```mermaid
graph LR
    subgraph "Multi-Backend Examples"
        RayRLLib["ray-rllib<br/>(pytorch, tensorflow-2.x)"]
        OpenSpiel["open_spiel<br/>(pytorch, tensorflow-2.x)"]
        Acme["acme<br/>(jax, tensorflow-2.x)"]
        Reverb["reverb<br/>(jax, tensorflow-2.x)"]
        PARL["PARL<br/>(paddle, pytorch)"]
    end
    
    subgraph "Backend Flexibility"
        UserChoice["User Framework Choice"]
        AlgorithmPortability["Algorithm Portability"]
        EcosystemIntegration["Ecosystem Integration"]
    end
    
    RayRLLib --> UserChoice
    OpenSpiel --> AlgorithmPortability
    Acme --> EcosystemIntegration
```

Sources: [README.md:11](), [README.md:20](), [README.md:24](), [README.md:49](), [README.md:27]()

## Notable Library Categories and Specializations

The catalog includes libraries spanning various RL specializations and use cases, from general-purpose frameworks to domain-specific implementations.

### Major General-Purpose Libraries

```mermaid
graph TB
    subgraph "Enterprise/Industry Libraries"
        RayRLLib["ray-rllib<br/>Distributed RL Platform"]
        StableBaselines3["stable-baselines3<br/>Reliable Implementations"]
        TensorForce["tensorforce<br/>Modular Architecture"]
    end
    
    subgraph "Research-Focused Libraries"
        Acme["acme<br/>DeepMind Research"]
        Dopamine["dopamine<br/>Google Research"]
        SpinningUp["spinningup<br/>OpenAI Educational"]
    end
    
    subgraph "Specialized Domain Libraries"
        OpenSpiel["open_spiel<br/>Multi-Agent Games"]
        RLCard["rlcard<br/>Card Games"]
        DouZero["DouZero<br/>DouDizhu Game"]
    end
    
    subgraph "Framework Integration"
        PyTorchBased["PyTorch-Based<br/>~60+ libraries"]
        TensorFlowBased["TensorFlow-Based<br/>~35+ libraries"]
        JAXBased["JAX-Based<br/>~12+ libraries"]
    end
    
    RayRLLib --> PyTorchBased
    StableBaselines3 --> PyTorchBased
    Acme --> JAXBased
    Dopamine --> TensorFlowBased
```

**Library Classification by Organizational Source**

| Organization Type | Notable Libraries | Characteristics |
|------------------|-------------------|-----------------|
| **DeepMind** | acme, dopamine, trfl, open_spiel, reverb, rlax | Research-grade, cutting-edge algorithms |
| **Facebook/Meta** | ReAgent, rl, mbrl-lib, torchbeast, salina | Production-ready, PyTorch ecosystem |
| **Google** | dopamine, brax, deluca, batch_rl, seed_rl | TensorFlow/JAX integration, scalability |
| **OpenAI** | baselines, spinningup | Educational focus, foundational implementations |

Sources: [README.md:11-149]()

### Specialized Use Case Libraries

The catalog includes libraries targeting specific RL application domains:

```mermaid
graph TD
    subgraph "Game-Specific Libraries"
        DouZero["DouZero<br/>DouDizhu Card Game"]
        RLCard["rlcard<br/>Card Game Suite"]
        HandyRL["HandyRL<br/>Hanabi Games"]
        OpenSpiel["open_spiel<br/>Multi-Agent Games"]
    end
    
    subgraph "Multi-Agent Specialized"
        EPyMARK["epymarl<br/>Multi-Agent RL"]
        MALib["malib<br/>Multi-Agent Library"]
        WarpDrive["WarpDrive<br/>GPU Multi-Agent"]
    end
    
    subgraph "Domain-Specific Applications"
        TMRL["tmrl<br/>TrackMania Racing"]
        GodotRL["godot_rl_agents<br/>Game Engine Integration"]
        SafeRL["safeRL<br/>Safe Reinforcement Learning"]
    end
    
    subgraph "Research Methodology"
        CleanRL["cleanrl<br/>Single-File Implementations"]
        URLBenchmark["url_benchmark<br/>Unsupervised RL"]
        POMDPBaselines["pomdp-baselines<br/>Partial Observability"]
    end
```

Sources: [README.md:22](), [README.md:33](), [README.md:78](), [README.md:20](), [README.md:76](), [README.md:70](), [README.md:85](), [README.md:66](), [README.md:118](), [README.md:31](), [README.md:75](), [README.md:88]()

## Library Selection and Curation Criteria

The catalog demonstrates systematic curation based on multiple quality indicators and community adoption metrics.

### Quality Assessment Framework

```mermaid
graph TB
    subgraph "Inclusion Criteria"
        GitHubStars["GitHub Star Count<br/>Community Adoption"]
        RecentActivity["Recent Commits<br/>Active Maintenance"]
        BackendSupport["Framework Support<br/>Technology Integration"]
        Documentation["Documentation Quality<br/>Usability"]
    end
    
    subgraph "Diversity Dimensions"
        OrganizationalDiversity["Organizational Sources<br/>Academia, Industry, Individual"]
        TechnicalDiversity["Technical Approaches<br/>Model-Free, Model-Based, Multi-Agent"]
        FrameworkDiversity["Backend Diversity<br/>PyTorch, TensorFlow, JAX, Others"]
    end
    
    subgraph "Maintenance Indicators"
        ActiveCommits["Recent Commit Activity"]
        IssueResponsiveness["Issue Management"]
        CommunityEngagement["Community Contributions"]
    end
    
    GitHubStars --> ActiveCommits
    RecentActivity --> IssueResponsiveness
    BackendSupport --> FrameworkDiversity
```

**Star Count Distribution Analysis**

The catalog includes libraries with varying popularity levels, from experimental research projects to widely-adopted production libraries:

| Star Range | Library Examples | Characteristics |
|------------|------------------|-----------------|
| **10K+ stars** | ray, stable-baselines3, dopamine | Mature, production-ready |
| **1K-10K stars** | tianshou, cleanrl, tensorforce | Community favorites |
| **100-1K stars** | rlkit, pfrl, mushroom-rl | Specialized, research-focused |
| **<100 stars** | Various research projects | Experimental, cutting-edge |

Sources: [README.md:11-149]()

---

# Page: Backend Frameworks

# Backend Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive analysis of the deep learning backend frameworks utilized by reinforcement learning libraries cataloged in the repository. It examines the distribution, characteristics, and integration patterns of frameworks including PyTorch, TensorFlow, JAX, and specialized backends within the RL ecosystem.

For information about specific RL library implementations, see [Notable RL Libraries](#2.2). For broader catalog architecture details, see [Catalog Architecture and Design](#4).

## Framework Distribution Overview

The RL library catalog reveals a clear ecosystem preference hierarchy among deep learning backends. PyTorch dominates the landscape, followed by TensorFlow variants and emerging high-performance frameworks like JAX.

**Backend Framework Distribution in RL Libraries**

```mermaid
pie title "Backend Framework Distribution"
    "PyTorch" : 65
    "TensorFlow 2.x" : 20
    "TensorFlow 1.x" : 18
    "JAX" : 12
    "Multi-Backend" : 8
    "Specialized" : 7
```

The distribution demonstrates PyTorch's significant adoption in the RL community, accounting for approximately 43% of all backend implementations, while TensorFlow variants collectively represent about 25% of the ecosystem.

Sources: [README.md:9-149]()

## Backend Framework Categorization

The catalog organizes backend frameworks into distinct categories based on their computational paradigms and performance characteristics.

```mermaid
graph TB
    subgraph "Modern Backends"
        PyTorch["pytorch<br/>Dynamic Computation"]
        TF2["tensorflow-2.x<br/>Eager Execution"]
        JAX["jax<br/>Functional Programming"]
    end
    
    subgraph "Legacy Backends"
        TF1["tesorflow-1.x<br/>Static Graphs"]
        Keras["keras<br/>High-level API"]
        Theano["theano<br/>Deprecated"]
    end
    
    subgraph "Specialized Backends"
        Paddle["paddle<br/>PaddlePaddle"]
        Chainer["chainer<br/>Dynamic Neural Networks"]
        NNabla["nnabla<br/>Sony Framework"]
        MindSpore["mindspore<br/>Huawei Framework"]
    end
    
    subgraph "Computational Backends"
        NumPy["numpy<br/>CPU-only"]
    end
```

Sources: [README.md:9-149]()

## Framework Implementation Analysis

### PyTorch Ecosystem Dominance

PyTorch represents the most prevalent backend framework in the RL catalog, with implementations spanning from academic research projects to production-ready libraries.

| Framework | Count | Notable Libraries |
|-----------|-------|-------------------|
| `pytorch` | 65+ | `stable-baselines3`, `tianshou`, `cleanrl`, `DI-engine` |
| `pytorch, tensorflow-2.x` | 5 | `ray-rllib`, `open_spiel`, `tonic` |
| `pytorch, paddle` | 1 | `PARL` |

**PyTorch-based Library Architecture Pattern**

```mermaid
graph LR
    subgraph "PyTorch Libraries"
        SB3["stable-baselines3<br/>Line 18"]
        Tianshou["tianshou<br/>Line 16"]
        CleanRL["cleanrl<br/>Line 31"]
        DIEngine["DI-engine<br/>Line 30"]
    end
    
    subgraph "PyTorch Core"
        TorchTensor["torch.Tensor"]
        TorchNN["torch.nn"]
        TorchOptim["torch.optim"]
    end
    
    SB3 --> TorchTensor
    Tianshou --> TorchNN
    CleanRL --> TorchOptim
    DIEngine --> TorchTensor
```

Sources: [README.md:18](), [README.md:16](), [README.md:31](), [README.md:30]()

### TensorFlow Ecosystem Variants

The TensorFlow ecosystem shows a clear migration pattern from version 1.x to 2.x, with legacy libraries maintaining backward compatibility while newer projects adopt modern APIs.

**TensorFlow Version Distribution**

| Version | Count | Migration Status |
|---------|-------|------------------|
| `tensorflow-2.x` | 15+ | Active Development |
| `tesorflow-1.x` | 12+ | Legacy Support |
| `tensorflow-2.x, tesorflow-1.x` | 4 | Dual Support |

```mermaid
graph TB
    subgraph "TensorFlow 2.x Libraries"
        Dopamine["dopamine<br/>Line 13"]
        TensorForce["tensorforce<br/>Line 23"]
        Agents["agents<br/>Line 29"]
        Garage["garage<br/>Line 36"]
    end
    
    subgraph "TensorFlow 1.x Libraries"
        Baselines["baselines<br/>Line 12"]
        SpinningUp["spinningup<br/>Line 14"]
        Coach["coach<br/>Line 32"]
    end
    
    subgraph "Dual Support"
        TRFL["trfl<br/>Line 26"]
        DualSupport["Multi-version<br/>Compatibility"]
    end
    
    Dopamine --> TF2Core["tf.keras<br/>tf.function"]
    Baselines --> TF1Core["tf.Session<br/>tf.placeholder"]
    TRFL --> DualSupport
```

Sources: [README.md:13](), [README.md:23](), [README.md:29](), [README.md:12](), [README.md:14](), [README.md:26]()

### JAX High-Performance Computing

JAX represents the emerging high-performance computing paradigm in RL, emphasizing functional programming and XLA compilation for optimal throughput.

**JAX-based RL Libraries**

```mermaid
graph TD
    subgraph "JAX Pure Implementations"
        RLax["rlax<br/>Line 41"]
        JAXrl["jaxrl<br/>Line 59"]
        SBX["sbx<br/>Line 107"]
        RLJax["rljax<br/>Line 111"]
    end
    
    subgraph "JAX Multi-Backend"
        Acme["acme<br/>jax, tensorflow-2.x<br/>Line 24"]
        Reverb["reverb<br/>jax, tensorflow-2.x<br/>Line 49"]
        RLBerry["rlberry<br/>jax, pytorch<br/>Line 98"]
    end
    
    subgraph "JAX Core Features"
        JIT["jax.jit<br/>Compilation"]
        VMAP["jax.vmap<br/>Vectorization"]
        XLA["XLA<br/>Optimization"]
    end
    
    RLax --> JIT
    JAXrl --> VMAP
    SBX --> XLA
    Acme --> JIT
```

Sources: [README.md:41](), [README.md:59](), [README.md:107](), [README.md:24](), [README.md:49]()

## Multi-Backend Architecture Patterns

Several libraries implement multi-backend architectures to maximize compatibility and leverage framework-specific optimizations.

### Hybrid Backend Implementations

```mermaid
graph LR
    subgraph "Multi-Backend Libraries"
        RayRLLib["ray-rllib<br/>pytorch, tensorflow-2.x<br/>Line 11"]
        OpenSpiel["open_spiel<br/>pytorch, tensorflow-2.x<br/>Line 20"]
        Tonic["tonic<br/>pytorch, tensorflow-2.x<br/>Line 68"]
    end
    
    subgraph "Backend Abstraction Layer"
        PyTorchAPI["PyTorch API"]
        TensorFlowAPI["TensorFlow 2.x API"]
        UnifiedInterface["Unified Interface"]
    end
    
    RayRLLib --> UnifiedInterface
    OpenSpiel --> UnifiedInterface
    Tonic --> UnifiedInterface
    
    UnifiedInterface --> PyTorchAPI
    UnifiedInterface --> TensorFlowAPI
```

Sources: [README.md:11](), [README.md:20](), [README.md:68]()

## Specialized and Regional Frameworks

The catalog includes libraries built on specialized or regionally-developed frameworks, indicating diverse computational requirements and geographic distribution of RL research.

### Regional Framework Adoption

| Framework | Origin | Library Count | Notable Implementation |
|-----------|--------|---------------|------------------------|
| `paddle` | Baidu (China) | 1 | `PARL` |
| `mindspore` | Huawei (China) | 1 | `reinforcement` |
| `nnabla` | Sony (Japan) | 1 | `nnabla-rl` |
| `chainer` | Preferred Networks (Japan) | 1 | `chainerrl` |

```mermaid
graph TB
    subgraph "Regional Frameworks"
        PARL["PARL<br/>paddle, pytorch<br/>Line 27"]
        Reinforcement["reinforcement<br/>mindspore<br/>Line 141"]
        NNablaRL["nnabla-rl<br/>nnabla<br/>Line 101"]
        ChainerRL["chainerrl<br/>chainer<br/>Line 38"]
    end
    
    subgraph "Geographic Distribution"
        China["China<br/>Baidu, Huawei"]
        Japan["Japan<br/>Sony, PFN"]
    end
    
    PARL --> China
    Reinforcement --> China
    NNablaRL --> Japan
    ChainerRL --> Japan
```

Sources: [README.md:27](), [README.md:141](), [README.md:101](), [README.md:38]()

## Framework Migration Trends

Analysis of the catalog reveals clear migration patterns from legacy frameworks toward modern, high-performance alternatives.

### Legacy to Modern Migration

```mermaid
graph LR
    subgraph "Legacy Era"
        TF1["TensorFlow 1.x<br/>Static Graphs"]
        Theano["Theano<br/>Deprecated"]
        Keras["Keras<br/>High-level"]
    end
    
    subgraph "Transition Era"
        TF2["TensorFlow 2.x<br/>Eager Execution"]
        PyTorchEarly["PyTorch<br/>Dynamic Graphs"]
    end
    
    subgraph "Modern Era"
        PyTorchMature["PyTorch<br/>Production Ready"]
        JAXEmerging["JAX<br/>High Performance"]
    end
    
    TF1 --> TF2
    Theano --> PyTorchEarly
    Keras --> TF2
    PyTorchEarly --> PyTorchMature
    TF2 --> JAXEmerging
    PyTorchMature --> JAXEmerging
```

**Framework Evolution Timeline**

| Era | Dominant Frameworks | Characteristics |
|-----|-------------------|-----------------|
| Legacy (2015-2018) | `tesorflow-1.x`, `theano` | Static computation graphs |
| Transition (2018-2020) | `pytorch`, `tensorflow-2.x` | Dynamic execution, eager mode |
| Modern (2020+) | `pytorch`, `jax` | Performance optimization, functional programming |

Sources: [README.md:9-149]()

## Performance and Optimization Considerations

Different backend frameworks offer distinct performance characteristics and optimization strategies relevant to RL workloads.

### Framework Performance Profiles

```mermaid
graph TD
    subgraph "Performance Characteristics"
        PyTorchPerf["PyTorch<br/>• Dynamic graphs<br/>• Debugging friendly<br/>• Research focused"]
        TF2Perf["TensorFlow 2.x<br/>• Graph optimization<br/>• Production ready<br/>• Mobile deployment"]
        JAXPerf["JAX<br/>• XLA compilation<br/>• Vectorization<br/>• Functional purity"]
    end
    
    subgraph "RL-Specific Optimizations"
        BatchRL["Batched Environments"]
        ParallelRL["Parallel Training"]
        GPUAccel["GPU Acceleration"]
    end
    
    PyTorchPerf --> BatchRL
    TF2Perf --> ParallelRL
    JAXPerf --> GPUAccel
```

Sources: [README.md:9-149]()

## Integration Patterns with RL Accelerated Environments

Backend frameworks must integrate effectively with accelerated RL environments to achieve optimal performance. The catalog demonstrates specific integration patterns between computation backends and environment acceleration.

### Backend-Environment Integration Matrix

```mermaid
graph LR
    subgraph "Backend Frameworks"
        PyTorchBackend["PyTorch Libraries"]
        JAXBackend["JAX Libraries"]
        TFBackend["TensorFlow Libraries"]
    end
    
    subgraph "Accelerated Environments"
        GPUEnv["GPU Environments<br/>Isaac-gym, Brax"]
        CPPEnv["C++ Environments<br/>EnvPool"]
        JITEnv["JIT Environments<br/>Jumanji"]
    end
    
    PyTorchBackend --> GPUEnv
    JAXBackend --> JITEnv
    JAXBackend --> GPUEnv
    TFBackend --> CPPEnv
```

Sources: [README.md:9-149](), [README.md:155-167]()

---

# Page: Notable RL Libraries

# Notable RL Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This section provides detailed coverage of the most significant reinforcement learning libraries featured in the catalog. It examines their technical characteristics, backend framework dependencies, and positioning within the RL ecosystem. For information about backend framework categorization patterns, see [Backend Frameworks](#2.1). For broader catalog architecture details, see [Catalog Architecture and Design](#4).

## Overview and Classification

The RL Libraries catalog contains over 140 libraries organized by popularity metrics and backend framework support. The libraries range from comprehensive frameworks like `ray-rllib` and `stable-baselines3` to specialized implementations targeting specific algorithms or research domains.

### Library Hierarchy by Prominence

```mermaid
graph TB
    subgraph "Tier 1: Comprehensive Frameworks"
        RayRllib["ray-rllib<br/>Multi-backend<br/>Industrial Scale"]
        SB3["stable-baselines3<br/>PyTorch<br/>Research Standard"]
        Acme["acme<br/>JAX/TensorFlow<br/>DeepMind"]
    end
    
    subgraph "Tier 2: Specialized Frameworks"
        Tianshou["tianshou<br/>PyTorch<br/>Research Focused"]
        Dopamine["dopamine<br/>TensorFlow<br/>Google Research"]
        CleanRL["cleanrl<br/>PyTorch<br/>Educational"]
    end
    
    subgraph "Tier 3: Domain-Specific Libraries"
        OpenSpiel["open_spiel<br/>Multi-Agent Games"]
        RLCard["rlcard<br/>Card Games"]
        MBRL["mbrl-lib<br/>Model-Based RL"]
    end
    
    subgraph "Legacy/Historical"
        Baselines["baselines<br/>TensorFlow 1.x<br/>OpenAI Legacy"]
        SpinningUp["spinningup<br/>Educational<br/>Multi-backend"]
    end
```

**Library Classification System Architecture**

```mermaid
graph LR
    subgraph "Classification Dimensions"
        Backend["Backend Framework<br/>pytorch, tensorflow-2.x, jax"]
        Popularity["GitHub Stars<br/>Community Adoption"]
        Maintenance["Last Commit<br/>Project Health"]
        Organization["Maintaining Organization<br/>openai, deepmind, facebook"]
    end
    
    subgraph "Library Metadata System"
        GitHubBadges["GitHub Star Badges<br/>Dynamic Popularity Tracking"]
        CommitBadges["Last Commit Badges<br/>Maintenance Status"]
        BackendTags["Backend Framework Tags<br/>Technology Stack"]
    end
    
    Backend --> BackendTags
    Popularity --> GitHubBadges
    Maintenance --> CommitBadges
```

Sources: [README.md:7-151]()

## Tier 1: Comprehensive Production Frameworks

### ray-rllib
The `ray-rllib` library represents the most comprehensive industrial-strength RL framework in the catalog. Positioned at the top of the table, it supports both `pytorch` and `tensorflow-2.x` backends and integrates with the Ray distributed computing framework.

### stable-baselines3  
The `stable-baselines3` library serves as the de facto standard for PyTorch-based RL research. It provides clean implementations of standard algorithms with extensive documentation and testing infrastructure.

### acme
DeepMind's `acme` framework targets high-performance research applications using `jax` and `tensorflow-2.x` backends. It emphasizes composable agent architectures and distributed training capabilities.

**Comprehensive Framework Architecture Pattern**

```mermaid
graph TB
    subgraph "ray-rllib System"
        RayCore["Ray Distributed Runtime"]
        RayRllib["ray-rllib<br/>Multi-Algorithm Support"]
        RayBackends["pytorch, tensorflow-2.x"]
    end
    
    subgraph "stable-baselines3 System"  
        SB3Core["stable-baselines3<br/>Algorithm Implementations"]
        SB3Backend["pytorch"]
        SB3Utils["Training Utilities<br/>Evaluation Framework"]
    end
    
    subgraph "acme System"
        AcmeCore["acme<br/>Agent Architecture"]
        AcmeBackends["jax, tensorflow-2.x"]
        AcmeDistributed["Distributed Training<br/>Components"]
    end
```

Sources: [README.md:11](), [README.md:18](), [README.md:24]()

## Backend Framework Distribution

The library catalog demonstrates clear clustering around specific backend frameworks, with PyTorch dominating the landscape.

### PyTorch Ecosystem Libraries
PyTorch-based libraries represent the largest segment, including:
- `stable-baselines3` - Production research framework
- `tianshou` - Research-focused implementation  
- `cleanrl` - Educational single-file implementations
- `rlkit` - Berkeley research framework
- `pytorch-a2c-ppo-acktr-gail` - Algorithm-specific implementations

### JAX Ecosystem Libraries
JAX-based libraries target high-performance computing scenarios:
- `acme` - DeepMind's research framework (also supports TensorFlow)
- `rlax` - JAX-native RL building blocks
- `jaxrl` - JAX-specific algorithm implementations
- `coax` - JAX-based RL framework

**Backend Framework Distribution Analysis**

```mermaid
pie title "Backend Framework Distribution"
    "PyTorch" : 45
    "TensorFlow 2.x" : 20
    "JAX" : 15
    "TensorFlow 1.x (Legacy)" : 12
    "Multi-Backend" : 8
```

Sources: [README.md:10-151]()

## Organizational Patterns and Maintenance Models

The library ecosystem reflects different organizational approaches to RL framework development and maintenance.

### Research Institution Libraries
Major research organizations maintain flagship RL libraries:
- **DeepMind**: `acme`, `rlax`, `trfl`, `reverb`, `open_spiel`
- **OpenAI**: `baselines`, `spinningup` (legacy maintenance)
- **Facebook Research**: Multiple specialized frameworks (`ReAgent`, `rl`, `mbrl-lib`, `torchbeast`)
- **Google Research**: `dopamine`, `batch_rl`, `seed_rl`

### Academic Institution Libraries  
Universities and research labs contribute specialized frameworks:
- **UC Berkeley**: `rlkit` - RAIL lab framework
- **Tsinghua University**: `tianshou` - Research-focused implementation
- **University of Alberta**: `rlgraph` - Multi-backend support

**Organizational Maintenance Pattern**

```mermaid
graph TB
    subgraph "Industry Research Labs"
        DeepMind["DeepMind<br/>acme, rlax, trfl"]
        FacebookAI["Facebook Research<br/>ReAgent, mbrl-lib, rl"]
        GoogleRes["Google Research<br/>dopamine, batch_rl"]
    end
    
    subgraph "Academic Institutions"
        Berkeley["UC Berkeley<br/>rlkit"]
        Tsinghua["Tsinghua<br/>tianshou"] 
        Individual["Individual Researchers<br/>cleanrl, pytorch-a2c-ppo-acktr-gail"]
    end
    
    subgraph "Open Source Community"
        Community["Community Maintained<br/>stable-baselines3"]
        Legacy["Legacy Projects<br/>baselines, spinningup"]
    end
```

Sources: [README.md:12](), [README.md:13](), [README.md:18](), [README.md:21](), [README.md:24]()

## Specialized Domain Libraries

Several libraries target specific RL application domains or algorithmic approaches.

### Multi-Agent RL Libraries
- `open_spiel` - Game-theoretic multi-agent environments
- `malib` - Multi-agent learning library  
- `epymarl` - PyTorch multi-agent RL framework

### Model-Based RL Libraries
- `mbrl-lib` - Facebook's model-based RL framework
- `mbrl-jax` - JAX-based model-based implementations

### Game-Specific Libraries
- `rlcard` - Card game environments and algorithms
- `DouZero` - Specialized for Dou Dizhu card game
- `HandyRL` - Self-play oriented game framework

**Domain Specialization Architecture**

```mermaid
graph LR
    subgraph "Multi-Agent Domain"
        OpenSpiel["open_spiel<br/>Game Theory"]
        Malib["malib<br/>MARL Algorithms"] 
        EPyMarl["epymarl<br/>PyTorch MARL"]
    end
    
    subgraph "Model-Based Domain"
        MBRLLib["mbrl-lib<br/>Facebook MBRL"]
        MBRLJax["mbrl-jax<br/>JAX MBRL"]
    end
    
    subgraph "Game Domain"
        RLCard["rlcard<br/>Card Games"]
        DouZero["DouZero<br/>Dou Dizhu"]
        HandyRL["HandyRL<br/>Self-Play"]
    end
```

Sources: [README.md:20](), [README.md:22](), [README.md:33](), [README.md:46](), [README.md:70](), [README.md:76](), [README.md:78]()

## Integration and Ecosystem Patterns

The notable libraries demonstrate different approaches to ecosystem integration and extensibility.

### Framework Integration Strategies
Libraries employ various strategies for backend framework integration:
- **Single Backend**: `stable-baselines3` (PyTorch only), `rlax` (JAX only)
- **Multi-Backend**: `ray-rllib` (PyTorch + TensorFlow), `acme` (JAX + TensorFlow)
- **Backend Agnostic**: Some libraries provide abstraction layers

### Utility and Infrastructure Libraries
Supporting libraries provide infrastructure capabilities:
- `reverb` - Experience replay system (DeepMind)
- `cpprb` - High-performance replay buffer
- `rlds` - Dataset management for offline RL

**Library Ecosystem Integration Pattern**

```mermaid
graph TB
    subgraph "Core Algorithm Libraries"
        CoreLibs["stable-baselines3<br/>ray-rllib<br/>acme"]
    end
    
    subgraph "Supporting Infrastructure"
        Reverb["reverb<br/>Experience Replay"]
        CPPRB["cpprb<br/>Replay Buffers"]
        RLDS["rlds<br/>Dataset Management"]
    end
    
    subgraph "Environment Integration"
        Gym["OpenAI Gym<br/>Standard Interface"]
        CustomEnvs["Custom Environment<br/>Implementations"]
    end
    
    CoreLibs --> Reverb
    CoreLibs --> CPPRB
    CoreLibs --> RLDS
    CoreLibs --> Gym
    Gym --> CustomEnvs
```

Sources: [README.md:49](), [README.md:95](), [README.md:116]()

---

# Page: Accelerated Environments Catalog

# Accelerated Environments Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the accelerated environments section of the awesome-reinforcement-learning-lib repository, which provides a curated catalog of high-performance reinforcement learning environments designed for scalable training. The catalog focuses specifically on environments that implement various acceleration mechanisms to enable faster simulation and training compared to standard environments.

For information about the broader catalog architecture and metadata systems, see [Catalog Architecture and Design](#4). For details about RL algorithm libraries, see [RL Libraries Catalog](#2).

## Catalog Overview

The accelerated environments catalog is implemented as a structured table within the main README.md file, beginning at line 153. Unlike standard RL environments, these environments are specifically selected and categorized based on their acceleration capabilities, ranging from CPU-based parallelization to GPU-accelerated physics simulation.

```mermaid
graph TD
    subgraph "Accelerated Environment Catalog Structure"
        CatalogTable["RL Accelerated Environment Table"]
        
        subgraph "Metadata Columns"
            StarBadge["GitHub Stars Badge"]
            ArXivLink["arXiv Paper Links"]
            LastUpdate["Last Update Badge"]
            EnvName["Environment Name"]
            AccelType["Accelerate Type"]
            Properties["Property Domain"]
        end
        
        subgraph "Acceleration Categories"
            SubProc["subproc"]
            CppImpl["cpp"]
            GpuAccel["gpu"] 
            JitXla["jit+xla"]
        end
        
        subgraph "Domain Categories"
            AtariDomain["Atari"]
            RobotDomain["robot"]
            MultiAgent["multiagent"]
            GridWorld["grid-world game"]
            Physics["physics simulation"]
            Combinatorial["Game / Combinatorial"]
        end
    end
    
    CatalogTable --> StarBadge
    CatalogTable --> ArXivLink
    CatalogTable --> LastUpdate
    CatalogTable --> EnvName
    CatalogTable --> AccelType
    CatalogTable --> Properties
    
    AccelType --> SubProc
    AccelType --> CppImpl
    AccelType --> GpuAccel
    AccelType --> JitXla
    
    Properties --> AtariDomain
    Properties --> RobotDomain
    Properties --> MultiAgent
    Properties --> GridWorld
    Properties --> Physics
    Properties --> Combinatorial
```

**Sources:** [README.md:153-167]()

## Table Structure and Metadata System

The accelerated environments table follows a consistent structure with six key metadata columns that provide comprehensive information for environment selection:

| Column | Purpose | Implementation |
|--------|---------|----------------|
| Star | Community adoption metric | GitHub stars badge with live count |
| arXiv | Academic paper reference | Direct link to research publication |
| Last Update | Maintenance indicator | GitHub last commit badge |
| Name | Environment identifier | Linked repository name |
| Accelerate Type | Performance mechanism | Categorized acceleration method |
| Property | Domain classification | Target application area |

```mermaid
graph LR
    subgraph "GitHub Integration"
        GitHubAPI["GitHub API"]
        StarsBadge["img.shields.io/github/stars"]
        CommitBadge["img.shields.io/github/last-commit"]
    end
    
    subgraph "Academic Integration"
        ArXivAPI["arXiv Repository"]
        ArXivBadge["img.shields.io/badge/arXiv"]
    end
    
    subgraph "Environment Entries"
        EnvPool["EnvPool"]
        Brax["Brax"]
        IsaacGym["Isaac-gym"]
        WarpDrive["WarpDrive"]
        Jumanji["jumanji"]
    end
    
    GitHubAPI --> StarsBadge
    GitHubAPI --> CommitBadge
    ArXivAPI --> ArXivBadge
    
    StarsBadge --> EnvPool
    CommitBadge --> EnvPool
    ArXivBadge --> EnvPool
    
    StarsBadge --> Brax
    CommitBadge --> Brax
    ArXivBadge --> Brax
    
    StarsBadge --> IsaacGym
    CommitBadge --> IsaacGym
    ArXivBadge --> IsaacGym
```

**Sources:** [README.md:155-167]()

## Acceleration Technologies

The catalog categorizes environments by four distinct acceleration mechanisms, each optimized for different performance characteristics and use cases:

### Subprocess Vectorization (`subproc`)
- **Representative:** `vec_env` from OpenAI Baselines
- **Mechanism:** CPU-based parallel environment execution
- **Implementation:** Multiple processes running environments simultaneously
- **Use Case:** General-purpose parallelization for any environment

### C++ Implementation (`cpp`)
- **Representatives:** `EnvPool`, `ELF`, `griddly`
- **Mechanism:** Native C++ implementation for computational efficiency
- **Performance:** Significant speedup over Python implementations
- **Examples:**
  - `EnvPool`: Supports Atari, Mujoco, and compilable environments
  - `ELF`: Game environments with MiniRTS
  - `griddly`: Grid-world game environments

### GPU Acceleration (`gpu`)
- **Representatives:** `Cule`, `Brax`, `Isaac-gym`, `WarpDrive`, `powderworld`
- **Mechanism:** Massively parallel GPU computation
- **Performance:** Highest throughput for compatible environments
- **Domain Focus:**
  - `Cule`: Atari games on GPU
  - `Brax`: Robotics simulation
  - `Isaac-gym`: Advanced robotics environments
  - `WarpDrive`: Multi-agent scenarios

### JIT + XLA Compilation (`jit+xla`)
- **Representative:** `jumanji`
- **Mechanism:** Just-in-time compilation with XLA optimization
- **Framework:** JAX-based implementation
- **Target:** Combinatorial and game environments

```mermaid
graph TB
    subgraph "Acceleration Performance Hierarchy"
        Python["Standard Python Environment<br/>Baseline Performance"]
        SubProc["subproc<br/>vec_env<br/>CPU Parallelization"]
        CppNative["cpp<br/>EnvPool, ELF, griddly<br/>Native Implementation"]
        GpuMassive["gpu<br/>Cule, Brax, Isaac-gym<br/>Massive Parallelization"]
        JitOptimized["jit+xla<br/>jumanji<br/>Runtime Optimization"]
    end
    
    Python --> SubProc
    SubProc --> CppNative
    CppNative --> GpuMassive
    CppNative --> JitOptimized
    
    Python -.->|"Performance Increase"| GpuMassive
```

**Sources:** [README.md:157-166]()

## Environment Domain Properties

The catalog organizes environments by their target application domains, enabling researchers to quickly identify environments suitable for their specific research focus:

### Gaming Environments
- **Atari:** `EnvPool`, `Cule` - Classic arcade game environments
- **Grid-world:** `griddly` - Grid-based game environments
- **Strategy Games:** `ELF` with MiniRTS support
- **Combinatorial Games:** `jumanji` - Discrete optimization problems

### Robotics and Physics
- **Robot Simulation:** `Brax`, `Isaac-gym` - Physics-based robotics
- **Lightweight Physics:** `powderworld` - Simplified physics simulation
- **Mujoco Integration:** `EnvPool` - Industry-standard physics engine

### Multi-Agent Systems
- **Distributed Learning:** `WarpDrive` - GPU-accelerated multi-agent environments
- **Scalable Agents:** Designed for large-scale multi-agent scenarios

### General Purpose
- **All Domains:** `vec_env` - Universal subprocess-based acceleration
- **Compilable Environments:** `EnvPool` - Broad environment compatibility

```mermaid
graph TD
    subgraph "Domain-Acceleration Matrix"
        subgraph "Gaming"
            AtariCpp["Atari + cpp<br/>EnvPool"]
            AtariGpu["Atari + gpu<br/>Cule"]
            GridCpp["Grid-world + cpp<br/>griddly"]
            CombiJit["Combinatorial + jit+xla<br/>jumanji"]
        end
        
        subgraph "Robotics"
            RobotGpu1["Robot + gpu<br/>Brax"]
            RobotGpu2["Robot + gpu<br/>Isaac-gym"]
            PhysicsGpu["Physics + gpu<br/>powderworld"]
        end
        
        subgraph "Multi-Agent"
            MultiGpu["Multiagent + gpu<br/>WarpDrive"]
        end
        
        subgraph "Universal"
            UniversalSub["All + subproc<br/>vec_env"]
        end
    end
```

**Sources:** [README.md:158-166]()

## Notable Environment Implementations

### High-Performance Leaders

**EnvPool** (`sail-sg/envpool`)
- **Acceleration:** C++ implementation
- **Domains:** Atari, Mujoco, compilable environments
- **Academic:** Published in arXiv:2206.10558
- **Key Feature:** Broad compatibility with existing environments

**Isaac-gym** (`NVIDIA-Omniverse/IsaacGymEnvs`)
- **Acceleration:** GPU-based physics simulation
- **Domain:** Advanced robotics environments
- **Academic:** Published in arXiv:2108.10470
- **Key Feature:** Industry-leading robotics simulation

**Brax** (`google/brax`)
- **Acceleration:** GPU-accelerated physics
- **Domain:** Robotics and continuous control
- **Academic:** Published in arXiv:2106.13281
- **Key Feature:** JAX-based differentiable physics

### Specialized Implementations

**WarpDrive** (`salesforce/warp-drive`)
- **Acceleration:** GPU parallelization
- **Domain:** Multi-agent reinforcement learning
- **Academic:** Published in arXiv:2108.13976
- **Key Feature:** Scalable multi-agent scenarios

**Jumanji** (`instadeepai/jumanji`)
- **Acceleration:** JIT compilation with XLA
- **Domain:** Combinatorial optimization and games
- **Key Feature:** JAX-native implementation for optimization problems

```mermaid
graph TB
    subgraph "Environment Ecosystem Integration"
        subgraph "Research Papers"
            EnvPoolPaper["arXiv:2206.10558<br/>EnvPool"]
            BraxPaper["arXiv:2106.13281<br/>Brax"]
            IsaacPaper["arXiv:2108.10470<br/>Isaac-gym"]
            WarpPaper["arXiv:2108.13976<br/>WarpDrive"]
        end
        
        subgraph "GitHub Repositories"
            EnvPoolRepo["sail-sg/envpool"]
            BraxRepo["google/brax"]
            IsaacRepo["NVIDIA-Omniverse/IsaacGymEnvs"]
            WarpRepo["salesforce/warp-drive"]
            JumanjiRepo["instadeepai/jumanji"]
        end
        
        subgraph "Frameworks"
            JAXFramework["JAX Ecosystem"]
            CppFramework["C++ Implementation"]
            CudaFramework["CUDA/GPU"]
        end
    end
    
    EnvPoolPaper --> EnvPoolRepo
    BraxPaper --> BraxRepo
    IsaacPaper --> IsaacRepo
    WarpPaper --> WarpRepo
    
    EnvPoolRepo --> CppFramework
    BraxRepo --> JAXFramework
    IsaacRepo --> CudaFramework
    WarpRepo --> CudaFramework
    JumanjiRepo --> JAXFramework
```

**Sources:** [README.md:158-166]()

## Integration with Broader RL Ecosystem

The accelerated environments catalog serves as a critical component in the performance optimization pipeline for reinforcement learning research. These environments are designed to work seamlessly with the RL libraries documented in the broader catalog, providing the computational foundation necessary for large-scale RL experimentation.

The catalog's structure enables researchers to make informed decisions about environment selection based on:
- **Performance Requirements:** Acceleration type matching computational resources
- **Domain Alignment:** Environment properties matching research focus
- **Maintenance Status:** Active development indicated by commit frequency
- **Academic Validation:** Research publications supporting environment design
- **Community Adoption:** GitHub stars indicating user acceptance

**Sources:** [README.md:153-167]()

---

# Page: Acceleration Technologies

# Acceleration Technologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the acceleration mechanisms used by reinforcement learning environments cataloged in the RL Accelerated Environment section. It explains the different types of acceleration technologies, their performance characteristics, and how they are classified within the catalog system.

For information about the broader environment catalog structure and domain classifications, see [Environment Domains](#3.2). For details about the catalog's metadata integration systems, see [Metadata Systems](#4.1).

## Overview

The catalog identifies four primary acceleration technologies used by RL environments to achieve high-performance parallel execution:

```mermaid
graph TD
    subgraph "Acceleration Technology Stack"
        SubProc[subproc<br/>"Subprocess Vectorization"]
        CPPImpl[cpp<br/>"C++ Implementation"]
        GPUAccel[gpu<br/>"GPU Acceleration"]
        JITCompile[jit+xla<br/>"JIT + XLA Compilation"]
    end
    
    subgraph "Performance Characteristics"
        CPUParallel["CPU-based Parallelism<br/>Process-level isolation"]
        NativePerf["Native Performance<br/>Memory efficiency"]
        MassiveParallel["Massive Parallelism<br/>Thousands of environments"]
        RuntimeOpt["Runtime Optimization<br/>Dynamic compilation"]
    end
    
    SubProc --> CPUParallel
    CPPImpl --> NativePerf
    GPUAccel --> MassiveParallel
    JITCompile --> RuntimeOpt
```

Sources: [README.md:153-167]()

## Subprocess Vectorization

The `subproc` acceleration type represents CPU-based parallelization through separate processes, providing environment isolation and multi-core utilization.

### vec_env Implementation

The foundational subprocess vectorization is implemented in OpenAI's baselines:

```mermaid
graph LR
    subgraph "vec_env Architecture"
        MainProcess["Main Process<br/>Policy execution"]
        SubProcess1["SubProcess 1<br/>Environment instance"]
        SubProcess2["SubProcess 2<br/>Environment instance"]
        SubProcessN["SubProcess N<br/>Environment instance"]
    end
    
    MainProcess --> SubProcess1
    MainProcess --> SubProcess2
    MainProcess --> SubProcessN
    
    subgraph "Implementation Files"
        VecEnvModule["baselines/common/vec_env"]
        SubprocImpl["subproc_vec_env.py"]
    end
```

**Key Characteristics:**
- Process-level isolation prevents environment interference
- Scales with available CPU cores
- Memory overhead per subprocess
- Standard approach for CPU-based acceleration

Sources: [README.md:157]()

## C++ Implementation

The `cpp` acceleration type leverages native C++ implementations for maximum single-threaded performance and memory efficiency.

### Major C++ Accelerated Environments

```mermaid
graph TB
    subgraph "C++ Accelerated Environments"
        EnvPool["EnvPool<br/>Atari, Mujoco, Compilable"]
        ELF["ELF<br/>Game in cpp, MiniRTS"]
        Griddly["griddly<br/>grid-world game"]
    end
    
    subgraph "Implementation Strategy"
        CPPCore["Native C++ Core<br/>Performance critical paths"]
        PythonAPI["Python API<br/>RL integration layer"]
        BatchProcessing["Batch Processing<br/>Vectorized operations"]
    end
    
    EnvPool --> CPPCore
    ELF --> CPPCore
    Griddly --> CPPCore
    
    CPPCore --> PythonAPI
    CPPCore --> BatchProcessing
```

**Performance Benefits:**
- Near-zero overhead environment stepping
- Efficient memory management
- Batch processing capabilities
- Python binding for seamless integration

**Notable Implementations:**
- **EnvPool**: Supports Atari and Mujoco with high throughput
- **ELF**: Game environments with native C++ game logic
- **Griddly**: Grid-world environments with customizable game rules

Sources: [README.md:158-159](), [README.md:164]()

## GPU Acceleration

The `gpu` acceleration type utilizes GPU compute for massive parallelism, enabling thousands of simultaneous environment instances.

### GPU Architecture Patterns

```mermaid
graph TD
    subgraph "GPU Accelerated Environments"
        Cule["Cule<br/>Atari on GPU"]
        Brax["Brax<br/>robot simulation"]
        IsaacGym["Isaac-gym<br/>robot simulation"]
        WarpDrive["WarpDrive<br/>multiagent"]
        PowderWorld["powderworld<br/>physics simulation"]
    end
    
    subgraph "GPU Compute Stack"
        CUDAKernels["CUDA Kernels<br/>Parallel execution"]
        PhysicsEngines["Physics Engines<br/>GPU-accelerated"]
        TensorOps["Tensor Operations<br/>JAX/PyTorch integration"]
    end
    
    subgraph "Scaling Characteristics"
        ThousandsEnvs["1000+ Environments<br/>Single GPU"]
        BatchInference["Batch Inference<br/>Policy evaluation"]
        MemoryBandwidth["Memory Bandwidth<br/>Critical bottleneck"]
    end
    
    Cule --> CUDAKernels
    Brax --> TensorOps
    IsaacGym --> PhysicsEngines
    WarpDrive --> CUDAKernels
    PowderWorld --> PhysicsEngines
    
    CUDAKernels --> ThousandsEnvs
    PhysicsEngines --> BatchInference
    TensorOps --> MemoryBandwidth
```

**Domain Specializations:**
- **Atari Games**: Cule provides GPU-native Atari environment execution
- **Robotics**: Brax and Isaac-gym offer physics-based robot simulation
- **Multi-agent**: WarpDrive enables large-scale multi-agent scenarios
- **Physics**: powderworld provides lightweight physics simulation

**Technical Advantages:**
- Massive parallel environment execution
- Tight integration with neural network training
- Reduced CPU-GPU data transfer overhead
- Scalable to large-scale experiments

Sources: [README.md:160-163](), [README.md:165]()

## JIT + XLA Compilation

The `jit+xla` acceleration type uses Just-In-Time compilation with XLA (Accelerated Linear Algebra) for runtime optimization.

### Jumanji Implementation

```mermaid
graph LR
    subgraph "JIT+XLA Pipeline"
        JAXCode["JAX Environment Code<br/>Pure functions"]
        JITCompiler["JIT Compiler<br/>Runtime optimization"]
        XLABackend["XLA Backend<br/>Optimized execution"]
        HardwareTarget["Hardware Target<br/>CPU/GPU/TPU"]
    end
    
    subgraph "Jumanji Environment"
        CombOpt["Combinatorial Problems<br/>TSP, Knapsack, etc."]
        GameEnvs["Game Environments<br/>Connect4, Snake, etc."]
        PureFunctions["Pure Functional Design<br/>Immutable state"]
    end
    
    JAXCode --> JITCompiler
    JITCompiler --> XLABackend
    XLABackend --> HardwareTarget
    
    CombOpt --> JAXCode
    GameEnvs --> JAXCode
    PureFunctions --> JAXCode
```

**Key Features:**
- **Runtime Optimization**: JIT compilation optimizes execution paths
- **Hardware Agnostic**: XLA targets CPU, GPU, and TPU backends
- **Functional Design**: Pure functions enable aggressive optimization
- **Combinatorial Focus**: Specialized for discrete optimization problems

**Performance Characteristics:**
- Initial compilation overhead
- Optimized steady-state performance
- Memory-efficient execution
- Automatic differentiation support

Sources: [README.md:166]()

## Catalog Integration Architecture

The acceleration technologies are integrated into the catalog's metadata system through structured classification:

```mermaid
graph TB
    subgraph "Catalog Table Structure"
        AccelTypeCol["Accelerate Type Column<br/>README.md:155"]
        PropertyCol["Property Column<br/>Domain classification"]
        GitHubMeta["GitHub Metadata<br/>Stars, commits"]
        ArXivLinks["arXiv Links<br/>Research papers"]
    end
    
    subgraph "Acceleration Classification System"
        SubprocTag["subproc"]
        CppTag["cpp"]
        GpuTag["gpu"]
        JitXlaTag["jit+xla"]
    end
    
    subgraph "Domain Properties"
        AtariDomain["Atari"]
        RobotDomain["robot"]
        MultiagentDomain["multiagent"]
        CombDomain["Game / Combinatorial"]
    end
    
    AccelTypeCol --> SubprocTag
    AccelTypeCol --> CppTag
    AccelTypeCol --> GpuTag
    AccelTypeCol --> JitXlaTag
    
    PropertyCol --> AtariDomain
    PropertyCol --> RobotDomain
    PropertyCol --> MultiagentDomain
    PropertyCol --> CombDomain
```

The catalog systematically tracks acceleration technologies alongside domain properties, enabling users to filter environments by both performance characteristics and application domains.

Sources: [README.md:155-167]()

## Selection Criteria

| Acceleration Type | Use Case | Performance Profile | Development Complexity |
|------------------|----------|-------------------|----------------------|
| `subproc` | General-purpose CPU scaling | Linear with cores | Low |
| `cpp` | Memory-constrained scenarios | High single-thread | Medium |
| `gpu` | Massive parallelism needed | Thousands of envs | High |
| `jit+xla` | Combinatorial optimization | Runtime-optimized | Medium |

The choice of acceleration technology depends on specific research requirements, available hardware, and performance constraints. The catalog provides sufficient metadata for researchers to make informed decisions based on their experimental needs.

Sources: [README.md:153-167]()

---

# Page: Environment Domains

# Environment Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers the application domains and problem areas addressed by the accelerated RL environments cataloged in the repository. It focuses on the different types of problems and environments that benefit from acceleration technologies, providing a taxonomy of domains and their characteristics. For information about the specific acceleration technologies used by these environments, see [Acceleration Technologies](#3.1).

## Domain Classification Overview

The accelerated environments in the catalog span multiple application domains, each with distinct characteristics and computational requirements. The following diagram illustrates the primary domain categories:

**Environment Domain Taxonomy**

```mermaid
graph TB
    subgraph "RL Environment Domains"
        AtariDomain["Atari Games"]
        RoboticsDomain["Robotics Simulation"]
        MultiAgentDomain["Multi-Agent Systems"]
        GridWorldDomain["Grid-World Games"]
        PhysicsDomain["Physics Simulation"]
        CombinatorialDomain["Combinatorial Optimization"]
        RTSDomain["Real-Time Strategy"]
        GeneralDomain["General Purpose"]
    end
    
    subgraph "Specific Environments"
        EnvPool["EnvPool"]
        Cule["Cule"]
        Brax["Brax"]
        IsaacGym["Isaac-gym"]
        WarpDrive["WarpDrive"]
        Griddly["griddly"]
        PowderWorld["powderworld"]
        Jumanji["jumanji"]
        ELF["ELF"]
        VecEnv["vec_env"]
    end
    
    AtariDomain --> EnvPool
    AtariDomain --> Cule
    RoboticsDomain --> Brax
    RoboticsDomain --> IsaacGym
    RoboticsDomain --> EnvPool
    MultiAgentDomain --> WarpDrive
    GridWorldDomain --> Griddly
    PhysicsDomain --> PowderWorld
    CombinatorialDomain --> Jumanji
    RTSDomain --> ELF
    GeneralDomain --> VecEnv
```

Sources: [README.md:155-167]()

## Domain-Specific Environment Mapping

The following diagram maps each domain to its corresponding environments and their primary characteristics:

**Environment-Domain Mapping with Properties**

```mermaid
graph LR
    subgraph "Atari Gaming Domain"
        AtariEnvs["Atari Environments"]
        EnvPoolAtari["EnvPool: Atari support"]
        CuleEnv["Cule: GPU Atari"]
    end
    
    subgraph "Robotics Domain"
        RoboticsEnvs["Robotics Environments"]
        BraxEnv["Brax: Continuous Control"]
        IsaacGymEnv["Isaac-gym: Robot Simulation"]
        EnvPoolMujoco["EnvPool: Mujoco support"]
    end
    
    subgraph "Multi-Agent Domain"
        MAEnvs["Multi-Agent Environments"]
        WarpDriveEnv["WarpDrive: GPU Multi-Agent"]
    end
    
    subgraph "Combinatorial Domain"
        CombiEnvs["Combinatorial Environments"]
        JumanjiEnv["jumanji: Game/Combinatorial"]
    end
    
    subgraph "Physics Domain"
        PhysicsEnvs["Physics Environments"]
        PowderWorldEnv["powderworld: Lightweight Physics"]
    end
    
    subgraph "Game Domain"
        GameEnvs["Game Environments"]
        GriddlyEnv["griddly: Grid-world"]
        ELFEnv["ELF: RTS Games"]
    end
    
    AtariEnvs --> EnvPoolAtari
    AtariEnvs --> CuleEnv
    RoboticsEnvs --> BraxEnv
    RoboticsEnvs --> IsaacGymEnv
    RoboticsEnvs --> EnvPoolMujoco
    MAEnvs --> WarpDriveEnv
    CombiEnvs --> JumanjiEnv
    PhysicsEnvs --> PowderWorldEnv
    GameEnvs --> GriddlyEnv
    GameEnvs --> ELFEnv
```

Sources: [README.md:158-166]()

## Detailed Domain Analysis

### Atari Gaming Domain

The Atari domain represents classic arcade game environments that have become standard benchmarks in RL research. These environments are characterized by discrete action spaces and pixel-based observations.

| Environment | Acceleration Type | Specific Features |
|-------------|------------------|-------------------|
| EnvPool | C++ | Comprehensive Atari suite with vectorization |
| Cule | GPU | CUDA-accelerated Atari environments |

Key characteristics:
- Discrete action spaces
- High-dimensional pixel observations
- Deterministic or stochastic dynamics
- Well-established benchmarking standards

Sources: [README.md:158](), [README.md:160]()

### Robotics and Continuous Control Domain

This domain encompasses environments for robotic simulation and continuous control tasks, typically featuring continuous action spaces and physics-based dynamics.

| Environment | Focus Area | Key Properties |
|-------------|------------|----------------|
| Brax | General robotics | JAX-based physics simulation |
| Isaac-gym | Advanced robotics | GPU-accelerated robot simulation |
| EnvPool (Mujoco) | Classical control | MuJoCo physics engine support |

Characteristics include:
- Continuous action and observation spaces
- Physics-based simulation
- Complex dynamics and multi-body systems
- Real-world applicability

Sources: [README.md:161](), [README.md:162](), [README.md:158]()

### Multi-Agent Systems Domain

Multi-agent environments enable research into cooperative and competitive learning scenarios with multiple interacting agents.

The primary environment in this domain is:
- **WarpDrive**: GPU-accelerated multi-agent simulation platform

Key features:
- Multiple interacting agents
- Complex emergent behaviors
- Scalable to large numbers of agents
- GPU acceleration for parallel agent execution

Sources: [README.md:163]()

### Game and Grid-World Domain

This domain includes various game environments and grid-based worlds that provide structured problem spaces for RL algorithms.

| Environment | Game Type | Implementation |
|-------------|-----------|----------------|
| griddly | Grid-world games | C++ implementation |
| ELF | RTS games (MiniRTS) | C++ game engine |

Characteristics:
- Discrete state and action spaces
- Strategic decision making
- Turn-based or real-time dynamics
- Customizable rule sets

Sources: [README.md:164](), [README.md:159]()

### Physics Simulation Domain

Specialized environments focusing on physics-based simulation with emphasis on computational efficiency.

**PowderWorld** represents this domain with:
- Lightweight physics simulation
- GPU acceleration
- Particle-based dynamics
- Efficient computation for large-scale physics

Sources: [README.md:165]()

### Combinatorial Optimization Domain

Environments designed for combinatorial problems and discrete optimization tasks.

**Jumanji** serves this domain by providing:
- JIT+XLA acceleration
- Game-based combinatorial problems
- Discrete optimization challenges
- JAX-based implementation

Sources: [README.md:166]()

## Domain-Acceleration Technology Matrix

The following table shows how different domains leverage specific acceleration technologies:

| Domain | Subprocess | C++ | GPU | JIT+XLA |
|--------|------------|-----|-----|---------|
| General Purpose | ✓ (vec_env) | | | |
| Atari | | ✓ (EnvPool) | ✓ (Cule) | |
| Robotics | | ✓ (EnvPool) | ✓ (Brax, Isaac-gym) | |
| Multi-Agent | | | ✓ (WarpDrive) | |
| Grid-World | | ✓ (griddly, ELF) | | |
| Physics | | | ✓ (powderworld) | |
| Combinatorial | | | | ✓ (jumanji) |

This matrix demonstrates that:
- GPU acceleration is prevalent across multiple domains
- C++ implementations are common for game environments
- JIT+XLA is specialized for combinatorial problems
- Subprocess vectorization provides general-purpose acceleration

Sources: [README.md:157-166]()

## Cross-Domain Environment Support

Some environments provide cross-domain capabilities:

**EnvPool** stands out as supporting multiple domains:
- Atari games
- MuJoCo robotics environments  
- General compilable environments

This cross-domain support makes `EnvPool` particularly valuable for researchers working across different problem types while maintaining consistent acceleration benefits.

Sources: [README.md:158]()

---

# Page: Catalog Architecture and Design

# Catalog Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical deep dive into the architecture and design of the Awesome Reinforcement Learning Library catalog system. It covers the information architecture, metadata integration systems, classification schemes, and external integration patterns that enable the catalog to serve as a centralized discovery hub for the RL ecosystem.

For information about the specific libraries and environments cataloged, see [RL Libraries Catalog](#2) and [Accelerated Environments Catalog](#3). For guidance on using the catalog, see [Using the Catalog](#5).

## System Architecture Overview

The catalog system is built around a single markdown file (`README.md`) that serves as a static document with dynamic external metadata integration. The architecture leverages GitHub's badge system and arXiv linking to provide real-time information about curated resources.

**Overall System Design**

```mermaid
graph TB
    subgraph "Catalog Core"
        README["README.md<br/>Static Markdown Document"]
        LibrarySection["RL Library Section<br/>Lines 7-150"]
        EnvironmentSection["RL Accelerated Environment Section<br/>Lines 153-167"]
    end
    
    subgraph "External Metadata Sources"
        GitHubAPI["GitHub API<br/>Stars & Commit Data"]
        ArXivRepo["ArXiv Repository<br/>Academic Papers"]
        ExternalRepos["External RL Repositories<br/>Source Code & Documentation"]
    end
    
    subgraph "Dynamic Content Integration"
        StarBadges["GitHub Star Badges<br/>img.shields.io/github/stars"]
        CommitBadges["GitHub Last Commit Badges<br/>img.shields.io/github/last-commit"]
        ArXivBadges["ArXiv Paper Badges<br/>img.shields.io/badge/arXiv"]
    end
    
    README --> LibrarySection
    README --> EnvironmentSection
    
    LibrarySection --> StarBadges
    LibrarySection --> CommitBadges
    EnvironmentSection --> StarBadges
    EnvironmentSection --> CommitBadges
    EnvironmentSection --> ArXivBadges
    
    StarBadges --> GitHubAPI
    CommitBadges --> GitHubAPI
    ArXivBadges --> ArXivRepo
    
    LibrarySection --> ExternalRepos
    EnvironmentSection --> ExternalRepos
```

**Sources:** [README.md:1-167]()

## Table Structure and Metadata Schema

The catalog uses standardized table structures with specific metadata columns designed to enable efficient resource discovery and evaluation.

**RL Library Table Schema**

```mermaid
graph LR
    subgraph "Library Table Structure"
        StarCol["Star Column<br/>GitHub Star Badges"]
        UpdateCol["Last Update Column<br/>GitHub Commit Badges"]
        NameCol["Name Column<br/>Repository Links"]
        BackendCol["Backend Column<br/>Framework Classification"]
    end
    
    subgraph "Metadata Integration"
        GitHubStars["github.com/{org}/{repo}/stargazers"]
        GitHubCommits["github.com/{org}/{repo}"]
        RepoLinks["Direct Repository Navigation"]
        FrameworkTags["pytorch | tensorflow-2.x | jax<br/>tesorflow-1.x | keras | etc."]
    end
    
    StarCol --> GitHubStars
    UpdateCol --> GitHubCommits
    NameCol --> RepoLinks
    BackendCol --> FrameworkTags
```

The library table structure is defined at [README.md:9-10]() with columns for Star, Last Update, Name, and Backend. Each row follows the pattern seen in lines [README.md:11-149]().

**RL Environment Table Schema**

```mermaid
graph LR
    subgraph "Environment Table Structure"
        StarCol2["Star Column<br/>GitHub Star Badges"]
        ArXivCol["arXiv Column<br/>Academic Paper Links"]
        UpdateCol2["Last Update Column<br/>GitHub Commit Badges"]
        NameCol2["Name Column<br/>Repository Links"]
        AccelCol["Accelerate Type Column<br/>Performance Classification"]
        PropCol["Property Column<br/>Domain Classification"]
    end
    
    subgraph "Extended Metadata"
        GitHubStars2["GitHub Star Tracking"]
        ArXivPapers["ArXiv Paper References"]
        AccelTypes["gpu | cpp | jit+xla<br/>subproc"]
        DomainProps["Atari | robot | multiagent<br/>Game | physics | etc."]
    end
    
    StarCol2 --> GitHubStars2
    ArXivCol --> ArXivPapers
    AccelCol --> AccelTypes
    PropCol --> DomainProps
```

The environment table structure is defined at [README.md:155-156]() with additional columns for arXiv papers, acceleration types, and domain properties, as seen in entries [README.md:157-166]().

**Sources:** [README.md:9-10](), [README.md:155-156](), [README.md:11-149](), [README.md:157-166]()

## Dynamic Metadata Integration System

The catalog achieves real-time metadata display through GitHub's badge service integration, creating a hybrid static-dynamic architecture.

**GitHub Badge Integration Pattern**

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant README as "README.md"
    participant Shields as "img.shields.io"
    participant GitHub as "GitHub API"
    
    User->>README: "Load catalog page"
    README->>Shields: "Request star badge<br/>img.shields.io/github/stars/{org}/{repo}"
    README->>Shields: "Request commit badge<br/>img.shields.io/github/last-commit/{org}/{repo}"
    
    Shields->>GitHub: "Fetch current star count"
    Shields->>GitHub: "Fetch last commit date"
    GitHub-->>Shields: "Return repository metadata"
    
    Shields-->>User: "Render live badges"
    Note over User,GitHub: "Dynamic metadata displayed<br/>in static document"
```

Each library entry uses the badge pattern: `[![GitHub stars](https://img.shields.io/github/stars/{org}/{repo})](https://github.com/{org}/{repo}/stargazers)` as seen in [README.md:11]().

**ArXiv Integration Pattern**

Environment entries additionally integrate academic paper references using arXiv badges: `[![arXiv](https://img.shields.io/badge/arXiv-{paper-id}-b31b1b.svg)](https://arxiv.org/abs/{paper-id})` as demonstrated in [README.md:158]().

**Sources:** [README.md:11](), [README.md:158]()

## Classification and Organization Systems

The catalog employs multi-dimensional classification schemes tailored to each resource type's characteristics.

**Library Backend Classification**

```mermaid
graph TD
    subgraph "Deep Learning Frameworks"
        PyTorch["pytorch<br/>Most Popular Backend"]
        TF2["tensorflow-2.x<br/>Modern TensorFlow"]
        TF1["tesorflow-1.x<br/>Legacy TensorFlow"]
        JAX["jax<br/>High-Performance Computing"]
        Specialized["keras | paddle | chainer<br/>nnabla | mindspore"]
    end
    
    subgraph "Library Distribution"
        PyTorchLibs["~70 Libraries<br/>Dominant Framework"]
        TF2Libs["~15 Libraries<br/>Modern Adoption"]
        TF1Libs["~20 Libraries<br/>Legacy Systems"]
        JAXLibs["~12 Libraries<br/>Research Focus"]
        SpecializedLibs["~10 Libraries<br/>Niche Frameworks"]
    end
    
    PyTorch --> PyTorchLibs
    TF2 --> TF2Libs
    TF1 --> TF1Libs
    JAX --> JAXLibs
    Specialized --> SpecializedLibs
```

The backend classification appears in the fourth column of each library entry, with PyTorch being the most prevalent framework across entries like [README.md:16](), [README.md:18](), [README.md:21]().

**Environment Acceleration Classification**

```mermaid
graph TD
    subgraph "Acceleration Technologies"
        GPU["gpu<br/>Massive Parallelism"]
        CPP["cpp<br/>Native Performance"]
        JIT["jit+xla<br/>Runtime Optimization"]
        SubProc["subproc<br/>CPU Vectorization"]
    end
    
    subgraph "Performance Characteristics"
        GPUChar["High Throughput<br/>CUDA/OpenCL Acceleration"]
        CPPChar["Low Latency<br/>Native Compilation"]
        JITChar["Adaptive Optimization<br/>JAX Ecosystem"]
        SubProcChar["Process Parallelism<br/>CPU Scaling"]
    end
    
    subgraph "Domain Applications"
        GPUDomains["Robotics Simulation<br/>Physics Environments"]
        CPPDomains["Game Environments<br/>Real-time Systems"]
        JITDomains["Combinatorial Problems<br/>Mathematical Optimization"]
        SubProcDomains["General Environments<br/>Baseline Vectorization"]
    end
    
    GPU --> GPUChar --> GPUDomains
    CPP --> CPPChar --> CPPDomains
    JIT --> JITChar --> JITDomains
    SubProc --> SubProcChar --> SubProcDomains
```

Examples of acceleration classifications include `gpu` for Brax [README.md:161](), `cpp` for EnvPool [README.md:158](), and `jit+xla` for Jumanji [README.md:166]().

**Sources:** [README.md:16](), [README.md:18](), [README.md:21](), [README.md:158](), [README.md:161](), [README.md:166]()

## External Resource Navigation Architecture

The catalog implements a seamless navigation system that bridges from catalog discovery to external resource access.

**Resource Navigation Flow**

```mermaid
graph TB
    subgraph "Catalog Entry Point"
        TableEntry["Table Row Entry<br/>Resource Metadata"]
        RepoLink["Repository Name Link<br/>[library-name](github-url)"]
        StarLink["Star Badge Link<br/>Links to Stargazers Page"]
        PaperLink["ArXiv Badge Link<br/>Links to Academic Paper"]
    end
    
    subgraph "External Destinations"
        GitHubRepo["GitHub Repository<br/>Source Code & Documentation"]
        StargazersPage["GitHub Stargazers<br/>Community Metrics"]
        ArXivPaper["ArXiv Paper<br/>Academic Publication"]
        OriginalDocs["Original Documentation<br/>Usage & API Reference"]
    end
    
    subgraph "User Journey"
        Discovery["Resource Discovery<br/>Browse Catalog Tables"]
        Evaluation["Resource Evaluation<br/>Compare Metadata"]
        Selection["Resource Selection<br/>Click Through to Details"]
        Implementation["Implementation<br/>Access Source & Docs"]
    end
    
    TableEntry --> RepoLink
    TableEntry --> StarLink
    TableEntry --> PaperLink
    
    RepoLink --> GitHubRepo
    StarLink --> StargazersPage
    PaperLink --> ArXivPaper
    GitHubRepo --> OriginalDocs
    
    Discovery --> Evaluation --> Selection --> Implementation
```

The navigation pattern is consistent across entries, with repository names linking directly to GitHub repositories, as seen in the format `[ray-rllib](https://github.com/ray-project/ray/)` at [README.md:11]().

**Information Architecture Hierarchy**

```mermaid
graph TB
    subgraph "Catalog Level"
        MainCatalog["README.md<br/>Central Discovery Hub"]
        LibraryIndex["Library Section Index<br/>100+ RL Libraries"]
        EnvironmentIndex["Environment Section Index<br/>Accelerated Environments"]
    end
    
    subgraph "Entry Level"
        LibraryEntry["Individual Library Entry<br/>Metadata + Navigation"]
        EnvironmentEntry["Individual Environment Entry<br/>Extended Metadata + Papers"]
    end
    
    subgraph "External Level"
        ExternalRepo["External Repository<br/>Implementation Details"]
        ExternalDocs["External Documentation<br/>Usage Guidelines"]
        AcademicPaper["Academic Publication<br/>Research Context"]
    end
    
    MainCatalog --> LibraryIndex
    MainCatalog --> EnvironmentIndex
    
    LibraryIndex --> LibraryEntry
    EnvironmentIndex --> EnvironmentEntry
    
    LibraryEntry --> ExternalRepo
    EnvironmentEntry --> ExternalRepo
    EnvironmentEntry --> AcademicPaper
    
    ExternalRepo --> ExternalDocs
```

The hierarchical structure begins with the main catalog sections at [README.md:3-5]() providing navigation to the detailed tables starting at [README.md:7]() and [README.md:153]().

**Sources:** [README.md:11](), [README.md:3-5](), [README.md:7](), [README.md:153]()

---

# Page: Metadata Systems

# Metadata Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the metadata systems that power the Awesome Reinforcement Learning Library catalog. These systems integrate dynamic data from external sources with static classification schemes to provide comprehensive resource information for users. The metadata architecture enables real-time visibility into project health, academic context, and technical specifications.

For information about how these metadata systems connect to external resources, see [External Integration Patterns](#4.2). For details about the overall catalog structure, see [Catalog Architecture and Design](#4).

## Dynamic Badge System

The catalog employs a comprehensive badge system that fetches real-time metadata from GitHub and arXiv to display current project status and academic relevance.

### GitHub Integration Badges

The primary dynamic metadata comes from GitHub's badge service, providing two key metrics for every listed resource:

**Star Count Badges**
- Pattern: `[![GitHub stars](https://img.shields.io/github/stars/{owner}/{repo})](https://github.com/{owner}/{repo}/stargazers)`
- Purpose: Displays community adoption and popularity metrics
- Updates: Real-time from GitHub API

**Last Commit Badges**  
- Pattern: `![GitHub last commit](https://img.shields.io/github/last-commit/{owner}/{repo}?label=last%20update)`
- Purpose: Indicates project maintenance status and activity level
- Updates: Real-time from GitHub API

```mermaid
graph TD
    CatalogTable["Catalog Table Structure"]
    
    subgraph "GitHub Badge Integration"
        StarBadge["Star Count Badge<br/>img.shields.io/github/stars"]
        CommitBadge["Last Commit Badge<br/>img.shields.io/github/last-commit"]
        GitHubAPI["GitHub API"]
    end
    
    subgraph "Badge Rendering"
        ShieldsIO["Shields.io Service"]
        LiveData["Real-time Metrics"]
    end
    
    CatalogTable --> StarBadge
    CatalogTable --> CommitBadge
    
    StarBadge --> ShieldsIO
    CommitBadge --> ShieldsIO
    
    ShieldsIO --> GitHubAPI
    GitHubAPI --> LiveData
```

Sources: [README.md:11-12](), [README.md:158-159]()

### Academic Paper Integration

For accelerated environments, the catalog includes arXiv paper badges that link directly to academic publications:

**arXiv Badges**
- Pattern: `[![arXiv](https://img.shields.io/badge/arXiv-{paper_id}-b31b1b.svg)](https://arxiv.org/abs/{paper_id})`
- Purpose: Provides direct access to research papers describing the environments
- Static links to specific paper identifiers

```mermaid
graph LR
    subgraph "Academic Integration"
        EnvEntry["Environment Entry"]
        ArxivBadge["arXiv Badge"]
        ArxivPaper["arXiv Paper Repository"]
    end
    
    subgraph "Badge Components"
        PaperID["Paper ID<br/>(e.g., 2206.10558)"]
        BadgeColor["Badge Color<br/>(b31b1b)"]
        DirectLink["Direct Link<br/>arxiv.org/abs/{id}"]
    end
    
    EnvEntry --> ArxivBadge
    ArxivBadge --> PaperID
    ArxivBadge --> BadgeColor
    ArxivBadge --> DirectLink
    DirectLink --> ArxivPaper
```

Sources: [README.md:158](), [README.md:161-162]()

## Classification Metadata Systems

The catalog employs structured classification systems to categorize resources by technical specifications and application domains.

### Backend Framework Classification

For RL libraries, the backend framework classification system identifies the underlying deep learning framework dependencies:

| Framework Category | Identifiers | Usage Pattern |
|-------------------|-------------|---------------|
| PyTorch | `pytorch` | Most prevalent backend |
| TensorFlow 1.x | `tensorflow-1.x`, `tesorflow-1.x` | Legacy TensorFlow |
| TensorFlow 2.x | `tensorflow-2.x` | Modern TensorFlow |
| JAX | `jax` | High-performance computing |
| Specialized | `keras`, `paddle`, `chainer`, `nnabla` | Domain-specific frameworks |

```mermaid
graph TD
    subgraph "Library Classification System"
        LibraryEntry["Library Entry"]
        BackendColumn["Backend Column"]
    end
    
    subgraph "Framework Categories"
        PyTorch["pytorch"]
        TF1x["tensorflow-1.x<br/>tesorflow-1.x"]
        TF2x["tensorflow-2.x"]
        JAX["jax"]
        Specialized["keras, paddle<br/>chainer, nnabla"]
    end
    
    subgraph "Multi-Backend Support"
        MultiBackend["Multiple Backends<br/>(e.g., pytorch, tensorflow-2.x)"]
    end
    
    LibraryEntry --> BackendColumn
    BackendColumn --> PyTorch
    BackendColumn --> TF1x
    BackendColumn --> TF2x
    BackendColumn --> JAX
    BackendColumn --> Specialized
    BackendColumn --> MultiBackend
```

Sources: [README.md:11](), [README.md:24](), [README.md:41]()

### Acceleration Type Classification

For accelerated environments, the acceleration type system categorizes performance optimization strategies:

| Acceleration Type | Description | Implementation Pattern |
|------------------|-------------|----------------------|
| `cpp` | C++ native implementation | High-performance compiled code |
| `gpu` | GPU acceleration | CUDA/OpenCL parallel processing |
| `jit+xla` | Just-in-time compilation | Runtime optimization |
| `subproc` | Subprocess vectorization | Multi-process parallelism |

```mermaid
graph TD
    subgraph "Acceleration Classification"
        AccelType["Accelerate Type Column"]
    end
    
    subgraph "Performance Strategies"
        CPP["cpp<br/>Native Implementation"]
        GPU["gpu<br/>Parallel Processing"]
        JIT["jit+xla<br/>Runtime Optimization"]
        SubProc["subproc<br/>Process Parallelism"]
    end
    
    subgraph "Performance Characteristics"
        HighPerf["High Performance<br/>Low Latency"]
        Scalability["Massive Parallelism<br/>Throughput"]
        Flexibility["Dynamic Optimization<br/>Adaptability"]
    end
    
    AccelType --> CPP
    AccelType --> GPU
    AccelType --> JIT
    AccelType --> SubProc
    
    CPP --> HighPerf
    GPU --> Scalability
    JIT --> Flexibility
    SubProc --> Scalability
```

Sources: [README.md:158](), [README.md:160-166]()

### Domain Property Classification

The property classification system categorizes environments by their application domains and characteristics:

| Property Category | Examples | Use Cases |
|------------------|----------|-----------|
| Gaming | `Atari`, `grid-world game` | Classic RL benchmarks |
| Robotics | `robot` | Physical simulation, control |
| Multi-agent | `multiagent` | Distributed learning scenarios |
| Physics | `physics lightweight simulation` | Scientific computing |
| Combinatorial | `Game / Combinatorial` | Optimization problems |

```mermaid
graph TD
    subgraph "Domain Property System"
        PropertyColumn["Property Column"]
    end
    
    subgraph "Application Domains"
        Gaming["Gaming Domains<br/>Atari, grid-world"]
        Robotics["Robotics<br/>robot simulation"]
        MultiAgent["Multi-Agent<br/>distributed systems"]
        Physics["Physics<br/>simulation environments"]
        Combinatorial["Combinatorial<br/>optimization problems"]
    end
    
    subgraph "Research Applications"
        Benchmarking["Benchmarking<br/>Algorithm Testing"]
        Control["Control Systems<br/>Real-world Applications"]
        Optimization["Optimization<br/>Problem Solving"]
    end
    
    PropertyColumn --> Gaming
    PropertyColumn --> Robotics
    PropertyColumn --> MultiAgent
    PropertyColumn --> Physics
    PropertyColumn --> Combinatorial
    
    Gaming --> Benchmarking
    Robotics --> Control
    MultiAgent --> Control
    Physics --> Benchmarking
    Combinatorial --> Optimization
```

Sources: [README.md:158](), [README.md:160-166]()

## Table Structure and Metadata Organization

The catalog employs a structured table format that organizes metadata into logical columns for easy comparison and filtering.

### RL Libraries Table Structure

```mermaid
graph LR
    subgraph "RL Libraries Table Schema"
        StarCol["Star Column<br/>GitHub stars badge"]
        UpdateCol["Last Update Column<br/>GitHub commit badge"]
        NameCol["Name Column<br/>Repository link"]
        BackendCol["Backend Column<br/>Framework classification"]
    end
    
    subgraph "Data Flow"
        DynamicData["Dynamic Data<br/>GitHub API"]
        StaticData["Static Data<br/>Manual classification"]
    end
    
    StarCol --> DynamicData
    UpdateCol --> DynamicData
    NameCol --> StaticData
    BackendCol --> StaticData
```

Sources: [README.md:9-10]()

### RL Accelerated Environments Table Structure

```mermaid
graph LR
    subgraph "Accelerated Environments Table Schema"
        StarCol["Star Column<br/>GitHub stars badge"]
        ArxivCol["arXiv Column<br/>Academic paper link"]
        UpdateCol["Last Update Column<br/>GitHub commit badge"]
        NameCol["Name Column<br/>Repository link"]
        AccelCol["Accelerate Type Column<br/>Performance classification"]
        PropCol["Property Column<br/>Domain classification"]
    end
    
    subgraph "Metadata Sources"
        GitHubAPI["GitHub API<br/>Dynamic badges"]
        ArxivRepo["arXiv Repository<br/>Static links"]
        ManualClass["Manual Classification<br/>Static metadata"]
    end
    
    StarCol --> GitHubAPI
    UpdateCol --> GitHubAPI
    ArxivCol --> ArxivRepo
    NameCol --> ManualClass
    AccelCol --> ManualClass
    PropCol --> ManualClass
```

Sources: [README.md:155-156]()

## Metadata Update and Maintenance Patterns

The metadata system operates through a hybrid approach combining automated updates with manual curation:

**Automated Components**
- GitHub badges update in real-time through shields.io service
- Star counts and commit dates reflect current repository status
- No manual intervention required for dynamic metrics

**Manual Curation Components**
- Backend framework classifications require manual verification
- Domain property assignments need expert knowledge
- arXiv paper linkages require academic paper identification
- New resource additions require manual table updates

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant Catalog as "README.md Catalog"
    participant Shields as "Shields.io Badge Service"
    participant GitHub as "GitHub API"
    participant ArXiv as "arXiv Repository"
    
    User->>Catalog: "Request catalog page"
    
    par Dynamic Badge Loading
        Catalog->>Shields: "Request star count badge"
        Shields->>GitHub: "Fetch repository stars"
        GitHub-->>Shields: "Return star count"
        Shields-->>Catalog: "Render star badge"
        
        Catalog->>Shields: "Request commit date badge"
        Shields->>GitHub: "Fetch last commit date"
        GitHub-->>Shields: "Return commit timestamp"
        Shields-->>Catalog: "Render commit badge"
    end
    
    par Static Link Resolution
        Catalog->>ArXiv: "Link to paper"
        ArXiv-->>User: "Serve academic paper"
    end
    
    Catalog-->>User: "Display complete catalog with live metadata"
```

Sources: [README.md:11-12](), [README.md:158-159]()

---

# Page: External Integration Patterns

# External Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how the Awesome Reinforcement Learning Library catalog integrates with external systems and services to provide dynamic metadata and seamless navigation to RL resources. The catalog operates as a hybrid static-dynamic system that aggregates information from multiple external sources while maintaining a simple, maintainable structure.

For information about the catalog's internal metadata organization, see [Metadata Systems](#4.1). For details about using the catalog for resource discovery, see [Using the Catalog](#5).

## Integration Architecture Overview

The catalog implements a hub-and-spoke integration pattern where the static `README.md` file serves as the central hub that connects to multiple external data sources and repositories.

### External Service Dependencies

```mermaid
graph TB
    subgraph "Catalog Core"
        README["README.md<br/>Static Catalog Structure"]
    end
    
    subgraph "GitHub Ecosystem"
        GitHubAPI["GitHub API<br/>shields.io"]
        StarCount["Star Count Endpoint<br/>/github/stars/owner/repo"]
        CommitInfo["Last Commit Endpoint<br/>/github/last-commit/owner/repo"]
        RepoMetadata["Repository Metadata<br/>Stargazers, Contributors"]
    end
    
    subgraph "Academic Integration"
        ArXivAPI["ArXiv Repository<br/>arxiv.org"]
        PaperLinks["Paper Direct Links<br/>/abs/paper-id"]
        PaperBadges["Paper Badge Service<br/>shields.io/badge/arXiv"]
    end
    
    subgraph "External Repositories"
        RLLibraries["100+ RL Libraries<br/>ray-rllib, stable-baselines3"]
        RLEnvironments["Accelerated Environments<br/>EnvPool, Brax, Isaac-gym"]
        SourceCode["Source Code & Documentation"]
    end
    
    README --> GitHubAPI
    README --> ArXivAPI
    README --> RLLibraries
    README --> RLEnvironments
    
    GitHubAPI --> StarCount
    GitHubAPI --> CommitInfo
    GitHubAPI --> RepoMetadata
    
    ArXivAPI --> PaperLinks
    ArXivAPI --> PaperBadges
    
    RLLibraries --> SourceCode
    RLEnvironments --> SourceCode
```

**Sources:** [README.md:9-167]()

### Badge Integration System

The catalog uses the shields.io service to embed live GitHub metadata as SVG badges. This creates a dynamic overlay on the static markdown content.

```mermaid
sequenceDiagram
    participant User as "User Browser"
    participant README as "README.md"
    participant Shields as "shields.io"
    participant GitHub as "GitHub API"
    participant ArXiv as "ArXiv Repository"
    
    User->>README: "Load catalog page"
    README-->>User: "Static content with badge URLs"
    
    par GitHub Badge Requests
        User->>Shields: "GET /github/stars/ray-project/ray"
        Shields->>GitHub: "API call for star count"
        GitHub-->>Shields: "Current star count data"
        Shields-->>User: "SVG badge with star count"
    and
        User->>Shields: "GET /github/last-commit/ray-project/ray"
        Shields->>GitHub: "API call for commit info"
        GitHub-->>Shields: "Last commit timestamp"
        Shields-->>User: "SVG badge with update time"
    end
    
    par ArXiv Badge Requests
        User->>Shields: "GET /badge/arXiv-2206.10558"
        Shields-->>User: "Static arXiv paper badge"
        User->>ArXiv: "Navigate to paper link"
        ArXiv-->>User: "Research paper content"
    end
```

**Sources:** [README.md:11-12](), [README.md:158-159]()

## GitHub Integration Patterns

### Star Count Integration

Each library and environment entry integrates GitHub star counts using shields.io badges with the following pattern:

```markdown
[![GitHub stars](https://img.shields.io/github/stars/owner/repository)](https://github.com/owner/repository/stargazers)
```

The badge URLs follow a consistent structure:
- Badge image: `https://img.shields.io/github/stars/{owner}/{repo}`
- Link target: `https://github.com/{owner}/{repo}/stargazers`

### Last Commit Integration

Maintenance status is displayed through last commit badges:

```markdown
![GitHub last commit](https://img.shields.io/github/last-commit/owner/repository?label=last%20update)
```

This pattern provides real-time project activity indicators without requiring manual updates to the catalog.

**Sources:** [README.md:11](), [README.md:18](), [README.md:158]()

### Repository Navigation Links

Direct navigation to source repositories is implemented through hyperlinked project names:

```markdown
[project-name](https://github.com/owner/repository/)
```

This creates a seamless transition from catalog discovery to source code access.

**Sources:** [README.md:11](), [README.md:18]()

## ArXiv Academic Integration

### Paper Reference System

The accelerated environments section includes direct integration with academic papers through ArXiv:

```mermaid
graph LR
    subgraph "Catalog Entry"
        EnvName["Environment Name<br/>e.g., EnvPool"]
        ArXivBadge["ArXiv Badge<br/>Paper ID Display"]
        ArXivLink["ArXiv Paper Link<br/>Direct Navigation"]
    end
    
    subgraph "ArXiv Repository"
        PaperPDF["Research Paper PDF<br/>/pdf/paper-id"]
        PaperAbstract["Paper Abstract<br/>/abs/paper-id"]
        PaperMetadata["Citation Metadata"]
    end
    
    EnvName --> ArXivBadge
    ArXivBadge --> ArXivLink
    ArXivLink --> PaperAbstract
    PaperAbstract --> PaperPDF
    PaperAbstract --> PaperMetadata
```

### ArXiv Badge Implementation

Academic paper references use the following badge pattern:

```markdown
[![arXiv](https://img.shields.io/badge/arXiv-{paper-id}-b31b1b.svg)](https://arxiv.org/abs/{paper-id})
```

Example implementations:
- EnvPool: `[![arXiv](https://img.shields.io/badge/arXiv-2206.10558-b31b1b.svg)](https://arxiv.org/abs/2206.10558)`
- Brax: `[![arXiv](https://img.shields.io/badge/arXiv-2106.13281-b31b1b.svg)](https://arxiv.org/abs/2106.13281)`

**Sources:** [README.md:158](), [README.md:161]()

## External Repository Discovery Flow

### Multi-Dimensional Navigation

The catalog provides multiple pathways for users to discover and access external resources:

```mermaid
graph TD
    subgraph "Catalog Interface"
        CatalogTable["Catalog Table<br/>Structured Comparison"]
        MetadataColumns["Metadata Columns<br/>Stars, Updates, Backend"]
        ProjectLinks["Project Name Links<br/>Direct Repository Access"]
    end
    
    subgraph "External Navigation Targets"
        GitHubRepo["GitHub Repository<br/>Source Code & Issues"]
        StargazersPage["Stargazers Page<br/>Community Metrics"]
        ArXivPaper["ArXiv Paper<br/>Academic Context"]
        ProjectDocs["Project Documentation<br/>Usage Instructions"]
    end
    
    subgraph "User Decision Matrix"
        TechStackFilter["Backend Framework<br/>pytorch, tensorflow, jax"]
        PopularityMetric["GitHub Stars<br/>Community Adoption"]
        MaintenanceStatus["Last Commit<br/>Project Activity"]
        AcademicContext["Research Papers<br/>Theoretical Foundation"]
    end
    
    CatalogTable --> MetadataColumns
    CatalogTable --> ProjectLinks
    
    MetadataColumns --> PopularityMetric
    MetadataColumns --> MaintenanceStatus
    ProjectLinks --> GitHubRepo
    ProjectLinks --> StargazersPage
    ProjectLinks --> ArXivPaper
    
    PopularityMetric --> TechStackFilter
    MaintenanceStatus --> TechStackFilter
    GitHubRepo --> ProjectDocs
```

**Sources:** [README.md:9-10](), [README.md:155-156]()

## Backend Framework Classification Integration

### Framework Metadata Aggregation

The catalog integrates framework information for each library, enabling technology stack-based filtering:

| Backend Pattern | Example Libraries | Integration Method |
|----------------|------------------|-------------------|
| `pytorch` | stable-baselines3, tianshou | Manual classification in catalog |
| `tensorflow-2.x` | ray-rllib, dopamine | Version-specific tagging |
| `jax` | acme, rlax | Modern framework support |
| `tensorflow-1.x` | baselines, coach | Legacy framework identification |

### Multi-Backend Support

Some libraries support multiple backends, indicated through comma-separated values:

- `ray-rllib`: `pytorch, tensorflow-2.x`
- `open_spiel`: `pytorch, tensorflow-2.x`
- `tonic`: `pytorch, tensorflow-2.x`

**Sources:** [README.md:11](), [README.md:20](), [README.md:68]()

## Acceleration Technology Integration

### Environment Acceleration Classification

The accelerated environments section categorizes performance optimization approaches:

```mermaid
graph TB
    subgraph "Acceleration Types"
        SubProc["subproc<br/>CPU Parallelization"]
        CPPImpl["cpp<br/>Native Implementation"]
        GPUAccel["gpu<br/>GPU Acceleration"]
        JITComp["jit+xla<br/>Just-in-Time Compilation"]
    end
    
    subgraph "Implementation Examples"
        VecEnv["vec_env<br/>OpenAI Baselines"]
        EnvPool["EnvPool<br/>C++ Implementation"]
        Brax["Brax<br/>GPU Physics"]
        Jumanji["Jumanji<br/>JAX/XLA Compilation"]
    end
    
    subgraph "Performance Characteristics"
        CPUScale["CPU Scalability<br/>Process-level Parallelism"]
        NativeSpeed["Native Performance<br/>C++ Execution Speed"]
        MassiveParallel["Massive Parallelism<br/>GPU Compute"]
        RuntimeOpt["Runtime Optimization<br/>Dynamic Compilation"]
    end
    
    SubProc --> VecEnv
    CPPImpl --> EnvPool
    GPUAccel --> Brax
    JITComp --> Jumanji
    
    VecEnv --> CPUScale
    EnvPool --> NativeSpeed
    Brax --> MassiveParallel
    Jumanji --> RuntimeOpt
```

**Sources:** [README.md:157](), [README.md:158](), [README.md:161](), [README.md:166]()

## Domain Property Integration

### Application Domain Classification

Environment entries include domain-specific property tags that integrate with the broader RL application ecosystem:

| Domain Category | Properties | Example Environments |
|----------------|------------|---------------------|
| Gaming | `Atari`, `grid-world game` | Cule, griddly |
| Robotics | `robot` | Brax, Isaac-gym |
| Multi-Agent | `multiagent` | WarpDrive |
| Physics | `physics lightweight simulation` | powderworld |
| Combinatorial | `Game / Combinatorial` | jumanji |

### Cross-Reference Integration

Domain properties enable cross-referencing between environments and appropriate RL libraries, facilitating technology stack selection.

**Sources:** [README.md:160](), [README.md:161](), [README.md:163](), [README.md:165](), [README.md:166]()

## Integration Maintenance and Scalability

### Automated Metadata Updates

The external integration system is designed for minimal maintenance overhead:

1. **GitHub badges**: Automatically update through shields.io service
2. **Repository links**: Static links that remain stable
3. **ArXiv references**: Permanent paper identifiers
4. **Manual metadata**: Backend frameworks and domain properties require manual updates

### Scalability Considerations

The integration pattern scales effectively because:
- No server-side infrastructure required
- External services (shields.io, GitHub API) handle load
- Static hosting compatible
- Browser-side rendering of dynamic content

**Sources:** [README.md:1-167]()

---

# Page: Using the Catalog

# Using the Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a practical guide for researchers and developers on how to navigate and utilize the Awesome Reinforcement Learning Library catalog to find appropriate RL libraries and environments for their specific needs. It covers the catalog structure, metadata interpretation, filtering strategies, and decision-making workflows.

For information about the technical architecture behind the catalog system, see [Catalog Architecture and Design](#4). For details about specific library categories and environment types, see [RL Libraries Catalog](#2) and [Accelerated Environments Catalog](#3).

## Catalog Structure Overview

The catalog is implemented as a single structured document in [README.md:1-167]() containing two main sections: RL Libraries and RL Accelerated Environments. Each section uses a markdown table format with embedded GitHub badges for dynamic metadata display.

```mermaid
graph TB
    subgraph "README.md Structure"
        CatalogEntry["README.md:1"]
        
        subgraph "RL Library Section"
            LibraryHeader["RL Library Header:7"]
            LibraryTable["Library Table:9-149"]
            LibraryColumns["Star | Last Update | Name | Backend"]
        end
        
        subgraph "RL Accelerated Environment Section"
            EnvHeader["RL Accelerated Environment Header:153"]
            EnvTable["Environment Table:155-166"]
            EnvColumns["Star | arXiv | Last Update | Name | Accelerate Type | Property"]
        end
        
        subgraph "GitHub Badge Integration"
            StarBadge["github/stars Badge"]
            CommitBadge["github/last-commit Badge"]
            ArxivBadge["arXiv Badge"]
        end
    end
    
    CatalogEntry --> LibraryHeader
    CatalogEntry --> EnvHeader
    LibraryHeader --> LibraryTable
    EnvHeader --> EnvTable
    LibraryTable --> LibraryColumns
    EnvTable --> EnvColumns
    
    LibraryTable --> StarBadge
    LibraryTable --> CommitBadge
    EnvTable --> StarBadge
    EnvTable --> CommitBadge
    EnvTable --> ArxivBadge
```

**Sources:** [README.md:1-167]()

## Using the RL Libraries Section

The RL Libraries section [README.md:9-149]() contains 142 entries organized in a four-column table structure. Each row represents a distinct RL library with standardized metadata for comparison.

### Column Interpretation

The library table uses the following column structure:

| Column | Purpose | Example |
|--------|---------|---------|
| `Star` | GitHub popularity metric via badge | `[![GitHub stars](https://img.shields.io/github/stars/ray-project/ray)]` |
| `Last Update` | Repository maintenance status | `![GitHub last commit](https://img.shields.io/github/last-commit/ray-project/ray)` |
| `Name` | Library identifier with GitHub link | `[ray-rllib](https://github.com/ray-project/ray/)` |
| `Backend` | Deep learning framework dependency | `pytorch, tensorflow-2.x` |

### Backend Framework Filtering

The `Backend` column [README.md:11,13,14]() enables filtering by deep learning framework preference:

```mermaid
graph LR
    subgraph "Backend Categories"
        PyTorch["pytorch entries"]
        TensorFlow2["tensorflow-2.x entries"]
        TensorFlow1["tesorflow-1.x entries"]
        JAX["jax entries"]
        Other["keras, paddle, chainer, etc."]
    end
    
    subgraph "Example Entries"
        RayRLlib["ray-rllib:11 → pytorch, tensorflow-2.x"]
        StableBaselines3["stable-baselines3:18 → pytorch"]
        Acme["acme:24 → jax, tensorflow-2.x"]
        Dopamine["dopamine:13 → tensorflow-2.x, tesorflow-1.x"]
    end
    
    PyTorch --> RayRLlib
    PyTorch --> StableBaselines3
    JAX --> Acme
    TensorFlow2 --> RayRLlib
    TensorFlow2 --> Acme
    TensorFlow2 --> Dopamine
```

**Sources:** [README.md:9-149]()

### Popularity-Based Selection

Use the dynamic `Star` badges to identify community-adopted libraries. High-star entries like `ray-rllib` [README.md:11](), `stable-baselines3` [README.md:18](), and `tianshou` [README.md:16]() indicate established, well-maintained codebases with active user communities.

**Sources:** [README.md:11,16,18]()

## Using the RL Accelerated Environments Section

The RL Accelerated Environments section [README.md:155-166]() focuses on high-performance environment implementations with six-column metadata structure for specialized filtering.

### Environment Metadata Structure

| Column | Purpose | Example |
|--------|---------|---------|
| `Star` | Community adoption metric | GitHub stars badge |
| `arXiv` | Academic publication reference | `[![arXiv](https://img.shields.io/badge/arXiv-2206.10558-b31b1b.svg)]` |
| `Last Update` | Maintenance status | GitHub last commit badge |
| `Name` | Environment identifier | `[EnvPool](https://github.com/sail-sg/envpool/)` |
| `Accelerate Type` | Performance optimization method | `cpp`, `gpu`, `jit+xla`, `subproc` |
| `Property` | Application domain | `Atari`, `robot`, `multiagent`, `Game / Combinatorial` |

### Acceleration Type Selection

The `Accelerate Type` column [README.md:158,160,161,162]() enables performance-oriented filtering:

```mermaid
graph TB
    subgraph "Acceleration Categories"
        SubProc["subproc → vec_env:157"]
        CPP["cpp → EnvPool:158, ELF:159, griddly:164"]
        GPU["gpu → Cule:160, Brax:161, Isaac-gym:162, WarpDrive:163"]
        JIT["jit+xla → jumanji:166"]
    end
    
    subgraph "Performance Characteristics"
        CPUParallel["CPU Parallelization"]
        NativeSpeed["Native C++ Speed"]
        GPUAccel["GPU Acceleration"]
        CompilerOpt["JIT Compilation"]
    end
    
    SubProc --> CPUParallel
    CPP --> NativeSpeed
    GPU --> GPUAccel
    JIT --> CompilerOpt
```

**Sources:** [README.md:157-166]()

### Domain-Specific Environment Selection

The `Property` column [README.md:158,161,162,163]() categorizes environments by application domain:

- **Game/Simulation**: `Atari` (Cule, EnvPool), `grid-world game` (griddly)
- **Robotics**: `robot` (Brax, Isaac-gym)
- **Multi-Agent**: `multiagent` (WarpDrive)
- **Combinatorial**: `Game / Combinatorial` (jumanji)

**Sources:** [README.md:158,161,162,163,164,166]()

## Decision Making Workflows

### Library Selection Workflow

```mermaid
flowchart TD
    Start["Research Requirements"] --> Framework{"Framework Preference?"}
    
    Framework -->|PyTorch| PyTorchLibs["Filter Backend: pytorch"]
    Framework -->|TensorFlow| TFLibs["Filter Backend: tensorflow-2.x"]
    Framework -->|JAX| JAXLibs["Filter Backend: jax"]
    Framework -->|Flexible| AllLibs["Consider All Backends"]
    
    PyTorchLibs --> PopularityCheck["Check GitHub Stars"]
    TFLibs --> PopularityCheck
    JAXLibs --> PopularityCheck
    AllLibs --> PopularityCheck
    
    PopularityCheck --> MaintenanceCheck["Check Last Commit"]
    MaintenanceCheck --> Selection["Select Library"]
    
    Selection --> Navigate["Click Repository Link"]
    Navigate --> Evaluate["Review Documentation"]
```

### Environment Selection Workflow

```mermaid
flowchart TD
    PerfReq["Performance Requirements"] --> AccelType{"Acceleration Needed?"}
    
    AccelType -->|High Performance| GPUEnv["Filter: gpu, cpp, jit+xla"]
    AccelType -->|Standard| SubprocEnv["Use: subproc"]
    
    GPUEnv --> DomainReq["Domain Requirements"]
    SubprocEnv --> DomainReq
    
    DomainReq -->|Robotics| RobotEnv["Property: robot → Brax, Isaac-gym"]
    DomainReq -->|Games| GameEnv["Property: Atari, grid-world → Cule, griddly"]
    DomainReq -->|Multi-Agent| MultiEnv["Property: multiagent → WarpDrive"]
    
    RobotEnv --> PaperCheck["Check arXiv Papers"]
    GameEnv --> PaperCheck
    MultiEnv --> PaperCheck
    
    PaperCheck --> FinalSelect["Select Environment"]
```

**Sources:** [README.md:9-166]()

## Interpreting Dynamic Metadata

### GitHub Badge System

The catalog integrates live GitHub metadata through badge URLs [README.md:11,12,13]():

- **Star Badge**: `https://img.shields.io/github/stars/{owner}/{repo}` - Community popularity
- **Commit Badge**: `https://img.shields.io/github/last-commit/{owner}/{repo}` - Maintenance activity
- **arXiv Badge**: `https://img.shields.io/badge/arXiv-{paper_id}-b31b1b.svg` - Academic publication

### Maintenance Status Indicators

Recent commits indicate active development. Libraries with commits within the last 3-6 months typically provide better support for current deep learning framework versions.

**Sources:** [README.md:11-166]()

## External Integration and Navigation

### Repository Navigation Pattern

Each catalog entry follows the pattern `[library-name](https://github.com/owner/repo/)` [README.md:11,18,24](), enabling direct navigation to:

1. **Source Code**: Implementation details and examples
2. **Documentation**: Installation and usage instructions  
3. **Issues/Community**: Support and feature requests
4. **Releases**: Version history and stability information

### Academic Paper Integration

Environment entries include arXiv paper references [README.md:158,159,160]() for theoretical background:

- **EnvPool**: `arXiv:2206.10558` - Implementation details
- **ELF**: `arXiv:1707.01067` - Architecture description  
- **Cule**: `arXiv:1907.08467` - GPU acceleration methods

**Sources:** [README.md:11,18,24,158,159,160]()