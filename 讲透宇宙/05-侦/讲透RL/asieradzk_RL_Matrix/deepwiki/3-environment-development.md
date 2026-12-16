<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 3 Environment Development · fetched 2026-12-07 -->

# Environment Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix.Toolkit/EnvironmentInfo.cs](src/RLMatrix.Toolkit/EnvironmentInfo.cs)
- [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj](src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj)
- [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs](src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)

</details>



This document provides an overview of the two approaches available for creating reinforcement learning environments in RLMatrix: **attribute-based source generation** and **manual interface implementation**. 

The source generation approach (RLMatrix.Toolkit) uses C# attributes and compile-time code generation to minimize boilerplate code, allowing you to focus on domain logic. The manual implementation approach provides full control by directly implementing the environment interfaces.

For detailed information about the environment interfaces themselves, see [Environments and Interfaces](#2.2). For training with these environments, see [Training Modes](#4).

---

## Overview of the Two Approaches

RLMatrix supports two distinct pathways for environment development:

| Approach | Best For | Key Benefit | Tradeoff |
|----------|----------|-------------|----------|
| **Source Generation** | Most use cases, especially game engine integration | Minimal boilerplate, focus on domain logic | Requires RLMatrix.Toolkit package, less control over generated code |
| **Manual Implementation** | Custom requirements, non-standard environments | Full control over implementation details | More boilerplate, must handle pooling and episode lifecycle manually |

Both approaches ultimately produce classes that implement either `IEnvironmentAsync<float[]>` (discrete actions) or `IContinuousEnvironmentAsync<float[]>` (continuous or mixed actions). The key difference is how the implementation code is authored.

**Sources:** [README.md:23-35](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:1-523]()

---

## Source Generation Approach

### How It Works

The source generation approach uses the **RLMatrix.Toolkit** package, which contains an `IIncrementalGenerator` implementation called `RLMatrixSourceGenerator`. At compile time, this generator:

1. Scans your project for classes marked with `[RLMatrixEnvironment]`
2. Extracts methods marked with specific attributes (observations, actions, rewards, done, reset)
3. Generates a partial class that implements the environment interface
4. Handles observation pooling, episode lifecycle, and state management automatically

```mermaid
graph TB
    UserClass["User Partial Class<br/>(with attributes)"]
    Generator["RLMatrixSourceGenerator<br/>(IIncrementalGenerator)"]
    GenClass["Generated Partial Class<br/>(implements interface)"]
    Roslyn["Roslyn Compiler"]
    FinalClass["Complete Environment Class<br/>(IEnvironmentAsync or IContinuousEnvironmentAsync)"]
    
    UserClass --> Roslyn
    Roslyn --> Generator
    Generator --> GenClass
    GenClass --> Roslyn
    UserClass --> FinalClass
    GenClass --> FinalClass
    
    linkStyle default stroke-width:2px
```

**Diagram: Source Generation Compilation Flow**

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:15-33]()

### Key Attributes

The source generator recognizes these attributes (automatically generated and available after adding RLMatrix.Toolkit):

| Attribute | Purpose | Method Signature |
|-----------|---------|------------------|
| `[RLMatrixEnvironment]` | Marks the class as an environment | Applied to class declaration |
| `[RLMatrixObservation]` | Marks methods that return observations | `float MethodName()` or `float[] MethodName()` |
| `[RLMatrixActionDiscrete(int size)]` | Marks discrete action handler | `void MethodName(int actionId)` |
| `[RLMatrixActionContinuous(float min, float max)]` | Marks continuous action handler | `void MethodName(float actionValue)` |
| `[RLMatrixReward]` | Marks methods that compute rewards | `float MethodName()` |
| `[RLMatrixDone]` | Marks the episode termination check | `bool MethodName()` |
| `[RLMatrixReset]` | Marks the environment reset logic | `void MethodName()` |

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:43-48](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:84-105]()

### Generated Code Structure

The generator produces a partial class implementing the appropriate interface. Here's what gets generated:

```mermaid
classDiagram
    class IEnvironmentAsync~float[]~ {
        <<interface>>
        +OneOf~int, (int, int)~ stateSize
        +int[] actionSize
        +GetCurrentState() Task~float[]~
        +Step(int[] actions) Task~(float, bool)~
        +Reset() Task
    }
    
    class GeneratedPartialClass {
        -int _poolingRate
        -RLMatrixPoolingHelper _poolingHelper
        -List~IRLMatrixExtraObservationSource~ _extraObservationSources
        -int _stepsSoft
        -int _stepsHard
        -int _maxStepsHard
        -int _maxStepsSoft
        -bool _rlMatrixEpisodeTerminated
        +RLInit(poolingRate, maxStepsHard, maxStepsSoft) ClassName
        +GetCurrentState() Task~float[]~
        +Step(actions) Task~(float, bool)~
        +Reset() Task
        +GhostStep() void
        -_GetAllObservations() float[]
        -_GetBaseObservations() float[]
    }
    
    class UserPartialClass {
        +GetObservation1() float
        +GetObservation2() float[]
        +HandleAction1(int) void
        +ComputeReward1() float
        +IsEpisodeDone() bool
        +ResetEnvironment() void
    }
    
    IEnvironmentAsync~float[]~ <|.. GeneratedPartialClass
    GeneratedPartialClass .. UserPartialClass : combined into
```

**Diagram: Generated Class Structure**

The generated class includes:
- **State management**: Automatic calculation of state size based on observations
- **Action dispatching**: Methods that route actions to user-defined handlers
- **Observation pooling**: Integration with `RLMatrixPoolingHelper` for temporal windows
- **Episode lifecycle**: Hard and soft episode termination logic
- **Ghost steps**: For environments that need multiple simulation steps per RL step

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:113-287](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:136-150]()

### Example: Minimal Source-Generated Environment

```csharp
// User writes only this:
[RLMatrixEnvironment]
public partial class MyEnvironment
{
    private float position = 0f;
    
    [RLMatrixObservation]
    public float GetPosition() => position;
    
    [RLMatrixActionDiscrete(2)]
    public void Move(int direction) => position += direction == 0 ? -1f : 1f;
    
    [RLMatrixReward]
    public float GetReward() => -Math.Abs(position);
    
    [RLMatrixDone]
    public bool IsDone() => Math.Abs(position) > 10f;
    
    [RLMatrixReset]
    public void ResetPosition() => position = 0f;
}

// Generator produces the rest automatically
```

**Sources:** [README.md:26](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:35-82]()

---

## Manual Implementation Approach

### When to Use Manual Implementation

Consider manual implementation when:
- You need precise control over state representation
- Your environment has non-standard requirements
- You're integrating with existing code that doesn't fit the attribute model
- You need to optimize specific performance bottlenecks
- You're implementing a research environment with custom episode mechanics

### Core Interfaces

Manual implementation requires implementing one of two interfaces:

```mermaid
classDiagram
    class IEnvironmentAsync~TState~ {
        <<interface>>
        +OneOf~int, (int, int)~ stateSize
        +int[] actionSize
        +GetCurrentState() Task~TState~
        +Step(int[] actions) Task~(float, bool)~
        +Reset() Task
    }
    
    class IContinuousEnvironmentAsync~TState~ {
        <<interface>>
        +OneOf~int, (int, int)~ StateSize
        +int[] DiscreteActionSize
        +(float min, float max)[] ContinuousActionBounds
        +GetCurrentState() Task~TState~
        +Step(int[] discrete, float[] continuous) Task~(float, bool)~
        +Reset() Task
    }
    
    class MyDiscreteEnvironment {
        +stateSize OneOf~int, (int, int)~
        +actionSize int[]
        +GetCurrentState() Task~float[]~
        +Step(int[] actions) Task~(float, bool)~
        +Reset() Task
    }
    
    class MyContinuousEnvironment {
        +StateSize OneOf~int, (int, int)~
        +DiscreteActionSize int[]
        +ContinuousActionBounds (float, float)[]
        +GetCurrentState() Task~float[]~
        +Step(int[], float[]) Task~(float, bool)~
        +Reset() Task
    }
    
    IEnvironmentAsync~TState~ <|.. MyDiscreteEnvironment
    IContinuousEnvironmentAsync~TState~ <|.. MyContinuousEnvironment
```

**Diagram: Manual Implementation Interface Hierarchy**

**Sources:** [src/RLMatrix.Server/README.md:40-88](), [src/RLMatrix/Agents/Common/Transition.cs:11-28]()

### Required Responsibilities

When implementing manually, you must handle:

1. **State Management**: 
   - Define `stateSize` (discrete) or `StateSize` (continuous)
   - Return correctly-sized state arrays from `GetCurrentState()`

2. **Action Management**:
   - Define `actionSize` array (discrete) or `DiscreteActionSize` + `ContinuousActionBounds` (continuous)
   - Process actions in `Step()` method

3. **Episode Lifecycle**:
   - Track episode termination
   - Return appropriate done flag from `Step()`
   - Implement `Reset()` to restart episodes

4. **Reward Computation**:
   - Calculate and return reward from `Step()`

5. **Optional: Observation Pooling**:
   - Manually integrate `RLMatrixPoolingHelper` if needed
   - Handle temporal observation windows

**Sources:** [src/RLMatrix.Server/README.md:40-88]()

---

## Comparison: Source Generation vs Manual Implementation

### Code Comparison

Here's the same environment implemented both ways:

**Source Generation Approach:**
```csharp
[RLMatrixEnvironment]
public partial class CartPoleGen
{
    private float position, velocity, angle, angularVelocity;
    
    [RLMatrixObservation]
    public float[] GetState() => new[] { position, velocity, angle, angularVelocity };
    
    [RLMatrixActionDiscrete(2)]
    public void ApplyForce(int direction) { /* physics update */ }
    
    [RLMatrixReward]
    public float GetReward() => angle < 0.2f ? 1f : 0f;
    
    [RLMatrixDone]
    public bool IsDone() => Math.Abs(angle) > 0.5f;
    
    [RLMatrixReset]
    public void ResetState() { position = velocity = angle = angularVelocity = 0f; }
}
```

**Manual Implementation:**
```csharp
public class CartPoleManual : IEnvironmentAsync<float[]>
{
    private float position, velocity, angle, angularVelocity;
    
    public OneOf<int, (int, int)> stateSize { get; set; } = 4;
    public int[] actionSize { get; set; } = new[] { 2 };
    
    public Task<float[]> GetCurrentState()
    {
        return Task.FromResult(new[] { position, velocity, angle, angularVelocity });
    }
    
    public Task<(float, bool)> Step(int[] actions)
    {
        // Apply force based on actions[0]
        // Update physics
        float reward = Math.Abs(angle) < 0.2f ? 1f : 0f;
        bool done = Math.Abs(angle) > 0.5f;
        return Task.FromResult((reward, done));
    }
    
    public Task Reset()
    {
        position = velocity = angle = angularVelocity = 0f;
        return Task.CompletedTask;
    }
}
```

### Feature Matrix

| Feature | Source Generation | Manual Implementation |
|---------|-------------------|----------------------|
| Lines of Code | ~20-30 typical | ~50-100 typical |
| Observation Pooling | Automatic via `RLInit()` | Manual `RLMatrixPoolingHelper` integration |
| Episode Management | Automatic (hard/soft termination) | Manual tracking required |
| Multi-head Actions | Automatic dispatch | Manual routing required |
| Custom State Types | Limited (float[] only) | Full flexibility |
| Debugging | Generated code in IDE | Direct source |
| Performance Overhead | Minimal (method calls) | None |

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:152-177](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:188-223]()

---

## Integration with RLMatrix Components

Both approaches produce environments that integrate seamlessly with the training system:

```mermaid
graph LR
    UserEnv["User Environment<br/>(Source Gen or Manual)"]
    Interface["IEnvironmentAsync or<br/>IContinuousEnvironmentAsync"]
    RolloutAgent["LocalDiscreteRolloutAgent or<br/>LocalContinuousRolloutAgent"]
    PPOAgent["LocalDiscretePPOAgent or<br/>LocalContinuousPPOAgent"]
    NeuralNet["TorchSharp Neural Networks"]
    
    UserEnv --> Interface
    Interface --> RolloutAgent
    RolloutAgent --> PPOAgent
    PPOAgent --> NeuralNet
    
    linkStyle default stroke-width:2px
```

**Diagram: Environment Integration Flow**

The environment interface serves as the contract between user code and the RL agent system. Regardless of implementation approach, the environment must:

1. Provide state observations when requested via `GetCurrentState()`
2. Execute actions and return rewards via `Step()`
3. Reset to initial conditions via `Reset()`
4. Declare state and action dimensions via properties

**Sources:** [README.md:91-101](), [src/RLMatrix/Agents/Common/Transition.cs:11-40]()

---

## Observation Pooling Support

Both approaches support **observation pooling**, which creates temporal observation windows by concatenating multiple consecutive observations. This is useful for:
- Partially observable environments
- Problems requiring velocity/acceleration information
- Environments where single observations don't capture full state

### Source Generation Pooling

In source-generated environments, pooling is configured in the `RLInit()` method:

```csharp
var env = new MyEnvironment().RLInit(
    poolingRate: 5,           // Pool 5 observations
    maxStepsHard: 1000,       // Hard episode limit
    maxStepsSoft: 200         // Soft episode limit
);
```

The generated code automatically:
- Instantiates `RLMatrixPoolingHelper`
- Buffers observations over multiple steps
- Prepends truncation flags to each observation
- Manages `GhostStep()` for intermediate simulation steps

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:152-177](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:236-249]()

### Manual Pooling Integration

Manual implementations must integrate `RLMatrixPoolingHelper` directly:

```csharp
private RLMatrixPoolingHelper _poolingHelper;

public void Initialize(int poolingRate)
{
    _poolingHelper = new RLMatrixPoolingHelper(
        poolingRate, 
        actionSize.Length, 
        GetRawObservations
    );
}

public Task<float[]> GetCurrentState()
{
    return Task.FromResult(_poolingHelper.GetPooledObservations());
}
```

For details on observation pooling mechanics, see [Observation Pooling](#2.4).

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:138-139](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:163-168]()

---

## Extra Observation Sources

Both approaches support **extra observation sources** via the `IRLMatrixExtraObservationSource` interface, which allows modular observation injection:

```mermaid
classDiagram
    class IRLMatrixExtraObservationSource {
        <<interface>>
        +GetObservationSize() int
        +GetObservations() float[]
    }
    
    class TimeObservationSource {
        +GetObservationSize() int
        +GetObservations() float[]
    }
    
    class PositionalObservationSource {
        +GetObservationSize() int
        +GetObservations() float[]
    }
    
    class Environment {
        -List~IRLMatrixExtraObservationSource~ _extraObservationSources
        -_GetAllObservations() float[]
    }
    
    IRLMatrixExtraObservationSource <|.. TimeObservationSource
    IRLMatrixExtraObservationSource <|.. PositionalObservationSource
    Environment o-- IRLMatrixExtraObservationSource
```

**Diagram: Extra Observation Source Pattern**

Extra observation sources enable:
- Modular observation composition
- Reusable observation components across environments
- Easy addition/removal of observation features without modifying core environment logic

Example usage:
```csharp
var timeSource = new TimeObservationSource();
var extraSources = new List<IRLMatrixExtraObservationSource> { timeSource };

var env = new MyEnvironment().RLInit(
    poolingRate: 1,
    maxStepsHard: 1000,
    maxStepsSoft: 100,
    extraObservationSources: extraSources
);
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:140-141](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:162](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:251-256]()

---

## Choosing Your Approach

Use this decision tree to select the appropriate approach:

```mermaid
graph TD
    Start["Need to create<br/>RL environment?"]
    GameEngine{"Integrating with<br/>game engine?"}
    SourceGenOK{"Standard discrete/continuous<br/>actions sufficient?"}
    CustomState{"Need custom<br/>state types?"}
    UseSourceGen["Use Source Generation<br/>(RLMatrix.Toolkit)"]
    UseManual["Use Manual<br/>Implementation"]
    
    Start --> GameEngine
    GameEngine -->|Yes| SourceGenOK
    GameEngine -->|No| CustomState
    SourceGenOK -->|Yes| UseSourceGen
    SourceGenOK -->|No| UseManual
    CustomState -->|Yes| UseManual
    CustomState -->|No| UseSourceGen
    
    linkStyle default stroke-width:2px
```

**Diagram: Environment Approach Decision Tree**

**General recommendation:** Start with source generation unless you have specific requirements that necessitate manual implementation. The source generator handles most common patterns and significantly reduces development time.

**Sources:** [README.md:26](), [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj:1-36]()

---

## Next Steps

- For detailed source generator usage including all attributes and advanced features, see [Using the Source Generator](#3.1)
- For manual implementation examples and best practices, see [Manual Environment Implementation](#3.2)
- For action space configuration (discrete, continuous, multi-head), see [Action Spaces](#3.3)
- For training your environment, see [Training Modes](#4)

**Sources:** [README.md:17-46](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:1-523]()

---

