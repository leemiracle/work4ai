<!-- source: DeepWiki mcp.deepwiki.com · repo carla-rl-gym/carla-rl · page 6 Benchmarking System · fetched 2026-12-07 -->

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/driving_benchmark/__init__.py](client/build/lib/carla/driving_benchmark/__init__.py)

</details>



## Purpose and Scope

The Benchmarking System provides a standardized framework for evaluating reinforcement learning agent performance in autonomous driving scenarios within the CARLA simulator. This system defines experimental protocols, executes systematic testing across multiple scenarios, and collects comprehensive performance metrics.

The benchmarking system serves as the evaluation layer between trained agents and the CARLA simulation environment. For detailed information about specific agents being benchmarked, see [Reinforcement Learning Agents](#4). For CARLA integration details, see [CARLA Integration](#5). For configuration of benchmark experiments, see [Configuration Management](#7).

This document covers the high-level architecture and data flow of the benchmarking system. For implementation details of the benchmark execution engine, see [Benchmark Runner](#6.1). For specific experiment configurations, see [Experiment Suites](#6.2). For performance analysis methods, see [Performance Metrics](#6.3).

## System Architecture

The benchmarking system follows a modular architecture that separates experiment definition, execution, and analysis into distinct components.

### Core Components Overview

```mermaid
graph TB
    subgraph "Experiment Definition Layer"
        ES["ExperimentSuite<br/>(Abstract Base)"]
        BES["BasicExperimentSuite"]
        CORL["CoRL2017"]
        EXP["Experiment<br/>(Individual Task)"]
        CS["CarlaSettings<br/>(Environment Config)"]
    end
    
    subgraph "Execution Layer"
        DB["DrivingBenchmark<br/>(Main Runner)"]
        RDB["run_driving_benchmark<br/>(Entry Point)"]
        REC["Recording<br/>(Data Logger)"]
        PLAN["Planner<br/>(Navigation)"]
    end
    
    subgraph "Agent Integration"
        AGENT["Agent Interface<br/>(Under Test)"]
        CC["CarlaClient<br/>(Communication)"]
    end
    
    subgraph "Output Layer"
        METRICS["Performance Metrics"]
        CSV["CSV Reports<br/>(summary.csv, measurements.csv)"]
        LOGS["Execution Logs"]
    end
    
    ES --> BES
    ES --> CORL
    BES --> EXP
    CORL --> EXP
    EXP --> CS
    
    RDB --> DB
    DB --> ES
    DB --> REC
    DB --> PLAN
    DB --> AGENT
    DB --> CC
    
    REC --> CSV
    REC --> LOGS
    CSV --> METRICS
```

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:1-2]()

### Benchmarking Data Flow

The benchmarking system orchestrates the execution of multiple driving scenarios and collects comprehensive performance data through a structured pipeline.

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant RDB as "run_driving_benchmark"
    participant DB as "DrivingBenchmark"
    participant ES as "ExperimentSuite"
    participant Agent as "Agent Under Test"
    participant Client as "CarlaClient"
    participant Server as "CARLA Server"
    participant Rec as "Recording"
    
    User->>RDB: "Execute benchmark"
    RDB->>DB: "Initialize with agent and suite"
    DB->>ES: "Get experiment list"
    ES->>DB: "Return experiments with settings"
    
    loop "For Each Experiment"
        DB->>Client: "Load experiment settings"
        Client->>Server: "Configure environment"
        Server->>Client: "Environment ready"
        
        loop "For Each Episode in Experiment"
            DB->>Server: "Start new episode"
            Server->>DB: "Episode initialized"
            
            loop "Episode Steps"
                Server->>Client: "Send sensor data + measurements"
                Client->>Agent: "Forward observations"
                Agent->>Client: "Return action"
                Client->>Server: "Send vehicle control"
                
                DB->>Rec: "Log step data"
            end
            
            DB->>Rec: "Log episode results"
        end
        
        DB->>Rec: "Log experiment summary"
    end
    
    DB->>Rec: "Generate final reports"
    Rec->>User: "CSV files and metrics"
```

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:1]()

## Experiment Definition Framework

The benchmarking system uses a hierarchical structure to define test scenarios, allowing for systematic evaluation across different driving conditions and tasks.

### Experiment Hierarchy

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `ExperimentSuite` | Defines collection of related experiments | Abstract base class |
| `Experiment` | Individual driving task/scenario | Start/end positions, weather, traffic |
| `CarlaSettings` | Environment parameters | Weather, traffic density, sensor setup |

The system supports multiple experiment suite types:

- **BasicExperimentSuite**: Fundamental driving scenarios for initial agent evaluation
- **CoRL2017**: Standard benchmark suite from the Conference on Robot Learning 2017
- **Custom Suites**: User-defined experiment collections for specific research needs

## Data Collection and Recording

The `Recording` component captures comprehensive data during benchmark execution, enabling detailed performance analysis and reproducibility.

### Data Collection Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        SENS["Sensor Data<br/>(Cameras, LIDAR)"]
        MEAS["Measurements<br/>(Speed, Location, etc.)"]
        CTRL["Control Commands<br/>(Steering, Throttle, Brake)"]
        META["Episode Metadata<br/>(Weather, Traffic, Task)"]
    end
    
    subgraph "Recording System"
        REC["Recording<br/>(Data Logger)"]
        STEP["Step Recorder"]
        EP["Episode Recorder"]
        EXP["Experiment Recorder"]
    end
    
    subgraph "Output Files"
        SUMM["summary.csv<br/>(High-level Results)"]
        DETAIL["measurements.csv<br/>(Detailed Timesteps)"]
        LOG["benchmark.log<br/>(Execution Log)"]
    end
    
    SENS --> REC
    MEAS --> REC
    CTRL --> REC
    META --> REC
    
    REC --> STEP
    REC --> EP
    REC --> EXP
    
    STEP --> DETAIL
    EP --> SUMM
    EXP --> LOG
```

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:2]()

## Integration with Agent Framework

The benchmarking system provides a standardized interface for evaluating any agent that implements the base agent protocol, ensuring consistent evaluation methodology across different RL algorithms.

### Agent Integration Flow

```mermaid
graph LR
    subgraph "Agent Types"
        A2C["A2CCarla"]
        PPO["PPOCarla"]
        FWD["ForwardCarla"]
        CUSTOM["Custom Agent"]
    end
    
    subgraph "Benchmark Interface"
        AI["Agent Interface<br/>(run_step)"]
        DB["DrivingBenchmark"]
    end
    
    subgraph "Evaluation Pipeline"
        INIT["Initialize Agent"]
        EXEC["Execute Scenarios"]
        EVAL["Evaluate Performance"]
    end
    
    A2C --> AI
    PPO --> AI
    FWD --> AI
    CUSTOM --> AI
    
    AI --> DB
    
    DB --> INIT
    INIT --> EXEC
    EXEC --> EVAL
```

The benchmarking system abstracts away the differences between agent implementations, allowing fair comparison across:
- Different RL algorithms (A2C, PPO)
- Baseline approaches (Forward Agent)
- Custom research implementations

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:1-2]()

## System Integration Points

The benchmarking system serves as a central coordination point between multiple subsystems:

- **Agent Framework**: Receives agents for evaluation through standardized interface
- **CARLA Client**: Manages simulation environment and episode execution
- **Configuration System**: Loads experiment definitions and environment settings
- **Logging Infrastructure**: Outputs structured performance data for analysis

This modular design enables researchers to evaluate new agents against established benchmarks while maintaining experimental rigor and reproducibility.

---

