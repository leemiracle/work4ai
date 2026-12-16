<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 9 Godot Integration · fetched 2026-12-07 -->

# Godot Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Godot/BallBalance/.godot/editor/filesystem_cache8](examples/Godot/BallBalance/.godot/editor/filesystem_cache8)
- [examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg](examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg)
- [examples/Godot/BallBalance/.godot/mono/metadata/ide_messaging_meta.txt](examples/Godot/BallBalance/.godot/mono/metadata/ide_messaging_meta.txt)
- [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs](examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs)
- [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs](examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs)
- [examples/Godot/BallBalance/addons/godot-jolt/windows/~godot-jolt_windows-x64_editor.dll](examples/Godot/BallBalance/addons/godot-jolt/windows/~godot-jolt_windows-x64_editor.dll)
- [examples/Godot/BallBalance/project.godot](examples/Godot/BallBalance/project.godot)
- [examples/Godot/BallBalance/scene.tscn](examples/Godot/BallBalance/scene.tscn)
- [src/RLMatrix.Godot/RLMatrix.Godot.csproj](src/RLMatrix.Godot/RLMatrix.Godot.csproj)
- [src/RLMatrix.Toolkit/AdditionalFiles.cs](src/RLMatrix.Toolkit/AdditionalFiles.cs)

</details>



This document describes how to integrate RLMatrix with the Godot game engine for reinforcement learning applications. It covers the RLMatrix.Godot package architecture, environment implementation patterns, training manager setup, and the relationship between Godot's frame-based execution model and RL agent stepping.

For detailed information about specific components, see:
- **[RLMatrix.Godot Package](#9.1)** - Package structure, base classes, and dependencies
- **[BallBalance Example Walkthrough](#9.2)** - Step-by-step guide through the example project
- **[Observation Pooling](#2.4)** - Temporal observation windows and `RLMatrixPoolingHelper`
- **[Local Training](#4.1)** and **[Distributed Training](#4.2)** - Training mode options

---

## Integration Architecture

The Godot integration bridges RLMatrix's RL algorithms with Godot's node-based scene system. The architecture allows Godot physics simulations and game logic to serve as RL environments while maintaining compatibility with all RLMatrix training modes.

```mermaid
graph TB
    subgraph "Godot Engine"
        GodotRuntime["Godot 4.3+ Runtime<br/>C++ Core"]
        SceneTree["SceneTree<br/>Node hierarchy"]
        PhysicsServer["PhysicsServer3D<br/>JoltPhysics3D"]
    end
    
    subgraph "RLMatrix.Godot Package"
        GodotIntegration["RLMatrix.Godot.csproj<br/>NuGet Package"]
        BaseClasses["Base Classes<br/>(if provided)"]
    end
    
    subgraph "User Implementation"
        EnvNode["BallBalanceEnv : Node3D<br/>IContinuousEnvironmentAsync"]
        TrainingMgr["BallBalanceTrainingManager : Node<br/>Manages training loop"]
        PhysicsObjects["RigidBody3D nodes<br/>Ball, Head"]
        PoolingHelper["RLMatrixPoolingHelper<br/>Observation buffering"]
    end
    
    subgraph "RLMatrix Core"
        LocalAgent["LocalContinuousRolloutAgent"]
        RemoteAgent["RemoteContinuousRolloutAgent"]
        PPOAgent["PPO/DQN Agent"]
    end
    
    GodotRuntime --> SceneTree
    SceneTree --> TrainingMgr
    SceneTree --> EnvNode
    EnvNode --> PhysicsObjects
    PhysicsObjects --> PhysicsServer
    
    GodotIntegration --> BaseClasses
    EnvNode --> GodotIntegration
    EnvNode --> PoolingHelper
    
    TrainingMgr --> LocalAgent
    TrainingMgr -.->|optional| RemoteAgent
    LocalAgent --> PPOAgent
    
    TrainingMgr -->|"StepSync()"| EnvNode
    EnvNode -->|"GetCurrentState()"| PoolingHelper
```

**Key Integration Points:**

| Component | Godot Side | RLMatrix Side |
|-----------|------------|---------------|
| **Environment** | `Node3D` or `Node` subclass | `IContinuousEnvironmentAsync<float[]>` interface |
| **Training Manager** | `Node` with `_Process(double delta)` | `LocalContinuousRolloutAgent<float[]>` |
| **Physics Simulation** | `RigidBody3D`, `CollisionShape3D` | Observations from physics state |
| **Frame Loop** | `Engine.TimeScale`, `_Process()` | `StepSync()` calls with pooling |

**Sources:** [src/RLMatrix.Godot/RLMatrix.Godot.csproj:1-53](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:1-184](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

## Environment Implementation Pattern

Godot environments implement standard RLMatrix environment interfaces while inheriting from Godot's `Node` hierarchy. This dual inheritance pattern allows environments to participate in Godot's scene tree while exposing the RL contract.

```mermaid
graph LR
    subgraph "Godot Hierarchy"
        Node3D["Node3D<br/>Godot base class"]
    end
    
    subgraph "RLMatrix Contract"
        IEnvironment["IContinuousEnvironmentAsync&lt;float[]&gt;<br/>RL interface"]
    end
    
    subgraph "User Implementation"
        BallBalanceEnv["BallBalanceEnv"]
        Properties["[Export] RigidBody3D Ball<br/>[Export] RigidBody3D Head<br/>[Export] float HeadRadius"]
        Methods["GetCurrentState()<br/>Step()<br/>Reset()<br/>GhostStep()"]
        Helpers["RLMatrixPoolingHelper<br/>Observation buffering"]
    end
    
    Node3D --> BallBalanceEnv
    IEnvironment --> BallBalanceEnv
    BallBalanceEnv --> Properties
    BallBalanceEnv --> Methods
    BallBalanceEnv --> Helpers
```

**Core Environment Pattern:**

```csharp
// Dual inheritance: Godot Node + RLMatrix Interface
public partial class BallBalanceEnv : Node3D, IContinuousEnvironmentAsync<float[]>
{
    // Godot exported properties (assignable in editor)
    [Export] public RigidBody3D Ball { get; set; }
    [Export] public RigidBody3D Head { get; set; }
    
    // RLMatrix interface properties
    public OneOf<int, (int, int)> StateSize { get; set; }
    public (float min, float max)[] ContinuousActionBounds { get; set; }
    
    // Pooling helper for temporal observations
    private RLMatrixPoolingHelper poolingHelper;
}
```

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:7-42]()

---

## Environment Lifecycle with Pooling

The integration uses observation pooling to create temporal observation windows. The environment must handle both agent steps (actual RL steps) and ghost steps (physics updates between agent decisions).

```mermaid
sequenceDiagram
    participant TM as TrainingManager
    participant Env as BallBalanceEnv
    participant PH as PoolingHelper
    participant Physics as Godot Physics
    participant Agent as RolloutAgent

    Note over TM: _Process(delta) called
    
    alt Step Counter % PoolingRate == PoolingRate - 1
        TM->>TM: Pause time (TimeScale = 0)
        TM->>Agent: StepSync(true)
        Agent->>Env: GetCurrentState()
        Env->>PH: GetPooledObservations()
        PH-->>Env: float[] pooled state
        Env-->>Agent: float[] state
        
        Agent->>Agent: Policy forward pass
        Agent->>Env: Step(actions)
        Env->>Physics: ApplyActions(actions)
        Env->>Env: CalculateReward()
        Env->>PH: CollectObservation(reward)
        Env->>PH: SetAction(actions)
        Env-->>Agent: (reward, isDone)
        
        TM->>TM: Resume time
    else Ghost Step
        TM->>Env: GhostStep()
        Env->>PH: HasAction?
        alt HasAction == true
            Env->>Physics: ApplyActions(lastAction)
        end
        Env->>Env: CalculateReward()
        Env->>PH: CollectObservation(reward)
    end
```

**Ghost Steps:** Between agent decisions, the environment continues to simulate using the last action. This maintains temporal consistency when pooling multiple observations.

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:86-119](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:136-156]()

---

## Training Manager Pattern

The training manager is a Godot `Node` that orchestrates the training loop. It discovers environment instances in the scene tree, initializes the agent, and synchronizes Godot's frame updates with RL steps.

```mermaid
graph TB
    subgraph "Training Manager Node"
        ExportParams["[Export] int poolingRate<br/>[Export] float timeScale<br/>[Export] float stepInterval"]
        Ready["_Ready()<br/>Initialize environments and agent"]
        Process["_Process(double delta)<br/>Accumulate time and step"]
    end
    
    subgraph "Environment Discovery"
        GetChildren["GetAllChildrenOfType&lt;BallBalanceEnv&gt;()"]
        InitEnvs["foreach env: env.Initialize(poolingRate)"]
    end
    
    subgraph "Agent Initialization"
        Options["PPOAgentOptions<br/>Configure hyperparameters"]
        AgentChoice["LocalContinuousRolloutAgent<br/>OR<br/>RemoteContinuousRolloutAgent"]
    end
    
    subgraph "Step Management"
        TimeAccumulation["accumulatedTime += delta"]
        StepLoop["while accumulated >= stepInterval"]
        StepType["stepCounter % poolingRate<br/>?= poolingRate - 1"]
        AgentStep["myAgent.StepSync(true)"]
        GhostSteps["foreach env: env.GhostStep()"]
    end
    
    Ready --> GetChildren
    GetChildren --> InitEnvs
    Ready --> Options
    Options --> AgentChoice
    
    Process --> TimeAccumulation
    TimeAccumulation --> StepLoop
    StepLoop --> StepType
    StepType -->|Yes| AgentStep
    StepType -->|No| GhostSteps
```

**Key Implementation Details:**

| Aspect | Implementation |
|--------|----------------|
| **Environment Discovery** | `GetAllChildrenOfType<T>()` recursively finds all environment nodes |
| **Agent Mode Selection** | Comment/uncomment lines to switch between local and remote |
| **Time Management** | `Engine.TimeScale` controls simulation speed; paused during agent computation |
| **Step Synchronization** | `accumulatedTime` ensures fixed timestep regardless of frame rate |
| **Pooling Coordination** | `stepCounter % poolingRate` determines agent vs ghost steps |

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:11-156]()

---

## BallBalance Example Structure

The BallBalance example demonstrates a continuous control task where multiple agents learn to balance a ball on a moving platform. The scene contains 100 environment instances for parallel training.

```mermaid
graph TB
    subgraph "Scene Hierarchy scene.tscn"
        Scene["Scene : Node3D<br/>Root node"]
        TrainingMgr["BallBalanceTrainingManager<br/>poolingRate=10, timeScale=2.0"]
        Camera["Camera3D"]
        Light["DirectionalLight3D"]
        
        Env1["BallBalanceEnv<br/>instance 1"]
        Env2["BallBalanceEnv<br/>instance 2"]
        EnvN["BallBalanceEnv<br/>instance 100"]
    end
    
    subgraph "BallBalanceEnv Prefab"
        Head["head : RigidBody3D<br/>Platform (mass=2000)"]
        Ball["ball : RigidBody3D<br/>Ball (can_sleep=false)"]
        HeadMesh["MeshInstance3D"]
        HeadCollision["CollisionShape3D"]
        BallMesh["MeshInstance3D"]
        BallCollision["CollisionShape3D"]
    end
    
    Scene --> TrainingMgr
    Scene --> Camera
    Scene --> Light
    Scene --> Env1
    Scene --> Env2
    Scene --> EnvN
    
    Env1 -.->|node_paths| Head
    Env1 -.->|node_paths| Ball
    
    Head --> HeadMesh
    Head --> HeadCollision
    Ball --> BallMesh
    Ball --> BallCollision
```

**Environment Configuration:**

| Property | Value | Purpose |
|----------|-------|---------|
| `poolingRate` | 10 | 10 observations concatenated into state vector |
| `StateSize` | 80 | 10 timesteps × 8 observations per step |
| `ContinuousActionBounds` | [(-1,1), (-1,1)] | Angular velocity control for X and Z axes |
| `MaxAngularVelocity` | 3.0f | Physics constraint on platform rotation speed |
| `HeadRadius` | 5.0f | Platform size; ball must stay within bounds |

**Observations (8 per timestep):**
1. Head rotation X
2. Head rotation Z
3. Ball X offset (normalized by `HeadRadius`)
4. Ball Y offset (normalized by `HeadRadius`)
5. Ball Z offset (normalized by `HeadRadius`)
6. Ball linear velocity X (normalized by 10)
7. Ball linear velocity Y (normalized by 10)
8. Ball linear velocity Z (normalized by 10)

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:17-42,121-134](), [examples/Godot/BallBalance/scene.tscn:1-22]()

---

## Reward and Done Conditions

The BallBalance environment implements a simple binary reward structure with episode termination conditions.

```mermaid
graph TD
    Start["Calculate Ball Offset<br/>from Platform Center"]
    
    CheckY["ballOffset.Y < -2.0f?"]
    CheckX["Abs(ballOffset.X) > HeadRadius?"]
    CheckZ["Abs(ballOffset.Z) > HeadRadius?"]
    
    Fail["Reward: -1.0<br/>Done: true"]
    Success["Reward: +1.0<br/>Done: false"]
    
    Start --> CheckY
    CheckY -->|Yes| Fail
    CheckY -->|No| CheckX
    CheckX -->|Yes| Fail
    CheckX -->|No| CheckZ
    CheckZ -->|Yes| Fail
    CheckZ -->|No| Success
```

**Episode Management:**

| Condition | Behavior |
|-----------|----------|
| **Hard Done** | `stepsHard >= maxStepsHard` (5000 steps) OR ball falls/leaves platform |
| **Soft Done** | `stepsSoft >= maxStepsSoft` (1000 steps) |
| **Hard Done Effect** | Full environment reset with `ResetEnvironment()` and `poolingHelper.HardReset()` |
| **Soft Done Effect** | Reset step counter only; continue from current physics state |

**Reset Behavior:**
- Platform rotation set to random ±10° on X and Z axes
- Ball spawned at random offset within 15% of `HeadRadius`
- All velocities zeroed
- Observation buffer refilled with current state

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:70-84,104-107,149-183]()

---

## Observation Pooling in Godot

The Godot integration relies heavily on `RLMatrixPoolingHelper` to create temporal observation windows. This is essential because Godot's physics updates occur at a different rate than agent decisions.

```mermaid
graph LR
    subgraph "Single Timestep"
        Obs1["Observation t=0<br/>8 floats"]
        Obs2["Observation t=1<br/>8 floats"]
        Obs3["Observation t=2<br/>8 floats"]
        ObsN["Observation t=9<br/>8 floats"]
    end
    
    subgraph "RLMatrixPoolingHelper"
        Queue["Queue&lt;float[]&gt;<br/>observationBuffer"]
        Accumulator["accumulatedReward<br/>Sum over timesteps"]
        LastAction["lastAction<br/>Replay for ghost steps"]
    end
    
    subgraph "Agent Input"
        Pooled["Pooled State<br/>80 floats<br/>(10 × 8)"]
        TotalReward["Total Reward<br/>Sum of 10 steps"]
    end
    
    Obs1 --> Queue
    Obs2 --> Queue
    Obs3 --> Queue
    ObsN --> Queue
    
    Queue --> Pooled
    Accumulator --> TotalReward
    
    LastAction -.->|"GhostStep()"| Obs1
    LastAction -.->|"GhostStep()"| Obs2
```

**Pooling Lifecycle:**

1. **Initialization:** `Initialize(poolingRate)` creates helper and pre-fills buffer
2. **Ghost Steps:** `CollectObservation(reward)` adds new observation, accumulates reward
3. **Agent Step:** `GetPooledObservations()` returns concatenated buffer
4. **Reward Retrieval:** `GetAndResetAccumulatedReward()` returns sum and resets accumulator
5. **Action Storage:** `SetAction(continuousActions)` saves for ghost step replay
6. **Hard Reset:** `HardReset(GetObservations)` clears buffer and refills with fresh observations

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-51,86-119](), [src/RLMatrix.Toolkit/AdditionalFiles.cs:7-96]()

---

## Local vs Remote Training

The training manager can operate in two modes, controlled by commenting/uncommenting lines in the agent initialization.

**Local Mode:**
```csharp
// examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:95
myAgent = new LocalContinuousRolloutAgent<float[]>(optsppo, myEnvs);
```

**Remote Mode:**
```csharp
// examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:98
myAgent = new RemoteContinuousRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", 
    optsppo, 
    myEnvs
);
```

**Comparison:**

| Aspect | Local Mode | Remote Mode |
|--------|------------|-------------|
| **Agent Location** | Same process as Godot | RLMatrix.Server process |
| **Neural Network** | In-process TorchSharp | Server-side TorchSharp |
| **Observation Transfer** | Direct method calls | SignalR (MessagePack) |
| **GPU Usage** | Godot machine GPU | Server machine GPU |
| **Use Case** | Single-machine training | Distributed training across machines |
| **Scalability** | Limited by local resources | Multiple clients → one server |

For distributed training setup details, see **[Distributed Training](#4.2)**.

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:34-99]()

---

## Time Management and Step Coordination

The training manager carefully manages time to ensure consistent training regardless of frame rate variations.

```mermaid
graph TD
    ProcessCall["_Process(double delta)<br/>Called every frame"]
    
    Accumulate["accumulatedTime += delta"]
    
    WhileLoop["while accumulatedTime >= stepInterval"]
    
    CheckPooling["stepCounter % poolingRate<br/>== poolingRate - 1?"]
    
    PauseTime["Cache current TimeScale<br/>Set TimeScale = 0"]
    AgentStep["myAgent.StepSync(true)"]
    ResumeTime["Restore TimeScale"]
    
    GhostSteps["foreach env:<br/>env.GhostStep()"]
    
    IncrementCounter["stepCounter = (stepCounter + 1) % poolingRate"]
    DecrementTime["accumulatedTime -= stepInterval / TimeScale"]
    
    ProcessCall --> Accumulate
    Accumulate --> WhileLoop
    WhileLoop -->|Yes| CheckPooling
    CheckPooling -->|Yes| PauseTime
    PauseTime --> AgentStep
    AgentStep --> ResumeTime
    CheckPooling -->|No| GhostSteps
    ResumeTime --> IncrementCounter
    GhostSteps --> IncrementCounter
    IncrementCounter --> DecrementTime
    DecrementTime --> WhileLoop
    WhileLoop -->|No| ProcessCall
```

**Key Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `timeScale` | 2.0 | Simulation speed multiplier (`Engine.TimeScale`) |
| `stepInterval` | 0.02 | Target time between steps (50 Hz) |
| `poolingRate` | 10 | Observations per agent decision |

**Why Pause During Agent Step?**
- Neural network inference can be slow
- Prevents physics from advancing during computation
- Ensures deterministic behavior
- Agent decision based on current state, not future state

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:104-156]()

---

## Package Dependencies

The RLMatrix.Godot package requires specific versions of dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `GodotSharp` | 4.2.1 | Godot C# API bindings |
| `GodotSharpEditor` | 4.2.1 | Godot editor integration |
| `Godot.SourceGenerators` | 4.2.1 | Code generation for Godot attributes |
| `RLMatrix` | 0.2.1+ | Core RL algorithms |
| `RLMatrix.Common` | - | Shared types and interfaces |
| `OneOf` | 3.0.271 | Discriminated union for `StateSize` |

**Project Configuration:**
```xml
<PropertyGroup>
  <TargetFramework>net8.0</TargetFramework>
  <ImplicitUsings>enable</ImplicitUsings>
  <Nullable>enable</Nullable>
</PropertyGroup>
```

**Sources:** [src/RLMatrix.Godot/RLMatrix.Godot.csproj:1-53]()

---

## Best Practices

**Environment Design:**
- Use `[Export]` attributes for physics objects to assign in Godot editor
- Normalize observations to reasonable ranges (e.g., velocities / 10)
- Implement `GhostStep()` to maintain physics simulation between agent decisions
- Use observation pooling for tasks requiring temporal context

**Training Manager:**
- Place at root of scene hierarchy
- Set `timeScale` based on machine performance (lower if agent can't keep up)
- Use `stepInterval` matching physics tick rate (typically 0.02 for 50 Hz)
- Test with small number of environments before scaling up

**Performance:**
- Pause time during `StepSync()` to prevent frame rate impact on training
- Consider remote mode if many environments or complex physics
- Monitor `accumulatedTime` - if consistently > 2× `stepInterval`, reduce `timeScale`
- Use Godot's physics thread for complex collision scenarios

**Debugging:**
- Use Godot's debug menu to visualize environment states
- Log reward values to verify reward shaping
- Check `IsDone()` logic - premature termination prevents learning
- Verify observation normalization - extreme values cause training instability

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:1-184](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

