<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 8 Supporting Infrastructure · fetched 2026-11-13 -->

# Supporting Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nsml.py](nsml.py)
- [replay_mineral.py](replay_mineral.py)
- [replays/mineral1.SC2Replay](replays/mineral1.SC2Replay)

</details>



This documentation covers the supporting tools, utilities, and development infrastructure that enable the pysc2-examples framework to function effectively. This includes cloud platform integration, replay analysis tools, data processing pipelines, and development environment utilities. For information about the core training algorithms, see [RL Algorithms](#4). For environment integration details, see [Environment Integration](#5).

## Overview

The supporting infrastructure provides essential capabilities for data processing, cloud integration, and development workflow management. The system processes StarCraft II replay files to extract training data, integrates with cloud training platforms, and provides utilities for development and debugging.

```mermaid
graph TD
    subgraph "Data Processing"
        RF["Replay Files<br/>(*.SC2Replay)"] --> RP["replay_mineral.py<br/>Replay Processor"]
        RP --> TD["Trajectory Data<br/>(JSON)"]
        RP --> RS["Replay Statistics<br/>Performance Metrics"]
    end
    
    subgraph "Cloud Integration"
        NSML["nsml.py<br/>NSML Interface"] --> CP["Cloud Platform<br/>Training Services"]
        TD --> NSML
        RS --> NSML
    end
    
    subgraph "Development Tools"
        DU["Development Utilities<br/>Debug & Analysis"] --> RP
        CT["Configuration Tools<br/>Environment Setup"] --> NSML
    end
    
    subgraph "Training Pipeline"
        TD --> TA["Training Algorithms<br/>A2C, DQN"]
        RS --> TA
    end
    
    style RF fill:#f9f9f9
    style TD fill:#e8f5e8
    style CP fill:#e3f2fd
    style TA fill:#fff3e0
```

**Sources:** [replay_mineral.py:1-448](), [nsml.py:1-8](), [replays/mineral1.SC2Replay:1-10]()

## NSML Integration

The NSML (Naver Smart Machine Learning) integration provides compatibility with cloud-based machine learning platforms. The integration is implemented through a lightweight wrapper that provides standard interfaces for model management and experiment tracking.

### NSML Interface Implementation

```mermaid
graph LR
    subgraph "NSML Interface"
        NR["nsml.report()"] --> ME["Metric Reporting<br/>Training Progress"]
        NB["nsml.bind()"] --> MM["Model Management<br/>Save/Load Hooks"]
        NS["nsml.save()"] --> MP["Model Persistence<br/>Checkpoint Storage"]
    end
    
    subgraph "Training Integration"
        TA["Training Algorithm"] --> NR
        TA --> NB
        TA --> NS
    end
    
    subgraph "Cloud Platform"
        ME --> CP["Cloud Dashboard<br/>Experiment Tracking"]
        MM --> CS["Cloud Storage<br/>Model Repository"]
        MP --> CS
    end
```

The NSML module provides three core functions:

| Function | Purpose | Usage Context |
|----------|---------|---------------|
| `report()` | Report training metrics and progress | Called during training loops |
| `bind()` | Register model save/load callbacks | Called during initialization |
| `save()` | Trigger model checkpoint saving | Called at training milestones |

**Sources:** [nsml.py:1-8]()

## Replay Processing and Data Analysis

The replay processing system extracts training data and statistics from StarCraft II replay files. This system supports parallel processing and comprehensive data extraction for machine learning training.

### Replay Processing Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        RQ["ReplayQueue<br/>multiprocessing.JoinableQueue"] --> RP["ReplayProcessor<br/>Process Workers"]
        RF["Replay Files<br/>*.SC2Replay"] --> RQ
    end
    
    subgraph "Processing Pipeline"
        RP --> SC2["SC2 Controller<br/>Game Interface"]
        SC2 --> OBS["Observation Processing<br/>Feature Extraction"]
        OBS --> ACT["Action Analysis<br/>Ability & Movement"]
        ACT --> STATS["Statistics Collection<br/>ReplayStats"]
    end
    
    subgraph "Output Generation"
        STATS --> SQ["StatsQueue<br/>Aggregation"]
        OBS --> TD["Trajectory Data<br/>JSON Format"]
        SQ --> SP["StatsPrinter<br/>Threading"]
        SP --> OUT["Output Files<br/>trajectories/*.json"]
    end
    
    subgraph "Data Structures"
        STATS --> RS["ReplayStats<br/>Aggregated Metrics"]
        STATS --> PS["ProcessStats<br/>Worker Status"]
    end
```

### Key Processing Components

#### ReplayProcessor Class
The `ReplayProcessor` handles individual replay file processing with multiprocessing support:

```mermaid
graph LR
    subgraph "ReplayProcessor Lifecycle"
        INIT["__init__<br/>Process Setup"] --> RUN["run()<br/>Main Loop"]
        RUN --> PR["process_replay()<br/>Single Replay"]
        PR --> OBS["Observation Loop<br/>Step Processing"]
        OBS --> ACT["Action Analysis<br/>Feature Extraction"]
        ACT --> STATS["Statistics Update<br/>Data Accumulation"]
    end
```

#### Data Extraction Pipeline
The system extracts multiple types of data from replay observations:

| Data Type | Source | Purpose |
|-----------|--------|---------|
| Mineral Maps | `obs_trans['screen'][5]` | Environment state tracking |
| Player Actions | `obs.actions` | Behavioral analysis |
| Unit Commands | `act_fl.unit_command` | Movement and ability usage |
| Control Groups | `action.action_ui.control_group` | Player strategy analysis |
| Reward Signals | `obs_trans['player'][1]` | Performance metrics |

**Sources:** [replay_mineral.py:173-359](), [replay_mineral.py:70-132](), [replay_mineral.py:247-359]()

### Statistics and Metrics Collection

The system maintains comprehensive statistics about replay processing and game analysis:

```mermaid
graph TD
    subgraph "ReplayStats Collection"
        BS["Basic Stats<br/>replays, steps, camera_move"] --> AD["Action Data<br/>select_pt, select_rect, control_group"]
        AD --> GD["Game Data<br/>maps, races, unit_ids"]
        GD --> AB["Abilities<br/>valid_abilities, made_abilities"]
        AB --> AC["Actions<br/>valid_actions, made_actions"]
        AC --> ER["Error Tracking<br/>crashing_replays, invalid_replays"]
    end
    
    subgraph "Data Aggregation"
        MS["merge()<br/>Combine Statistics"] --> AD
        MS --> GD
        MS --> AB
        MS --> AC
    end
    
    subgraph "Output Format"
        ER --> STR["__str__()<br/>Human Readable"]
        STR --> PRINT["Console Output<br/>Progress Reports"]
    end
```

**Sources:** [replay_mineral.py:70-132](), [replay_mineral.py:361-399]()

## Development Tools and Utilities

### Configuration and Environment Setup

The system provides flexible configuration through command-line flags and environment variables:

| Flag | Default | Purpose |
|------|---------|---------|
| `--parallel` | 1 | Number of parallel processing instances |
| `--step_mul` | 8 | Game steps per observation |
| `--replays` | `replays/mineral1.SC2Replay` | Path to replay files |

### Interface Configuration

The replay processor uses standardized interface settings for consistent data extraction:

```python
size = point.Point(32, 32)
interface = sc_pb.InterfaceOptions(
    raw=True, 
    score=False,
    feature_layer=sc_pb.SpatialCameraSetup(width=24)
)
```

### Multiprocessing Architecture

```mermaid
graph TD
    subgraph "Main Process"
        MAIN["main()<br/>Orchestrator"] --> RQF["ReplayQueueFiller<br/>Thread"]
        MAIN --> SP["StatsPrinter<br/>Thread"]
        MAIN --> WM["Worker Management<br/>Process Creation"]
    end
    
    subgraph "Worker Processes"
        WM --> RP1["ReplayProcessor 0<br/>Process"]
        WM --> RP2["ReplayProcessor 1<br/>Process"]
        WM --> RPN["ReplayProcessor N<br/>Process"]
    end
    
    subgraph "Communication"
        RQF --> RQ["ReplayQueue<br/>JoinableQueue"]
        RP1 --> SQ["StatsQueue<br/>Queue"]
        RP2 --> SQ
        RPN --> SQ
        SQ --> SP
    end
```

**Sources:** [replay_mineral.py:407-447](), [replay_mineral.py:57-63](), [replay_mineral.py:361-399]()

### Error Handling and Monitoring

The system includes comprehensive error tracking and process monitoring:

- **Process Health Monitoring**: Each worker reports status through `ProcessStats`
- **Replay Validation**: Checks for corrupt or invalid replay files  
- **Exception Handling**: Graceful handling of connection and protocol errors
- **Progress Reporting**: Real-time statistics printing every 10 seconds

**Sources:** [replay_mineral.py:134-155](), [replay_mineral.py:157-171](), [replay_mineral.py:232-237]()

---

