<!-- source: DeepWiki mcp.deepwiki.com · repo ucaiado/rl_trading · page 5 Development and Deployment · fetched 2026-12-07 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.md](LICENSE.md)
- [NOTES.md](NOTES.md)
- [contributors.txt](contributors.txt)
- [requirements.txt](requirements.txt)

</details>



This document covers the development environment setup, dependency management, and deployment considerations for the rl_trading reinforcement learning trading system. It includes specific guidance for Domino Data Lab integration, which is used for parallelized execution of trading simulations.

For information about running simulations, see [Running Simulations](#2.1). For details about the core framework architecture, see [market_gym Package](#3).

## Development Environment Setup

The rl_trading system is designed as a Python package with minimal external dependencies and specific integration points for cloud-based execution platforms.

### Dependencies

The system has a minimal dependency footprint, requiring only essential packages for data structure operations:

| Package | Version | Purpose |
|---------|---------|---------|
| bintrees | 2.0.2 | Binary tree data structures for order book management |

The lightweight dependency structure allows for easy deployment across different environments and reduces potential version conflicts.

**Sources:** [requirements.txt:1]()

### Directory Structure and File Management

The development environment includes specific file management patterns designed for both local development and cloud deployment:

```mermaid
graph TB
    subgraph "Local Development"
        SRC["Source Code"]
        DATA["data/"]
        TEMP["data/temp/"]
        PREPROC["data/preprocessed/"]
    end
    
    subgraph "Version Control (.gitignore)"
        IGNORED["Ignored Files"]
        PYCACHE["__pycache__/"]
        BIGDATA["*.big-data"]
        DATAFILES["datafiles/"]
    end
    
    subgraph "Domino Integration"
        DOMINOBLOBS[".domino/blobs/"]
        DOMINOREPO[".domino/repo/"]
        RESULTS["results/"]
        STATS["dominostats.json"]
    end
    
    SRC --> IGNORED
    DATA --> IGNORED
    TEMP --> PREPROC
    DOMINOBLOBS --> IGNORED
    DOMINOREPO --> IGNORED
    RESULTS --> IGNORED
    
    classDef ignored fill:#ffcccc,stroke:#ff0000
    classDef domino fill:#ccffcc,stroke:#00ff00
    classDef local fill:#ccccff,stroke:#0000ff
    
    class IGNORED,PYCACHE,BIGDATA,DATAFILES,DOMINOBLOBS,DOMINOREPO,RESULTS,STATS ignored
    class SRC,DATA,TEMP,PREPROC local
```

**Directory Management Patterns:**

- **Source Code**: Core Python packages (`market_sim`, `market_gym`) are tracked in version control
- **Data Directories**: Large data files are excluded from version control but preserved locally
- **Domino Integration**: Cloud platform files are automatically ignored to prevent sync conflicts

**Sources:** [.gitignore:1-120]()

## Domino Data Lab Integration

The system is specifically designed for deployment on Domino Data Lab, a cloud-based data science platform that enables parallelized execution of trading simulations.

### File Synchronization Workflow

```mermaid
sequenceDiagram
    participant DEV as "Local Development"
    participant GIT as "Git Repository"
    participant DOMINO as "Domino Data Lab"
    participant EXEC as "Execution Environment"
    
    DEV->>GIT: "Commit source code changes"
    GIT->>DOMINO: "Sync repository"
    DOMINO->>DOMINO: "Create execution snapshot"
    DOMINO->>EXEC: "Launch parallel simulations"
    EXEC->>DOMINO: "Generate results"
    DOMINO->>DEV: "Sync results (with -theirs suffix)"
    
    Note over DOMINO,DEV: "Conflicting files get '-theirs.' suffix"
    DEV->>DEV: "Clean up sync artifacts"
```

**Sync Artifact Management:**

When Domino syncs execution results back to the local environment, conflicting files receive a `-theirs.` suffix. The recommended cleanup procedure is:

```bash
find . -name "*-theirs.*" -type f -delete
```

This command removes all Domino-generated file conflicts, preserving the local development state.

**Sources:** [NOTES.md:1-7]()

### Domino Configuration Patterns

The `.gitignore` configuration includes specific patterns for Domino integration:

| Pattern | Purpose |
|---------|---------|
| `.domino/blobs/` | Binary data storage |
| `.domino/repo/` | Repository snapshots |
| `.dominoignore` | Domino-specific ignore rules |
| `.dominoresults` | Execution results metadata |
| `dominostats.json` | Performance statistics |
| `results/` | Simulation output directory |

**Sources:** [.gitignore:18-30]()

## Development Workflow

### Local Development Setup

```mermaid
graph LR
    subgraph "Development Environment"
        CLONE["git clone repository"]
        DEPS["pip install -r requirements.txt"]
        DATA_PREP["Prepare market data"]
        CONFIG["Configure simulation parameters"]
    end
    
    subgraph "Testing"
        LOCAL_TEST["python -m market_sim.agent"]
        VALIDATE["Validate results"]
        DEBUG["Debug issues"]
    end
    
    subgraph "Cloud Deployment"
        COMMIT["git commit changes"]
        SYNC["Sync to Domino"]
        PARALLEL["Launch parallel runs"]
        RESULTS["Collect results"]
    end
    
    CLONE --> DEPS
    DEPS --> DATA_PREP
    DATA_PREP --> CONFIG
    CONFIG --> LOCAL_TEST
    LOCAL_TEST --> VALIDATE
    VALIDATE --> DEBUG
    DEBUG --> LOCAL_TEST
    VALIDATE --> COMMIT
    COMMIT --> SYNC
    SYNC --> PARALLEL
    PARALLEL --> RESULTS
```

**Development Steps:**

1. **Environment Setup**: Clone repository and install minimal dependencies
2. **Data Preparation**: Use preprocessing scripts to prepare market data files
3. **Local Testing**: Run simulations locally using `market_sim.agent` entry point
4. **Cloud Deployment**: Commit changes and sync to Domino for parallel execution

**Sources:** [requirements.txt:1](), [NOTES.md:1-7]()

### File Management Best Practices

```mermaid
graph TD
    subgraph "Tracked Files"
        SOURCE["Python source code"]
        CONFIG["Configuration files"]
        DOCS["Documentation"]
        TESTS["Test scripts"]
    end
    
    subgraph "Ignored Files"
        COMPILED["Compiled Python (__pycache__)"]
        DATA_BIG["Large data files (*.big-data)"]
        DOMINO_FILES["Domino artifacts"]
        BUILD["Build artifacts"]
        LOGS["Log files (*.log)"]
    end
    
    SOURCE --> COMPILED
    CONFIG --> BUILD
    DATA_BIG --> DOMINO_FILES
    DOCS --> BUILD
    
    classDef tracked fill:#ccffcc
    classDef ignored fill:#ffcccc
    
    class SOURCE,CONFIG,DOCS,TESTS tracked
    class COMPILED,DATA_BIG,DOMINO_FILES,BUILD,LOGS ignored
```

The version control strategy separates source code (tracked) from generated artifacts and large data files (ignored), enabling efficient development while supporting cloud-based data processing.

**Sources:** [.gitignore:1-120]()

## Deployment Considerations

### Platform Requirements

The system is designed for deployment across multiple environments:

- **Local Development**: Standard Python environment with minimal dependencies
- **Domino Data Lab**: Cloud-based parallel execution platform
- **Production**: Configurable for various cloud or on-premises deployments

### Scalability Architecture

```mermaid
graph TB
    subgraph "Single Instance Execution"
        SINGLE_SIM["market_sim.agent"]
        SINGLE_ENV["YieldCrvEnv/StcknOptEnv"]
        SINGLE_AGENT["QLearningAgent"]
    end
    
    subgraph "Parallel Execution (Domino)"
        PARALLEL_SIM1["Simulation Instance 1"]
        PARALLEL_SIM2["Simulation Instance 2"]
        PARALLEL_SIMN["Simulation Instance N"]
        AGGREGATOR["Results Aggregation"]
    end
    
    subgraph "Data Management"
        SHARED_DATA["Shared Market Data"]
        INDIVIDUAL_RESULTS["Individual Results"]
        COMBINED_ANALYSIS["Combined Analysis"]
    end
    
    SINGLE_SIM --> PARALLEL_SIM1
    SINGLE_SIM --> PARALLEL_SIM2
    SINGLE_SIM --> PARALLEL_SIMN
    
    SHARED_DATA --> PARALLEL_SIM1
    SHARED_DATA --> PARALLEL_SIM2
    SHARED_DATA --> PARALLEL_SIMN
    
    PARALLEL_SIM1 --> AGGREGATOR
    PARALLEL_SIM2 --> AGGREGATOR
    PARALLEL_SIMN --> AGGREGATOR
    
    AGGREGATOR --> INDIVIDUAL_RESULTS
    INDIVIDUAL_RESULTS --> COMBINED_ANALYSIS
```

The architecture supports horizontal scaling through independent simulation instances that share common market data but generate separate result sets for statistical analysis.

**Sources:** [NOTES.md:4]()

### Licensing

The project is released under the Apache License 2.0, allowing for both commercial and non-commercial use with attribution requirements.

| License Component | Requirement |
|-------------------|-------------|
| Usage | Permitted for any purpose |
| Modification | Permitted with change documentation |
| Distribution | Must include license and copyright notice |
| Attribution | Copyright © 2017 Uirá Caiado de Castro |

**Sources:** [LICENSE.md:1-202](), [contributors.txt:1-2]()

## Troubleshooting

### Common Domino Issues

**File Sync Conflicts**: When Domino creates snapshots and syncs results, duplicate files with `-theirs.` suffix may appear. Use the cleanup command provided in the development notes.

**Large File Management**: The `.gitignore` configuration excludes large data files to prevent repository bloat. Ensure data files are properly staged in designated directories.

**Dependency Isolation**: The minimal dependency structure reduces conflicts, but ensure `bintrees==2.0.2` is available in the execution environment.

**Sources:** [NOTES.md:1-7](), [.gitignore:18-30](), [requirements.txt:1]()