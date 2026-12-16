<!-- source: DeepWiki mcp.deepwiki.com · repo JuliaReinforcementLearning/ReinforcementLearning.jl · page 7 Development and Testing · fetched 2026-12-07 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/pipeline.yml](.buildkite/pipeline.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Project.toml](Project.toml)
- [docs/Project.toml](docs/Project.toml)
- [docs/homepage/Project.toml](docs/homepage/Project.toml)
- [docs/homepage/_layout/foot.html](docs/homepage/_layout/foot.html)
- [docs/homepage/_layout/nav.html](docs/homepage/_layout/nav.html)
- [docs/make.jl](docs/make.jl)
- [src/ReinforcementLearningBase/Project.toml](src/ReinforcementLearningBase/Project.toml)
- [src/ReinforcementLearningFarm/Project.toml](src/ReinforcementLearningFarm/Project.toml)
- [src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl](src/ReinforcementLearningFarm/src/ReinforcementLearningFarm.jl)
- [src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl](src/ReinforcementLearningFarm/src/algorithms/explorers/epsilon_speedy_explorer.jl)
- [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl](src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl)
- [src/ReinforcementLearningFarm/test/runtests.jl](src/ReinforcementLearningFarm/test/runtests.jl)

</details>



This document covers the development infrastructure, testing framework, and CI/CD pipeline for ReinforcementLearning.jl. It provides technical details about how the codebase is tested, documented, and deployed across its modular package architecture.

For information about implementing custom environments and algorithms, see [Creating Custom Environments](#4.4) and [How to implement a new algorithm](#5). For details about the overall package architecture, see [Package Architecture](#1.1).

## Testing Framework Architecture

The ReinforcementLearning.jl ecosystem employs a comprehensive testing strategy that mirrors its modular package structure. Each subpackage maintains its own test suite while supporting integration testing across the entire ecosystem.

### Package-Level Testing Structure

```mermaid
graph TB
    subgraph "Testing Infrastructure"
        RLBase_Tests["ReinforcementLearningBase Tests<br/>src/ReinforcementLearningBase/test/"]
        RLCore_Tests["ReinforcementLearningCore Tests<br/>src/ReinforcementLearningCore/test/"]
        RLEnvs_Tests["ReinforcementLearningEnvironments Tests<br/>src/ReinforcementLearningEnvironments/test/"]
        RLFarm_Tests["ReinforcementLearningFarm Tests<br/>src/ReinforcementLearningFarm/test/"]
    end
    
    subgraph "Test Dependencies"
        Test_Module["Test.jl<br/>Standard Library"]
        POMDPs_Test["POMDPs.jl<br/>POMDP Integration Tests"]
        CUDA_Test["CUDA.jl<br/>GPU Testing"]
        Metal_Test["Metal.jl<br/>Apple GPU Testing"]
    end
    
    subgraph "GPU Testing Setup"
        Preferences["Preferences.jl<br/>GPU Backend Selection"]
        RLFarm_GPU["RLFarm GPU Tests<br/>runtests.jl:4-12"]
    end
    
    subgraph "Test Utilities"
        Hook_Tests["Hook Testing<br/>hooks/hooks.jl"]
        Algorithm_Tests["Algorithm Testing<br/>algorithms/algorithms.jl"]
        Environment_Tests["Environment Testing<br/>Built-in Validators"]
    end
    
    RLBase_Tests --> Test_Module
    RLBase_Tests --> POMDPs_Test
    RLCore_Tests --> Test_Module
    RLEnvs_Tests --> Test_Module
    RLFarm_Tests --> Test_Module
    RLFarm_Tests --> CUDA_Test
    RLFarm_Tests --> Metal_Test
    RLFarm_Tests --> Preferences
    
    Preferences --> RLFarm_GPU
    RLFarm_GPU --> Hook_Tests
    RLFarm_GPU --> Algorithm_Tests
    
    style RLFarm_GPU fill:#f9f9f9
    style Preferences fill:#f0f0f0
```

The testing framework uses conditional GPU backend selection through the `Preferences.jl` system, as shown in [src/ReinforcementLearningFarm/test/runtests.jl:4-12](). On Apple systems, it configures Metal as the GPU backend, while other systems use CUDA.

### Test Hook Implementation

The framework includes specialized testing utilities for reinforcement learning components. For example, the `TotalRewardPerLastNEpisodes` hook demonstrates the testing pattern for RL-specific functionality:

```mermaid
graph LR
    subgraph "Hook Testing Pattern"
        TotalRewardHook["TotalRewardPerLastNEpisodes<br/>total_reward_per_last_n_episodes.jl:11"]
        CircularBuffer["CircularVectorBuffer<br/>:15"]
        StageHandlers["Stage Handlers<br/>:24-45"]
    end
    
    subgraph "Test Stages"
        PreEpisode["PreEpisodeStage<br/>:34"]
        PostAct["PostActStage<br/>:25"]
        PostEpisode["PostEpisodeStage<br/>:41"]
    end
    
    subgraph "Testing Interface"
        AbstractHook["AbstractHook<br/>Base Interface"]
        BaseOperators["Base.push!<br/>Base.getindex<br/>:20-21"]
    end
    
    TotalRewardHook --> CircularBuffer
    TotalRewardHook --> StageHandlers
    StageHandlers --> PreEpisode
    StageHandlers --> PostAct
    StageHandlers --> PostEpisode
    TotalRewardHook --> AbstractHook
    TotalRewardHook --> BaseOperators
```

**Sources:** [src/ReinforcementLearningFarm/src/hooks/total_reward_per_last_n_episodes.jl:1-46](), [src/ReinforcementLearningFarm/test/runtests.jl:1-22]()

## CI/CD Pipeline Architecture

The project uses a dual CI/CD approach with GitHub Actions for standard testing and Buildkite for GPU-accelerated testing.

### GitHub Actions Workflow

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>ci.yml:3-11"]
        Push["Push to main<br/>ci.yml:12-15"]
        Dispatch["Manual Dispatch<br/>ci.yml:16"]
    end
    
    subgraph "Test Jobs"
        RLBase_Job["test-RLBase<br/>ci.yml:18-58"]
        RLCore_Job["test-RLCore<br/>ci.yml:59-104"]
        RLFarm_Job["test-RLFarm<br/>ci.yml:105-151"]
        RLEnvs_Job["test-RLEnvs<br/>ci.yml:152-199"]
        Docs_Job["docs<br/>ci.yml:200-247"]
    end
    
    subgraph "Test Matrix"
        Julia1["Julia 1.x"]
        Ubuntu["ubuntu-latest"]
        MacOS["macOS-latest"]
        X64["x64 architecture"]
    end
    
    subgraph "Changed Files Detection"
        RLBase_Changes["RLBase Changes<br/>ci.yml:43-47"]
        RLCore_Changes["RLCore Changes<br/>ci.yml:84-89"]
        RLFarm_Changes["RLFarm Changes<br/>ci.yml:130-136"]
        RLEnvs_Changes["RLEnvs Changes<br/>ci.yml:177-184"]
    end
    
    subgraph "Coverage & Deploy"
        Coverage["codecov/codecov-action<br/>ci.yml:58"]
        GHPages["peaceiris/actions-gh-pages<br/>ci.yml:240-247"]
    end
    
    PR --> RLBase_Job
    PR --> RLCore_Job
    PR --> RLFarm_Job
    PR --> RLEnvs_Job
    Push --> Docs_Job
    
    RLBase_Job --> RLBase_Changes
    RLCore_Job --> RLCore_Changes
    RLFarm_Job --> RLFarm_Changes
    RLEnvs_Job --> RLEnvs_Changes
    
    RLBase_Job --> Julia1
    RLBase_Job --> Ubuntu
    RLBase_Job --> MacOS
    RLBase_Job --> X64
    
    RLBase_Job --> Coverage
    RLCore_Job --> Coverage
    RLFarm_Job --> Coverage
    RLEnvs_Job --> Coverage
    
    Docs_Job --> GHPages
```

The CI pipeline implements intelligent change detection using `tj-actions/changed-files@v42` to only run tests for modified packages. Each job sets up the complete development environment by developing all interdependent packages as shown in [.github/workflows/ci.yml:94-99]().

### Buildkite GPU Pipeline

```mermaid
graph LR
    subgraph "GPU Testing Pipeline"
        RLCore_GPU["RLCore GPU<br/>pipeline.yml:5-28"]
        RLFarm_GPU["RLFarm GPU<br/>pipeline.yml:29-60"]
    end
    
    subgraph "GPU Infrastructure"
        JuliaGPU_Queue["juliagpu Queue<br/>pipeline.yml:25"]
        CUDA_Wildcard["cuda: '*'<br/>pipeline.yml:26"]
        JuliaCI_Plugin["JuliaCI/julia#v1<br/>pipeline.yml:7"]
        Coverage_Plugin["JuliaCI/julia-coverage#v1<br/>pipeline.yml:33-35"]
    end
    
    subgraph "Test Conditions"
        SkipCondition["!~ /\\[skip tests\\]/<br/>pipeline.yml:27"]
        Timeout["60 minute timeout<br/>pipeline.yml:28"]
    end
    
    subgraph "Package Development"
        DevSetup["Pkg.develop Chain<br/>pipeline.yml:15-19"]
        TestExecution["Pkg.test with coverage<br/>pipeline.yml:22"]
    end
    
    RLCore_GPU --> JuliaGPU_Queue
    RLFarm_GPU --> JuliaGPU_Queue
    RLCore_GPU --> CUDA_Wildcard
    RLFarm_GPU --> CUDA_Wildcard
    
    RLCore_GPU --> JuliaCI_Plugin
    RLFarm_GPU --> Coverage_Plugin
    
    RLCore_GPU --> SkipCondition
    RLFarm_GPU --> SkipCondition
    RLCore_GPU --> Timeout
    RLFarm_GPU --> Timeout
    
    RLCore_GPU --> DevSetup
    RLFarm_GPU --> DevSetup
    DevSetup --> TestExecution
```

**Sources:** [.github/workflows/ci.yml:1-248](), [.buildkite/pipeline.yml:1-61]()

## Documentation System

The documentation system combines Documenter.jl for API documentation with Franklin.jl for the homepage, creating a comprehensive documentation experience.

### Documentation Build Process

```mermaid
graph TB
    subgraph "Documentation Sources"
        README["README.md<br/>Root README"]
        DocsSrc["docs/src/<br/>Manual Content"]
        Guides["docs/src/guides/<br/>How-to Guides"]
        API_Docs["Inline Docstrings<br/>Source Code"]
    end
    
    subgraph "Build Tools"
        Documenter["Documenter.jl<br/>make.jl:2"]
        Franklin["Franklin.jl<br/>Homepage Builder"]
        DemoCards["DemoCards.jl<br/>make.jl:4"]
        NodeJS["NodeJS.jl<br/>Syntax Highlighting"]
    end
    
    subgraph "Build Process"
        ReadmeTransform["README Transform<br/>make.jl:6-13"]
        MakeDocsCall["makedocs()<br/>make.jl:20-50"]
        FranklinBuild["Franklin Build<br/>ci.yml:211-226"]
        SiteAssembly["Site Assembly<br/>ci.yml:238"]
    end
    
    subgraph "Output"
        DocsHTML["docs/build/<br/>API Documentation"]
        HomepageHTML["homepage/__site/<br/>Franklin Site"]
        DeployedSite["JuliaReinforcementLearning.github.io<br/>Final Site"]
    end
    
    README --> ReadmeTransform
    DocsSrc --> MakeDocsCall
    Guides --> MakeDocsCall
    API_Docs --> MakeDocsCall
    
    ReadmeTransform --> MakeDocsCall
    Documenter --> MakeDocsCall
    DemoCards --> MakeDocsCall
    
    Franklin --> FranklinBuild
    NodeJS --> FranklinBuild
    
    MakeDocsCall --> DocsHTML
    FranklinBuild --> HomepageHTML
    DocsHTML --> SiteAssembly
    HomepageHTML --> SiteAssembly
    SiteAssembly --> DeployedSite
```

The documentation build process transforms the root README.md by replacing HTML comment markers as shown in [docs/make.jl:6-13](). The `makedocs()` function configuration includes all major packages in the ecosystem and enables link checking unless explicitly skipped.

### Documentation Structure

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `Documenter.jl` | API documentation generation | [docs/make.jl:20-50]() |
| `Franklin.jl` | Homepage static site generation | [docs/homepage/Project.toml]() |
| `DemoCards.jl` | Interactive examples and tutorials | [docs/make.jl:4]() |
| Navigation | Site navigation structure | [docs/homepage/_layout/nav.html:1-36]() |
| Assets | Custom CSS and favicon | [docs/make.jl:15-18]() |

**Sources:** [docs/make.jl:1-52](), [docs/Project.toml:1-29](), [docs/homepage/Project.toml:1-11](), [docs/homepage/_layout/nav.html:1-36]()

## Development Setup

The development environment setup follows Julia's standard package development practices with specific considerations for the modular architecture.

### Package Development Workflow

```mermaid
graph TB
    subgraph "Local Development"
        Clone["git clone<br/>Repository"]
        PkgDev["Pkg.develop<br/>Local Packages"]
        TestLocal["Pkg.test<br/>Individual Packages"]
    end
    
    subgraph "Package Dependencies"
        RLBase_Dev["Pkg.develop ReinforcementLearningBase<br/>ci.yml:53"]
        RLCore_Dev["Pkg.develop ReinforcementLearningCore<br/>ci.yml:96"]
        RLEnvs_Dev["Pkg.develop ReinforcementLearningEnvironments<br/>ci.yml:97"]
        Meta_Dev["Pkg.develop ReinforcementLearning<br/>ci.yml:98"]
        RLFarm_Dev["Pkg.develop ReinforcementLearningFarm<br/>ci.yml:99"]
    end
    
    subgraph "Version Compatibility"
        Julia16["Julia 1.6+<br/>Project.toml:17"]
        Base_Compat["RLBase 0.13<br/>Project.toml:14"]
        Core_Compat["RLCore 0.15<br/>Project.toml:15"]
        Envs_Compat["RLEnvs 0.9<br/>Project.toml:16"]
    end
    
    subgraph "Development Tools"
        Test_Framework["Test.jl<br/>Testing"]
        Coverage["julia-processcoverage<br/>Coverage Analysis"]
        GPU_Support["CUDA.jl/Metal.jl<br/>GPU Development"]
    end
    
    Clone --> PkgDev
    PkgDev --> RLBase_Dev
    RLBase_Dev --> RLCore_Dev
    RLCore_Dev --> RLEnvs_Dev
    RLEnvs_Dev --> Meta_Dev
    Meta_Dev --> RLFarm_Dev
    
    PkgDev --> Julia16
    Julia16 --> Base_Compat
    Base_Compat --> Core_Compat
    Core_Compat --> Envs_Compat
    
    TestLocal --> Test_Framework
    TestLocal --> Coverage
    TestLocal --> GPU_Support
```

### Project Configuration

The meta-package structure requires careful dependency management across the ecosystem. The root [Project.toml:1-24]() defines the core dependencies and compatibility constraints, while individual packages maintain their own dependencies in their respective `Project.toml` files.

Key development dependencies include:

| Package | Purpose | Version Constraint |
|---------|---------|-------------------|
| `ReinforcementLearningBase` | Core abstractions | `0.13` |
| `ReinforcementLearningCore` | Implementation framework | `0.15` |
| `ReinforcementLearningEnvironments` | Environment ecosystem | `0.9` |
| `Test.jl` | Testing framework | Standard library |
| `CUDA.jl`/`Metal.jl` | GPU support | Optional extras |

### GPU Development Environment

For GPU-accelerated development, the framework supports both CUDA and Metal backends through conditional configuration:

```mermaid
graph LR
    subgraph "GPU Backend Selection"
        Platform_Check["Sys.isapple()<br/>runtests.jl:4"]
        Metal_Config["Metal Backend<br/>runtests.jl:5-8"]
        CUDA_Config["CUDA Backend<br/>runtests.jl:10-12"]
    end
    
    subgraph "Configuration Tools"
        Preferences_Set["set_preferences!<br/>runtests.jl:6"]
        Flux_UUID["Flux GPU Backend<br/>runtests.jl:5"]
        CUDA_Settings["CUDA.allowscalar(false)<br/>runtests.jl:11"]
    end
    
    Platform_Check --> Metal_Config
    Platform_Check --> CUDA_Config
    Metal_Config --> Preferences_Set
    Metal_Config --> Flux_UUID
    CUDA_Config --> CUDA_Settings
```

**Sources:** [Project.toml:1-24](), [src/ReinforcementLearningBase/Project.toml:1-31](), [src/ReinforcementLearningFarm/Project.toml:1-32](), [src/ReinforcementLearningFarm/test/runtests.jl:1-22]()

---

