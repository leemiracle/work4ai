<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · page 6 Advanced Features · fetched 2026-12-07 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py](lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py)

</details>



This document covers the advanced functionality available in the Isaac-RL-Two-wheel-Legged-Bot framework, including model export capabilities, constraint-based learning approaches, and extension configuration. For basic training and evaluation workflows, see [Training and Execution](#5). For information about standard locomotion tasks, see [Locomotion Tasks](#4).

## Model Export and Deployment

The framework provides comprehensive export capabilities for deploying trained policies to different platforms and formats. The export system supports both Sim2Real deployment to physical robots and Sim2Sim transfer to other simulation environments.

### Export System Architecture

```mermaid
graph TB
    subgraph "Export Pipeline"
        TrainedPolicy["Trained Policy<br/>(actor_critic)"]
        Normalizer["Empirical Normalizer<br/>(optional)"]
        
        TrainedPolicy --> JITExporter["_TorchPolicyExporter"]
        TrainedPolicy --> ONNXExporter["_OnnxPolicyExporter"]
        Normalizer --> JITExporter
        Normalizer --> ONNXExporter
        
        JITExporter --> JITFile["policy.pt<br/>(Torch JIT)"]
        ONNXExporter --> ONNXFile["policy.onnx<br/>(ONNX Format)"]
        
        TrainedPolicy --> SRMExporter["_OnnxSRMExporter"]
        SRMExporter --> SRMFile["srm.onnx<br/>(SRM Module)"]
        
        EnvConfig["Environment Config"] --> PDFExporter["export_env_as_pdf"]
        PDFExporter --> PDFFile["env.pdf<br/>(Documentation)"]
    end
    
    subgraph "Deployment Targets"
        JITFile --> Sim2Real["Real Robot<br/>Deployment"]
        ONNXFile --> Sim2Sim["Other Simulators<br/>(MuJoCo, etc.)"]
        SRMFile --> RecurrentDeployment["Recurrent Policy<br/>Deployment"]
        PDFFile --> Documentation["Parameter<br/>Documentation"]
    end
    
    subgraph "Policy Types"
        FFPolicy["Feed-Forward<br/>Policy"]
        RecurrentPolicy["Recurrent Policy<br/>(LSTM/GRU)"]
        SRMPolicy["SRM Policy<br/>(SRMPPO)"]
    end
    
    FFPolicy --> JITExporter
    RecurrentPolicy --> JITExporter
    SRMPolicy --> SRMExporter
```

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:1-575](), [scripts/co_rl/core/wrapper/__init__.py:8]()

### Policy Export Functions

The export system provides several key functions for different deployment scenarios:

| Export Function | Purpose | Output Format | Use Case |
|----------------|---------|---------------|----------|
| `export_policy_as_jit` | Torch JIT export | `.pt` | Real robot deployment |
| `export_policy_as_onnx` | ONNX export | `.onnx` | Cross-platform deployment |
| `export_srm_as_onnx` | SRM module export | `.onnx` | Recurrent policy deployment |
| `export_env_as_pdf` | Environment documentation | `.pdf` | Parameter documentation |

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:294-323](), [scripts/co_rl/core/wrapper/exporter.py:325-343](), [scripts/co_rl/core/wrapper/exporter.py:45-292]()

### Recurrent Policy Export

The framework supports exporting recurrent policies that use LSTM or GRU networks, with specialized handling for hidden states:

```mermaid
graph LR
    subgraph "Recurrent Policy Structure"
        Input["Observation Input"] --> Normalizer["Empirical Normalizer"]
        Normalizer --> RNN["RNN Layer<br/>(LSTM/GRU)"]
        HiddenState["Hidden State<br/>(h_in, c_in)"] --> RNN
        RNN --> HiddenOut["Hidden Output<br/>(h_out, c_out)"]
        RNN --> Actor["Actor Network"]
        Actor --> Actions["Action Output"]
    end
    
    subgraph "Export Process"
        RNN --> TorchExport["_TorchPolicyExporter<br/>forward_lstm()"]
        RNN --> ONNXExport["_OnnxPolicyExporter<br/>forward_lstm()"]
        TorchExport --> JITOutput["JIT with Memory<br/>reset() method"]
        ONNXExport --> ONNXOutput["ONNX with State I/O"]
    end
```

The `_TorchPolicyExporter` class handles LSTM/GRU state management with automatic memory reset functionality [scripts/co_rl/core/wrapper/exporter.py:350-395](), while the `_OnnxPolicyExporter` exposes hidden states as explicit inputs and outputs [scripts/co_rl/core/wrapper/exporter.py:397-460]().

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:350-395](), [scripts/co_rl/core/wrapper/exporter.py:397-460](), [scripts/co_rl/core/wrapper/exporter.py:370-376]()

### SRM (Spatial Representation Module) Export

For SRMPPO policies, the framework provides specialized export functionality for the SRM component:

```mermaid
graph TB
    subgraph "SRM Export Architecture"
        SRMModule["SRM Module<br/>(GRU/LSTM/Sequential)"] --> SRMExporter["_OnnxSRMExporter"]
        SRMFCLayer["SRM FC Layer"] --> SRMExporter
        
        SRMExporter --> TypeCheck{"SRM Type?"}
        TypeCheck -->|"GRU"| GRUExport["GRU Export<br/>with hidden state"]
        TypeCheck -->|"LSTM"| LSTMExport["LSTM Export<br/>with cell state"]
        TypeCheck -->|"Sequential"| MLPExport["MLP Export<br/>no hidden state"]
        
        GRUExport --> ONNXOut["srm.onnx"]
        LSTMExport --> ONNXOut
        MLPExport --> ONNXOut
    end
    
    subgraph "SRM Dimensions"
        InputDim["input_dim"]
        HiddenDim["hidden_dim"]
        OutputDim["output_dim"]
        NumLayers["num_layers"]
    end
    
    InputDim --> SRMExporter
    HiddenDim --> SRMExporter
    OutputDim --> SRMExporter
    NumLayers --> SRMExporter
```

The `_OnnxSRMExporter` automatically detects the SRM architecture type and handles dimension extraction from state dictionaries [scripts/co_rl/core/wrapper/exporter.py:462-575]().

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:462-575](), [scripts/co_rl/core/wrapper/exporter.py:474-487](), [scripts/co_rl/core/wrapper/exporter.py:520-541]()

## Constraint-Based Learning

The framework implements a Constraints as Termination (CaT) approach for training complex behaviors like backflips while maintaining safety constraints.

### Constraint System Architecture

```mermaid
graph TB
    subgraph "Constraint Framework"
        ConstraintTermCfg["ConstraintTermCfg"] --> ConstraintManager["Constraint Manager"]
        ConstraintManager --> ConstraintEval["Constraint Evaluation"]
        ConstraintEval --> TerminationDecision{"Constraint<br/>Violated?"}
        
        TerminationDecision -->|"Yes"| ConstraintTerm["Constraint Termination<br/>(time_out='constraint')"]
        TerminationDecision -->|"No"| ContinueEpisode["Continue Episode"]
        
        ConstraintTerm --> PenaltyReward["Penalty Reward<br/>(termination_penalty)"]
    end
    
    subgraph "Backflip Task Constraints"
        BaseContact["base_contact<br/>illegal_contact_hard()"]
        TerrainBounds["terrain_out_of_bounds<br/>terrain_out_of_bounds_cons()"]
        TimeOut["time_out<br/>time_out_cons()"]
        
        BaseContact --> ConstraintManager
        TerrainBounds --> ConstraintManager
        TimeOut --> ConstraintManager
    end
    
    subgraph "Constraint Parameters"
        PMax["p_max: 1.0<br/>(constraint probability)"]
        Threshold["threshold: 1.0<br/>(contact force limit)"]
        DistanceBuffer["distance_buffer: 3.0<br/>(terrain boundary)"]
        
        PMax --> BaseContact
        Threshold --> BaseContact
        DistanceBuffer --> TerrainBounds
    end
```

**Sources:** [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:71-89](), [lab/flamingo/isaaclab/isaaclab.managers:11]()

### Backflip Task Configuration

The backflip task demonstrates advanced constraint-based learning with specialized reward functions and safety constraints:

```mermaid
graph LR
    subgraph "Backflip Reward Structure"
        SafetyRewards["Safety Rewards"] --> JointLimits["dof_pos_limits_*<br/>weight: -1.0"]
        SafetyRewards --> UndesiredContacts["undesired_contacts<br/>weight: -0.5"]
        SafetyRewards --> TorqueLimits["applied_torque_limits<br/>weight: -0.1"]
        
        BackflipRewards["Backflip Rewards"] --> AngVelY["reward_ang_vel_y<br/>weight: 7.0"]
        BackflipRewards --> LinVelZ["reward_linear_vel_z<br/>weight: 7.0"]
        BackflipRewards --> CompleteFlip["reward_complete_backflip<br/>weight: 200.0"]
        
        PenaltyRewards["Penalty Rewards"] --> FlatOrient["flat_orientation_l2_backflip<br/>weight: -10.0"]
        PenaltyRewards --> OverHeight["penalty_over_height<br/>weight: -50.0"]
        PenaltyRewards --> ActionSymmetry["penalty_action_symmetry<br/>weight: -5.0"]
    end
    
    subgraph "Constraint Configuration"
        BaseContactConstraint["base_contact<br/>sensor: base_link, shoulder_link, leg_link<br/>p_max: 1.0"]
        TerrainConstraint["terrain_out_of_bounds<br/>distance_buffer: 3.0"]
        TimeoutConstraint["time_out<br/>truncate termination"]
    end
```

The backflip configuration uses specialized reward functions defined in the `backflip_mdp` module [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:19]() and implements constraints that terminate episodes when safety violations occur [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:83-88]().

**Sources:** [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:92-217](), [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:71-89]()

### Event-Driven Commands

The constraint-based framework includes event-driven command systems for complex behaviors:

```mermaid
graph TB
    subgraph "Command System"
        BackflipCommandCfg["BackflipCommandCfg"] --> AssetName["asset_name: 'robot'"]
        BackflipCommandCfg --> ResamplingTime["resampling_time_range: (2.0, 2.0)"]
        BackflipCommandCfg --> DebugVis["debug_vis: True"]
        
        BackflipCommandCfg --> CommandResampling["Command Resampling<br/>Every 2.0 seconds"]
        CommandResampling --> BackflipTrigger["Backflip Trigger<br/>Event"]
    end
    
    subgraph "Episode Configuration"
        EpisodeLength["episode_length_s: 3.5"] --> ShortEpisodes["Short Episodes<br/>for Quick Learning"]
        BaseVelocityCmd["base_velocity commands<br/>all set to (0.0, 0.0)"] --> StationaryBase["Stationary Base<br/>for Backflip Focus"]
    end
```

The backflip task uses a specialized command configuration that triggers backflip behaviors at regular intervals [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:25-30]() and constrains base velocity commands to focus on vertical rotation [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:285-291]().

**Sources:** [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:25-30](), [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:285-291](), [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:231]()

## Extension Configuration

The lab.flamingo extension is configured through TOML files that define dependencies, module structure, and project metadata.

### Extension Structure

```mermaid
graph TB
    subgraph "Extension Configuration"
        ExtensionTOML["config/extension.toml"] --> PackageInfo["Package Information<br/>version: 1.2.0<br/>category: lab"]
        ExtensionTOML --> Dependencies["Dependencies<br/>isaaclab, isaaclab_assets<br/>isaaclab_mimic, isaaclab_rl<br/>isaaclab_tasks"]
        ExtensionTOML --> PythonModule["Python Module<br/>name: lab.flamingo"]
        ExtensionTOML --> LabSettings["Lab Settings<br/>(apt_deps, ros_ws)"]
    end
    
    subgraph "Project Configuration"
        PyprojectTOML["pyproject.toml"] --> BuildSystem["Build System<br/>setuptools, toml"]
        PyprojectTOML --> IsortConfig["Import Sorting<br/>black profile, 120 chars"]
        PyprojectTOML --> PyrightConfig["Type Checking<br/>Python 3.10, Linux"]
    end
    
    subgraph "Import Organization"
        Sections["Import Sections"] --> Future["FUTURE"]
        Sections --> Stdlib["STDLIB"]
        Sections --> ThirdParty["THIRDPARTY"]
        Sections --> IsaacLabParty["ISAACLABPARTY"]
        Sections --> FirstParty["FIRSTPARTY"]
        Sections --> LocalFolder["LOCALFOLDER"]
    end
```

**Sources:** [config/extension.toml:1-43](), [pyproject.toml:1-86]()

### Dependency Management

The extension configuration defines explicit dependencies on Isaac Lab components:

| Dependency | Purpose |
|------------|---------|
| `isaaclab` | Core Isaac Lab framework |
| `isaaclab_assets` | Asset management system |
| `isaaclab_mimic` | Mimicry capabilities |
| `isaaclab_rl` | Reinforcement learning algorithms |
| `isaaclab_tasks` | Task definition framework |

The extension is registered as `lab.flamingo` [config/extension.toml:32]() and includes metadata for repository management [config/extension.toml:17]().

**Sources:** [config/extension.toml:21-28](), [config/extension.toml:32](), [config/extension.toml:14-17]()

### Code Quality Configuration

The project includes comprehensive code quality tools configuration:

```mermaid
graph LR
    subgraph "Code Quality Tools"
        Isort["isort Configuration"] --> AtomicSorting["atomic: true<br/>profile: black<br/>line_length: 120"]
        Isort --> PackageGrouping["group_by_package: true<br/>py_version: 310"]
        
        Pyright["pyright Configuration"] --> TypeChecking["typeCheckingMode: basic<br/>pythonVersion: 3.10<br/>pythonPlatform: Linux"]
        Pyright --> ErrorReporting["reportMissingImports: none<br/>reportOptionalMemberAccess: warning"]
    end
    
    subgraph "Known Packages"
        ThirdPartyPkgs["isaacsim.core.api<br/>omni.replicator.core<br/>pxr, warp, carb"]
        IsaacLabPkgs["isaaclab<br/>isaaclab_tasks<br/>isaaclab_assets"]
        FirstPartyPkgs["lab.flaingo"]
    end
```

The configuration enables consistent code formatting and type checking while accommodating Isaac Lab's specific import patterns [pyproject.toml:51-57]() and handling missing module stubs common in robotics frameworks [pyproject.toml:80-82]().

**Sources:** [pyproject.toml:5-61](), [pyproject.toml:63-86](), [pyproject.toml:51-57]()

---

