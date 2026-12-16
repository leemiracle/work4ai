<!-- source: DeepWiki mcp.deepwiki.com · repo wwxFromTju/awesome-reinforcement-learning-lib · page 2 RL Libraries Catalog · fetched 2026-12-07 -->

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

