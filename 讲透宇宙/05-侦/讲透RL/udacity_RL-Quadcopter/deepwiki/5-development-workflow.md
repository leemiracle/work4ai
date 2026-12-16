<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/RL-Quadcopter · page 5 Development Workflow · fetched 2026-12-07 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [quad_controller_rl/notebooks/RL-Quadcopter.ipynb](quad_controller_rl/notebooks/RL-Quadcopter.ipynb)
- [quad_controller_rl/notebooks/images/quadcopter_tumble.mp4](quad_controller_rl/notebooks/images/quadcopter_tumble.mp4)
- [quad_controller_rl/src/quad_controller_rl/util.py](quad_controller_rl/src/quad_controller_rl/util.py)

</details>



## Purpose and Scope

This document describes the development workflow for creating and iterating on reinforcement learning agents and tasks within the RL-Quadcopter system. It covers the complete cycle from initial development through experimentation and analysis.

For information about specific utility functions and development tools, see [Utilities and Tools](#5.1). For details on the ROS integration and launch configuration, see [ROS Integration](#4).

## Development Cycle Overview

The development workflow follows a structured cycle that integrates code development, experimentation, and analysis:

```mermaid
flowchart TD
    subgraph "Setup Phase"
        SetupVM["Setup VM Environment<br/>RoboVM_V2.1.0"]
        InstallDeps["Install Dependencies<br/>requirements.txt"]
        ConfigNetwork["Configure Network<br/>ros_settings.txt"]
        TestConnection["Test ROS Connection<br/>roscore + DroneSim"]
    end
    
    subgraph "Development Phase"
        CreateAgent["Create Agent Class<br/>agents/my_agent.py"]
        CreateTask["Create Task Class<br/>tasks/my_task.py"]
        UpdateInits["Update __init__.py<br/>Import Registration"]
        JupyterDev["Jupyter Development<br/>RL-Quadcopter.ipynb"]
        BuildSystem["Build ROS Package<br/>catkin_make"]
    end
    
    subgraph "Execution Phase"
        LaunchROS["Launch ROS System<br/>roslaunch command"]
        StartSim["Start DroneSim<br/>Unity Simulator"]
        RunEpisodes["Execute Episodes<br/>Agent-Environment Loop"]
        CollectData["Collect Results<br/>CSV logs"]
    end
    
    subgraph "Analysis Phase"
        PlotResults["Plot Statistics<br/>plot_stats utility"]
        AnalyzePerformance["Analyze Performance<br/>Reward trends"]
        TuneParameters["Tune Hyperparameters<br/>Agent/Task config"]
        DocumentResults["Document Results<br/>Jupyter notebook"]
    end
    
    %% Setup flow
    SetupVM --> InstallDeps
    InstallDeps --> ConfigNetwork
    ConfigNetwork --> TestConnection
    
    %% Development flow
    TestConnection --> CreateAgent
    CreateAgent --> CreateTask
    CreateTask --> UpdateInits
    UpdateInits --> JupyterDev
    JupyterDev --> BuildSystem
    
    %% Execution flow
    BuildSystem --> LaunchROS
    LaunchROS --> StartSim
    StartSim --> RunEpisodes
    RunEpisodes --> CollectData
    
    %% Analysis flow
    CollectData --> PlotResults
    PlotResults --> AnalyzePerformance
    AnalyzePerformance --> TuneParameters
    TuneParameters --> DocumentResults
    
    %% Iteration connections
    DocumentResults --> CreateAgent
    TuneParameters --> CreateAgent
    AnalyzePerformance --> CreateTask
```

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:13-166](), [quad_controller_rl/src/quad_controller_rl/util.py:8-24]()

## Agent Development Workflow

### Creating New Agents

The agent development process follows a standardized pattern using the `BaseAgent` framework:

```mermaid
flowchart TD
    subgraph "Agent Creation Process"
        BaseAgent["BaseAgent Class<br/>agents/base_agent.py"]
        NewAgentFile["Create New Agent File<br/>agents/my_agent.py"]
        InheritBase["Inherit from BaseAgent<br/>class MyAgent(BaseAgent)"]
        ImplementStep["Implement step() Method<br/>state, reward, done → action"]
        AddHelperMethods["Add Helper Methods<br/>act(), learn(), reset_episode_vars()"]
    end
    
    subgraph "Registration Process"
        UpdateInit["Update agents/__init__.py<br/>from .my_agent import MyAgent"]
        TestImport["Test Import<br/>Python import validation"]
    end
    
    subgraph "Development Patterns"
        StateCaching["State Caching<br/>Store previous state/action"]
        ExperienceStorage["Experience Storage<br/>⟨St-1, At-1, Rt, St, done⟩"]
        BatchLearning["Batch Learning<br/>Episode-end processing"]
        ParameterLogging["Parameter Logging<br/>Track learning progress"]
    end
    
    %% Creation flow
    BaseAgent --> NewAgentFile
    NewAgentFile --> InheritBase
    InheritBase --> ImplementStep
    ImplementStep --> AddHelperMethods
    
    %% Registration flow
    AddHelperMethods --> UpdateInit
    UpdateInit --> TestImport
    
    %% Development patterns
    ImplementStep --> StateCaching
    StateCaching --> ExperienceStorage
    ExperienceStorage --> BatchLearning
    BatchLearning --> ParameterLogging
```

### Key Agent Implementation Points

| Development Aspect | Implementation Details |
|-------------------|----------------------|
| **Method Signature** | `step(state, reward, done)` → `action` |
| **State Management** | Cache previous state/action for experience tuples |
| **Episode Handling** | Process `done=True` for cleanup/batch learning |
| **Action Constraints** | Ensure actions match task's action space |
| **Learning Timing** | Typically on episode end or after experience buffer fills |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:82-148]()

## Task Development Workflow

### Creating New Tasks

Task development follows the `BaseTask` framework with specific override requirements:

```mermaid
flowchart TD
    subgraph "Task Creation Process"
        BaseTask["BaseTask Class<br/>tasks/base_task.py"]
        NewTaskFile["Create New Task File<br/>tasks/my_task.py"]
        InheritBase["Inherit from BaseTask<br/>class MyTask(BaseTask)"]
        DefineSpaces["Define State/Action Spaces<br/>gym.spaces.Box"]
        InitializeVars["Initialize Task Variables<br/>max_duration, target_params"]
    end
    
    subgraph "Required Method Implementation"
        ImplementReset["Implement reset() Method<br/>Return initial Pose, Twist"]
        ImplementUpdate["Implement update() Method<br/>Process sensor data"]
        StateComputation["Compute State Vector<br/>From pose, velocity, etc."]
        RewardComputation["Compute Reward Signal<br/>Task-specific scoring"]
        DoneComputation["Compute Done Flag<br/>Success/timeout conditions"]
        ActionProcessing["Process Agent Action<br/>Convert to Wrench message"]
    end
    
    subgraph "Registration Process"
        UpdateInit["Update tasks/__init__.py<br/>from .my_task import MyTask"]
        TestTask["Test Task Creation<br/>Validate spaces/methods"]
    end
    
    %% Creation flow
    BaseTask --> NewTaskFile
    NewTaskFile --> InheritBase
    InheritBase --> DefineSpaces
    DefineSpaces --> InitializeVars
    
    %% Implementation flow
    InitializeVars --> ImplementReset
    ImplementReset --> ImplementUpdate
    ImplementUpdate --> StateComputation
    StateComputation --> RewardComputation
    RewardComputation --> DoneComputation
    DoneComputation --> ActionProcessing
    
    %% Registration flow
    ActionProcessing --> UpdateInit
    UpdateInit --> TestTask
```

### Task Implementation Requirements

| Method | Purpose | Input | Output |
|--------|---------|-------|---------|
| `__init__()` | Define spaces and parameters | None | None |
| `reset()` | Initialize episode | None | `(Pose, Twist)` |
| `update()` | Process timestep | `timestamp, pose, angular_velocity, linear_acceleration` | `(Wrench, done)` |
| `set_agent()` | Register agent | `agent` | None |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:34-81]()

## Experiment Execution Workflow

### Running Experiments

The execution workflow integrates ROS launch configuration with parameter specification:

```mermaid
flowchart LR
    subgraph "Launch Configuration"
        LaunchCommand["roslaunch quad_controller_rl<br/>rl_controller.launch"]
        TaskParam["task:=TaskName<br/>Specify task class"]
        AgentParam["agent:=AgentName<br/>Specify agent class"]
        SimParam["sim:=<path><br/>Optional simulator path"]
    end
    
    subgraph "System Components"
        ROSMaster["ROS Master<br/>Communication hub"]
        RLController["rl_controller_node<br/>Episode management"]
        DroneSim["DroneSim<br/>Unity simulator"]
        NetworkBridge["Network Bridge<br/>VM ↔ Host communication"]
    end
    
    subgraph "Execution Flow"
        SystemInit["System Initialization<br/>Node startup"]
        EpisodeLoop["Episode Loop<br/>reset() → update() cycles"]
        DataCollection["Data Collection<br/>CSV logging"]
        TerminationCheck["Termination Check<br/>Max episodes/time"]
    end
    
    %% Launch flow
    LaunchCommand --> TaskParam
    TaskParam --> AgentParam
    AgentParam --> SimParam
    
    %% System startup
    SimParam --> ROSMaster
    ROSMaster --> RLController
    RLController --> DroneSim
    DroneSim --> NetworkBridge
    
    %% Execution flow
    NetworkBridge --> SystemInit
    SystemInit --> EpisodeLoop
    EpisodeLoop --> DataCollection
    DataCollection --> TerminationCheck
    TerminationCheck --> EpisodeLoop
```

### Common Launch Commands

| Command | Purpose |
|---------|---------|
| `roslaunch quad_controller_rl rl_controller.launch` | Default (Takeoff + RandomPolicySearch) |
| `roslaunch quad_controller_rl rl_controller.launch agent:=DDPG` | Custom agent |
| `roslaunch quad_controller_rl rl_controller.launch task:=Hover agent:=DDPG` | Custom task + agent |
| `roslaunch quad_controller_rl rl_controller.launch task:=Hover agent:=DDPG sim:=<path>` | Full custom configuration |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:149-165]()

## Result Analysis Workflow

### Analysis Tools and Utilities

The system provides utilities for analyzing experiment results and tracking performance:

```mermaid
flowchart TD
    subgraph "Data Collection"
        EpisodeData["Episode Data<br/>Rewards, states, actions"]
        CSVLogging["CSV Logging<br/>Structured data output"]
        TimestampUtils["Timestamp Utilities<br/>get_timestamp()"]
    end
    
    subgraph "Analysis Utilities"
        PlotStats["plot_stats() Function<br/>CSV visualization"]
        PandasIntegration["Pandas Integration<br/>DataFrame operations"]
        ColumnSelection["Column Selection<br/>Flexible data views"]
        PlotCustomization["Plot Customization<br/>Matplotlib kwargs"]
    end
    
    subgraph "Jupyter Integration"
        NotebookCells["Jupyter Notebook Cells<br/>Analysis and visualization"]
        InteractiveAnalysis["Interactive Analysis<br/>Parameter exploration"]
        ResultDocumentation["Result Documentation<br/>Markdown + code"]
    end
    
    subgraph "Parameter Management"
        GetParam["get_param() Function<br/>ROS parameter access"]
        LaunchParams["Launch Parameters<br/>Command-line arguments"]
        ConfigAccess["Configuration Access<br/>Runtime parameter retrieval"]
    end
    
    %% Data flow
    EpisodeData --> CSVLogging
    CSVLogging --> TimestampUtils
    
    %% Analysis flow
    CSVLogging --> PlotStats
    PlotStats --> PandasIntegration
    PandasIntegration --> ColumnSelection
    ColumnSelection --> PlotCustomization
    
    %% Integration flow
    PlotCustomization --> NotebookCells
    NotebookCells --> InteractiveAnalysis
    InteractiveAnalysis --> ResultDocumentation
    
    %% Parameter flow
    GetParam --> LaunchParams
    LaunchParams --> ConfigAccess
```

### Utility Functions

| Function | Purpose | Parameters | Example Usage |
|----------|---------|------------|---------------|
| `get_param(name)` | Retrieve ROS parameter | `name: str` | `get_param('agent')` |
| `get_timestamp(t, format)` | Generate timestamp | `t: datetime, format: str` | `get_timestamp(format='%Y-%m-%d')` |
| `plot_stats(csv_filename, columns, **kwargs)` | Plot CSV data | `csv_filename: str, columns: list` | `plot_stats('results.csv', ['total_reward'])` |

Sources: [quad_controller_rl/src/quad_controller_rl/util.py:8-24]()

## Iterative Development Process

### Development Patterns

The system supports iterative development through several key patterns:

```mermaid
flowchart TD
    subgraph "Development Iteration Cycle"
        InitialImpl["Initial Implementation<br/>Basic agent/task structure"]
        FirstRun["First Experimental Run<br/>Baseline performance"]
        PerformanceAnalysis["Performance Analysis<br/>Reward plots + behavior"]
        IdentifyIssues["Identify Issues<br/>Poor convergence, instability"]
        ParameterTuning["Parameter Tuning<br/>Hyperparameter adjustment"]
        AlgorithmRefinement["Algorithm Refinement<br/>Method improvements"]
        RewardEngineering["Reward Engineering<br/>Task optimization"]
        ValidationRun["Validation Run<br/>Confirm improvements"]
    end
    
    subgraph "Common Development Challenges"
        StateSpaceDesign["State Space Design<br/>Information vs dimensionality"]
        RewardSparsity["Reward Sparsity<br/>Dense vs sparse rewards"]
        ActionSpace["Action Space<br/>Continuous control challenges"]
        EpisodeLength["Episode Length<br/>Timeout vs success"]
        Exploration["Exploration Strategy<br/>Random vs guided"]
    end
    
    subgraph "Debugging Strategies"
        DebugPrinting["Debug Printing<br/>State/action/reward traces"]
        VisualizationTools["Visualization Tools<br/>Real-time monitoring"]
        ParameterLogging["Parameter Logging<br/>Learning progress tracking"]
        ComponentTesting["Component Testing<br/>Isolated functionality"]
    end
    
    %% Iteration flow
    InitialImpl --> FirstRun
    FirstRun --> PerformanceAnalysis
    PerformanceAnalysis --> IdentifyIssues
    IdentifyIssues --> ParameterTuning
    ParameterTuning --> AlgorithmRefinement
    AlgorithmRefinement --> RewardEngineering
    RewardEngineering --> ValidationRun
    ValidationRun --> PerformanceAnalysis
    
    %% Challenge connections
    IdentifyIssues --> StateSpaceDesign
    IdentifyIssues --> RewardSparsity
    IdentifyIssues --> ActionSpace
    IdentifyIssues --> EpisodeLength
    IdentifyIssues --> Exploration
    
    %% Debugging connections
    ParameterTuning --> DebugPrinting
    AlgorithmRefinement --> VisualizationTools
    RewardEngineering --> ParameterLogging
    ValidationRun --> ComponentTesting
```

### Best Practices

| Development Phase | Best Practices |
|------------------|----------------|
| **Initial Implementation** | Start with simple algorithms, minimal state spaces |
| **Experimentation** | Run multiple seeds, track all hyperparameters |
| **Analysis** | Use plotting utilities, document all changes |
| **Iteration** | Make incremental changes, maintain version control |
| **Validation** | Test edge cases, verify reproducibility |

Sources: [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:172-351]()

## Integration with Development Tools

The development workflow integrates with various tools and utilities provided by the system. For detailed information about parameter management utilities, timestamping functions, and plotting tools, see [Utilities and Tools](#5.1). For information about the ROS launch system and configuration options, see [Launch Configuration](#4.2).

Sources: [quad_controller_rl/src/quad_controller_rl/util.py:1-24](), [quad_controller_rl/notebooks/RL-Quadcopter.ipynb:1-376]()

---

