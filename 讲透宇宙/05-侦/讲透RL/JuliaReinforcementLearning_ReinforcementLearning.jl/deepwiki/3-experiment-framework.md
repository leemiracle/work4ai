<!-- source: DeepWiki mcp.deepwiki.com · repo JuliaReinforcementLearning/ReinforcementLearning.jl · page 3 Experiment Framework · fetched 2026-12-07 -->

# Experiment Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.all-contributorsrc](.all-contributorsrc)
- [.codecov.yml](.codecov.yml)
- [CITATION.bib](CITATION.bib)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [docs/homepage/guide/index.md](docs/homepage/guide/index.md)
- [docs/src/How_to_use_hooks.md](docs/src/How_to_use_hooks.md)
- [docs/src/How_to_write_a_customized_environment.md](docs/src/How_to_write_a_customized_environment.md)
- [docs/src/non_episodic.md](docs/src/non_episodic.md)
- [docs/src/tutorial.md](docs/src/tutorial.md)
- [src/ReinforcementLearningCore/src/core/hooks.jl](src/ReinforcementLearningCore/src/core/hooks.jl)
- [src/ReinforcementLearningCore/src/core/run.jl](src/ReinforcementLearningCore/src/core/run.jl)
- [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl](src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl)
- [src/ReinforcementLearningCore/src/policies/random_policy.jl](src/ReinforcementLearningCore/src/policies/random_policy.jl)
- [src/ReinforcementLearningCore/test/core/base.jl](src/ReinforcementLearningCore/test/core/base.jl)
- [src/ReinforcementLearningCore/test/core/hooks.jl](src/ReinforcementLearningCore/test/core/hooks.jl)
- [src/ReinforcementLearningCore/test/policies/multi_agent.jl](src/ReinforcementLearningCore/test/policies/multi_agent.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/StockTradingEnv.jl)

</details>



This document covers the experiment orchestration system in ReinforcementLearning.jl, which provides a declarative approach to running reinforcement learning experiments. The framework centers around the `run()` function and uses a stage-based execution model with hooks for data collection and custom logic injection.

For information about specific policies and learning algorithms, see [Policies and Learning](#5). For details about environments, see [Environments](#4). For hook-specific documentation, see [Hooks and Data Collection](#3.2).

## Core Components Overview

The experiment framework consists of four main components that work together:

```mermaid
graph TB
    subgraph "Core Experiment Components"
        Exp["Experiment"]
        Policy["AbstractPolicy"]
        Env["AbstractEnv"] 
        StopCond["AbstractStopCondition"]
        Hook["AbstractHook"]
    end
    
    subgraph "Execution Engine"
        Run["run()"]
        InternalRun["_run()"]
    end
    
    subgraph "Execution Stages"
        PreExp["PreExperimentStage()"]
        PreEpi["PreEpisodeStage()"]
        PreAct["PreActStage()"]
        PostAct["PostActStage()"]
        PostEpi["PostEpisodeStage()"]
        PostExp["PostExperimentStage()"]
    end
    
    Exp --> Policy
    Exp --> Env
    Exp --> StopCond
    Exp --> Hook
    
    Run --> InternalRun
    InternalRun --> PreExp
    PreExp --> PreEpi
    PreEpi --> PreAct
    PreAct --> PostAct
    PostAct --> PostEpi
    PostEpi --> PostExp
```

Sources: [src/ReinforcementLearningCore/src/core/run.jl:1-79](), [src/ReinforcementLearningCore/src/core/hooks.jl:18-31]()

## Experiment Struct

The `Experiment` struct serves as a container for all experiment components:

```mermaid
graph LR
    subgraph "Experiment Structure"
        ExpStruct["Experiment"]
        PolicyField["policy::AbstractPolicy"]
        EnvField["env::AbstractEnv"]
        StopField["stop_condition::AbstractStopCondition"]
        HookField["hook::AbstractHook"]
    end
    
    ExpStruct --> PolicyField
    ExpStruct --> EnvField  
    ExpStruct --> StopField
    ExpStruct --> HookField
    
    subgraph "Usage"
        RunExp["run(experiment)"]
        RunDirect["run(policy, env, stop_condition, hook)"]
    end
    
    ExpStruct --> RunExp
    PolicyField --> RunDirect
    EnvField --> RunDirect
    StopField --> RunDirect
    HookField --> RunDirect
```

The `Experiment` struct is defined as a simple container that enables both direct usage and component-based construction:

| Field | Type | Purpose |
|-------|------|---------|
| `policy` | `AbstractPolicy` | Decision-making component |
| `env` | `AbstractEnv` | Environment to interact with |
| `stop_condition` | `AbstractStopCondition` | Termination criteria |
| `hook` | `AbstractHook` | Data collection and custom logic |

Sources: [src/ReinforcementLearningCore/src/core/run.jl:3-13]()

## Execution Stages

The experiment framework uses a stage-based execution model that allows fine-grained control over when different operations occur:

```mermaid
graph TD
    subgraph "Experiment Lifecycle"
        Start["Experiment Start"]
        PreExpStage["PreExperimentStage()"]
        EpisodeLoop["Episode Loop"]
        PreEpiStage["PreEpisodeStage()"]
        StepLoop["Step Loop"]
        PreActStage["PreActStage()"]
        Plan["plan!(policy, env)"]
        Act["act!(env, action)"]
        PostActStage["PostActStage()"]
        CheckStop["check!(stop_condition)"]
        PostEpiStage["PostEpisodeStage()"]
        PostExpStage["PostExperimentStage()"]
        End["Experiment End"]
    end
    
    Start --> PreExpStage
    PreExpStage --> EpisodeLoop
    EpisodeLoop --> PreEpiStage
    PreEpiStage --> StepLoop
    StepLoop --> PreActStage
    PreActStage --> Plan
    Plan --> Act
    Act --> PostActStage
    PostActStage --> CheckStop
    CheckStop -->|"Continue"| PreActStage
    CheckStop -->|"Stop or Episode End"| PostEpiStage
    PostEpiStage -->|"Continue"| PreEpiStage
    PostEpiStage -->|"Stop"| PostExpStage
    PostExpStage --> End
```

Each stage serves a specific purpose in the execution flow:

| Stage | When Called | Purpose |
|-------|-------------|---------|
| `PreExperimentStage` | Once at experiment start | Initialize experiment-wide state |
| `PreEpisodeStage` | Start of each episode | Reset episode-specific state |
| `PreActStage` | Before each action | Prepare for action selection |
| `PostActStage` | After each action | Process action results |
| `PostEpisodeStage` | End of each episode | Finalize episode data |
| `PostExperimentStage` | Once at experiment end | Cleanup and final processing |

Sources: [src/ReinforcementLearningCore/src/core/run.jl:36-78](), [src/ReinforcementLearningCore/src/core/hooks.jl:50-55]()

## Hook System Integration

The hook system provides the mechanism for injecting custom logic at each execution stage:

```mermaid
graph TB
    subgraph "Hook Architecture"
        AbstractHookType["AbstractHook"]
        ComposedHookType["ComposedHook"]
        EmptyHookType["EmptyHook"]
        
        subgraph "Built-in Hooks"
            StepsHook["StepsPerEpisode"]
            RewardsHook["RewardsPerEpisode"] 
            TotalRewardHook["TotalRewardPerEpisode"]
            TimeHook["TimePerStep"]
            DoEveryNStepsHook["DoEveryNSteps"]
            DoEveryNEpisodesHook["DoEveryNEpisodes"]
        end
    end
    
    subgraph "Hook Execution"
        PushMethod["push!(hook, stage, policy, env)"]
        StageDispatch["Stage-based dispatch"]
    end
    
    AbstractHookType --> ComposedHookType
    AbstractHookType --> EmptyHookType
    AbstractHookType --> StepsHook
    AbstractHookType --> RewardsHook
    AbstractHookType --> TotalRewardHook
    AbstractHookType --> TimeHook
    AbstractHookType --> DoEveryNStepsHook
    AbstractHookType --> DoEveryNEpisodesHook
    
    ComposedHookType --> PushMethod
    PushMethod --> StageDispatch
```

Hooks are called at each stage using the `push!` method, allowing for flexible composition and custom behavior injection. The `ComposedHook` type enables combining multiple hooks using the `+` operator.

Sources: [src/ReinforcementLearningCore/src/core/hooks.jl:31-78](), [src/ReinforcementLearningCore/src/core/hooks.jl:82-308]()

## Multi-Agent Support

The experiment framework supports multi-agent environments through specialized execution paths:

```mermaid
graph TB
    subgraph "Multi-Agent Execution"
        MultiPolicy["MultiAgentPolicy"]
        MultiHook["MultiAgentHook"]
        PlayerTuple["PlayerTuple"]
        
        subgraph "Execution Modes"
            Sequential["Sequential"]
            Simultaneous["Simultaneous"]
        end
        
        subgraph "Player Management"
            CurrentPlayerIter["CurrentPlayerIterator"]
            NextPlayer["next_player!()"]
        end
    end
    
    MultiPolicy --> PlayerTuple
    MultiHook --> PlayerTuple
    MultiPolicy --> Sequential
    MultiPolicy --> Simultaneous
    Sequential --> CurrentPlayerIter
    CurrentPlayerIter --> NextPlayer
```

The framework automatically dispatches to appropriate execution modes based on the environment's `DynamicStyle` trait, handling both sequential turn-based games and simultaneous multi-agent scenarios.

Sources: [src/ReinforcementLearningCore/src/policies/agent/multi_agent.jl:92-201]()

## Reset Conditions

The framework supports flexible reset conditions beyond simple environment termination:

| Reset Condition | Purpose |
|-----------------|---------|
| `ResetIfEnvTerminated` | Default - reset when environment signals termination |
| `ResetAfterNSteps` | Reset after fixed number of steps (for non-episodic tasks) |
| Custom conditions | User-defined reset logic |

This separation allows proper handling of both episodic and continuing tasks without incorrectly bootstrapping terminal state values to zero.

Sources: [docs/src/non_episodic.md:1-47]()

## Example Usage Patterns

### Basic Experiment Setup

The framework supports both direct function calls and structured experiment objects:

```julia
# Direct function call
run(
    RandomPolicy(),
    CartPoleEnv(), 
    StopAfterNEpisodes(1000),
    TotalRewardPerEpisode()
)

# Using Experiment struct
experiment = Experiment(
    RandomPolicy(),
    CartPoleEnv(),
    StopAfterNEpisodes(1000), 
    TotalRewardPerEpisode()
)
run(experiment)
```

### Hook Composition

Multiple hooks can be combined using the `+` operator:

```julia
composed_hook = TotalRewardPerEpisode() + 
                StepsPerEpisode() + 
                DoEveryNSteps(n=100) do t, agent, env
                    println("Step $t completed")
                end
```

Sources: [README.md:40-51](), [src/ReinforcementLearningCore/test/core/base.jl:59-84]()

---

