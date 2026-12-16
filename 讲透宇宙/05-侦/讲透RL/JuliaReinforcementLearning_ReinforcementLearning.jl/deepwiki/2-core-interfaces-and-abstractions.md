<!-- source: DeepWiki mcp.deepwiki.com · repo JuliaReinforcementLearning/ReinforcementLearning.jl · page 2 Core Interfaces and Abstractions · fetched 2026-12-07 -->

# Core Interfaces and Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ReinforcementLearningBase/README.md](src/ReinforcementLearningBase/README.md)
- [src/ReinforcementLearningBase/src/CommonRLInterface.jl](src/ReinforcementLearningBase/src/CommonRLInterface.jl)
- [src/ReinforcementLearningBase/src/ReinforcementLearningBase.jl](src/ReinforcementLearningBase/src/ReinforcementLearningBase.jl)
- [src/ReinforcementLearningBase/src/base.jl](src/ReinforcementLearningBase/src/base.jl)
- [src/ReinforcementLearningBase/src/interface.jl](src/ReinforcementLearningBase/src/interface.jl)
- [src/ReinforcementLearningBase/test/runtests.jl](src/ReinforcementLearningBase/test/runtests.jl)

</details>



## Purpose and Scope

This document covers the foundational interfaces and abstractions that form the backbone of ReinforcementLearning.jl. It focuses on the two core abstract types - `AbstractPolicy` and `AbstractEnv` - and the comprehensive trait system that enables type-safe, extensible reinforcement learning implementations.

For detailed implementation guides on environments, see [Environment Interface](#2.1). For policy implementation specifics, see [Policy Interface](#2.2). For interoperability with external frameworks, see [CommonRL Interface Integration](#2.3).

## Core Abstractions Overview

ReinforcementLearning.jl is built around two fundamental abstractions that capture the essential components of any reinforcement learning system:

```mermaid
graph TB
    subgraph "Core Abstractions"
        AbstractPolicy["AbstractPolicy<br/>🤖 Decision Making"]
        AbstractEnv["AbstractEnv<br/>🌍 Environment"]
    end
    
    subgraph "Policy Interface Methods"
        plan_func["plan!(π, env) → action"]
        optimise_func["optimise!(π, experience)"]
        prob_func["prob(π, env) → Distribution"]
        priority_func["priority(π, experience)"]
    end
    
    subgraph "Environment Interface Methods"
        act_func["act!(env, action, player)"]
        state_func["state(env, style, player)"]
        reward_func["reward(env, player)"]
        reset_func["reset!(env)"]
        is_terminated_func["is_terminated(env)"]
    end
    
    subgraph "Trait System"
        NumAgentStyle["NumAgentStyle"]
        DynamicStyle["DynamicStyle"] 
        InformationStyle["InformationStyle"]
        ChanceStyle["ChanceStyle"]
        RewardStyle["RewardStyle"]
        UtilityStyle["UtilityStyle"]
        ActionStyle["ActionStyle"]
        StateStyle["StateStyle"]
        EpisodeStyle["EpisodeStyle"]
    end
    
    AbstractPolicy --> plan_func
    AbstractPolicy --> optimise_func
    AbstractPolicy --> prob_func
    AbstractPolicy --> priority_func
    
    AbstractEnv --> act_func
    AbstractEnv --> state_func
    AbstractEnv --> reward_func
    AbstractEnv --> reset_func
    AbstractEnv --> is_terminated_func
    
    AbstractEnv --> NumAgentStyle
    AbstractEnv --> DynamicStyle
    AbstractEnv --> InformationStyle
    AbstractEnv --> ChanceStyle
    AbstractEnv --> RewardStyle
    AbstractEnv --> UtilityStyle
    AbstractEnv --> ActionStyle
    AbstractEnv --> StateStyle
    AbstractEnv --> EpisodeStyle
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:27-28](), [src/ReinforcementLearningBase/src/interface.jl:67](), [src/ReinforcementLearningBase/src/interface.jl:114-388]()

## AbstractPolicy Interface

The `AbstractPolicy` type defines the interface for all decision-making components in the framework. Policies encapsulate the logic for selecting actions given environmental states.

### Core Policy Methods

| Method | Purpose | Required |
|--------|---------|----------|
| `plan!(π, env)` | Primary action selection method | Yes |
| `optimise!(π, experience)` | Policy improvement from experience | Optional |
| `prob(π, env)` | Action probability distribution | Optional |
| `priority(π, experience)` | Experience prioritization | Optional |

The `plan!` method is the fundamental interface that takes an environment and returns an action. The policy may modify its internal state but must not modify the environment.

```mermaid
graph LR
    subgraph "Policy Execution Flow"
        env_state["env state"]
        plan_method["plan!(π, env)"]
        action_output["action"]
        
        env_state --> plan_method
        plan_method --> action_output
    end
    
    subgraph "Policy Learning Flow"
        experience["experience"]
        optimise_method["optimise!(π, experience)"]
        updated_policy["updated π"]
        
        experience --> optimise_method
        optimise_method --> updated_policy
    end
    
    subgraph "Policy Analysis Flow"
        env_for_prob["env state"]
        prob_method["prob(π, env)"]
        distribution["Distribution"]
        
        env_for_prob --> prob_method
        prob_method --> distribution
    end
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:11-28](), [src/ReinforcementLearningBase/src/interface.jl:31-56]()

## AbstractEnv Interface  

The `AbstractEnv` type provides a unified interface for all reinforcement learning environments, supporting single-agent, multi-agent, and complex game-theoretic scenarios.

### Essential Environment Methods

| Method | Purpose | Multi-Agent Support |
|--------|---------|-------------------|
| `act!(env, action, player)` | Execute action in environment | Yes |
| `state(env, style, player)` | Get current state | Yes |
| `reward(env, player)` | Get reward signal | Yes |
| `reset!(env)` | Reset environment to initial state | No |
| `is_terminated(env)` | Check termination status | No |
| `current_player(env)` | Get active player | Yes |
| `legal_action_space(env, player)` | Get valid actions | Yes |

### Environment Lifecycle

```mermaid
graph TB
    subgraph "Environment Lifecycle"
        reset_state["reset!(env)"]
        initial_state["Initial State"]
        
        game_loop_start["Game Loop Start"]
        get_state["state(env, player)"]
        get_actions["legal_action_space(env, player)"]
        policy_action["Policy selects action"]
        act_step["act!(env, action, player)"]
        get_reward["reward(env, player)"]
        check_term["is_terminated(env)"]
        
        next_player_check{"Multi-agent?"}
        next_player_call["next_player!(env)"]
        
        terminated_check{"Terminated?"}
        
        reset_state --> initial_state
        initial_state --> game_loop_start
        game_loop_start --> get_state
        get_state --> get_actions
        get_actions --> policy_action
        policy_action --> act_step
        act_step --> get_reward
        get_reward --> check_term
        check_term --> next_player_check
        next_player_check -->|"Yes"| next_player_call
        next_player_check -->|"No"| terminated_check
        next_player_call --> terminated_check
        terminated_check -->|"No"| game_loop_start
        terminated_check -->|"Yes"| reset_state
    end
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:435](), [src/ReinforcementLearningBase/src/interface.jl:519-532](), [src/ReinforcementLearningBase/src/interface.jl:569-582]()

## Trait System Architecture

The trait system provides a type-safe way to classify environments and enable specialized algorithm implementations. Each trait has specific constants and affects how environments behave.

### Agent Configuration Traits

| Trait | Values | Purpose |
|-------|--------|---------|
| `NumAgentStyle` | `SINGLE_AGENT`, `MultiAgent{N}` | Number of agents |
| `DynamicStyle` | `SEQUENTIAL`, `SIMULTANEOUS` | Turn-taking behavior |
| `InformationStyle` | `PERFECT_INFORMATION`, `IMPERFECT_INFORMATION` | State visibility |

### Game Mechanics Traits

| Trait | Values | Purpose |
|-------|--------|---------|
| `ChanceStyle` | `DETERMINISTIC`, `STOCHASTIC`, `EXPLICIT_STOCHASTIC`, `SAMPLED_STOCHASTIC` | Randomness handling |
| `RewardStyle` | `STEP_REWARD`, `TERMINAL_REWARD` | Reward timing |
| `UtilityStyle` | `ZERO_SUM`, `CONSTANT_SUM`, `GENERAL_SUM`, `IDENTICAL_UTILITY` | Reward relationships |

### Interface Configuration Traits

| Trait | Values | Purpose |
|-------|--------|---------|
| `ActionStyle` | `MINIMAL_ACTION_SET`, `FULL_ACTION_SET` | Action space completeness |
| `StateStyle` | `Observation{T}`, `InternalState{T}`, `InformationSet{T}`, `GoalState{T}` | State representations |
| `EpisodeStyle` | `Episodic`, `NeverEnding` | Episode termination |

```mermaid
graph TB
    subgraph "Trait Hierarchy"
        AbstractEnvStyle["AbstractEnvStyle"]
        
        AbstractNumAgentStyle["AbstractNumAgentStyle"]
        AbstractDynamicStyle["AbstractDynamicStyle"]
        AbstractInformationStyle["AbstractInformationStyle"]
        AbstractChanceStyle["AbstractChanceStyle"]
        AbstractRewardStyle["AbstractRewardStyle"]
        AbstractUtilityStyle["AbstractUtilityStyle"]
        AbstractActionStyle["AbstractActionStyle"]
        AbstractStateStyle["AbstractStateStyle"]
        AbstractEpisodeStyle["AbstractEpisodeStyle"]
        
        AbstractEnvStyle --> AbstractNumAgentStyle
        AbstractEnvStyle --> AbstractDynamicStyle
        AbstractEnvStyle --> AbstractInformationStyle
        AbstractEnvStyle --> AbstractChanceStyle
        AbstractEnvStyle --> AbstractRewardStyle
        AbstractEnvStyle --> AbstractUtilityStyle
        AbstractEnvStyle --> AbstractActionStyle
        AbstractStateStyle
        AbstractEpisodeStyle
    end
    
    subgraph "Concrete Trait Values"
        SingleAgent["SingleAgent"]
        MultiAgent_N["MultiAgent{N}"]
        Sequential["Sequential"]
        Simultaneous["Simultaneous"]
        PerfectInformation["PerfectInformation"]
        ImperfectInformation["ImperfectInformation"]
        Deterministic["Deterministic"]
        Stochastic["Stochastic"]
        StepReward["StepReward"]
        TerminalReward["TerminalReward"]
        ZeroSum["ZeroSum"]
        GeneralSum["GeneralSum"]
        MinimalActionSet["MinimalActionSet"]
        FullActionSet["FullActionSet"]
        Observation_T["Observation{T}"]
        InternalState_T["InternalState{T}"]
        Episodic["Episodic"]
        NeverEnding["NeverEnding"]
    end
    
    AbstractNumAgentStyle --> SingleAgent
    AbstractNumAgentStyle --> MultiAgent_N
    AbstractDynamicStyle --> Sequential
    AbstractDynamicStyle --> Simultaneous
    AbstractInformationStyle --> PerfectInformation
    AbstractInformationStyle --> ImperfectInformation
    AbstractChanceStyle --> Deterministic
    AbstractChanceStyle --> Stochastic
    AbstractRewardStyle --> StepReward
    AbstractRewardStyle --> TerminalReward
    AbstractUtilityStyle --> ZeroSum
    AbstractUtilityStyle --> GeneralSum
    AbstractActionStyle --> MinimalActionSet
    AbstractActionStyle --> FullActionSet
    AbstractStateStyle --> Observation_T
    AbstractStateStyle --> InternalState_T
    AbstractEpisodeStyle --> Episodic
    AbstractEpisodeStyle --> NeverEnding
```

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:80-116](), [src/ReinforcementLearningBase/src/interface.jl:121-146](), [src/ReinforcementLearningBase/src/interface.jl:152-173](), [src/ReinforcementLearningBase/src/interface.jl:179-235](), [src/ReinforcementLearningBase/src/interface.jl:241-267](), [src/ReinforcementLearningBase/src/interface.jl:273-310](), [src/ReinforcementLearningBase/src/interface.jl:316-343](), [src/ReinforcementLearningBase/src/interface.jl:349-394](), [src/ReinforcementLearningBase/src/interface.jl:400-408]()

## Extensibility and Interface Design

The interface design follows several key principles that enable extensibility:

### Default Implementations

Many interface methods provide sensible defaults that can be overridden as needed:

- `NumAgentStyle(env)` defaults to `SINGLE_AGENT`
- `DynamicStyle(env)` defaults to `SEQUENTIAL`  
- `InformationStyle(env)` defaults to `IMPERFECT_INFORMATION`
- `StateStyle(env)` defaults to `Observation{Any}()`

### Multi-Agent Dispatch

The framework uses multiple dispatch to handle single-agent vs multi-agent scenarios seamlessly:

```mermaid
graph LR
    subgraph "Method Dispatch Pattern"
        base_method["reward(env::AbstractEnv, player=current_player(env))"]
        single_agent_impl["reward(env::AbstractEnv, ::DefaultPlayer)"]
        multi_agent_impl["reward(env::AbstractEnv, player::AbstractPlayer)"]
        
        base_method --> single_agent_impl
        base_method --> multi_agent_impl
    end
    
    subgraph "Player Types"
        DefaultPlayer["DefaultPlayer"]
        ChancePlayer["ChancePlayer"] 
        SimultaneousPlayer["SimultaneousPlayer"]
        Spectator["Spectator"]
        
        AbstractPlayer["AbstractPlayer"]
        AbstractPlayer --> DefaultPlayer
        AbstractPlayer --> ChancePlayer
        AbstractPlayer --> SimultaneousPlayer
    end
```

### Environment Testing Framework

The framework includes comprehensive testing utilities to validate interface implementations:

- `test_interfaces!(env)` - Validates core interface compliance
- `test_runnable!(env, n)` - Tests environment with random policies
- Copy semantics testing for reproducibility
- Multi-agent specific validation

**Sources:** [src/ReinforcementLearningBase/src/interface.jl:414-433](), [src/ReinforcementLearningBase/src/base.jl:77-200](), [src/ReinforcementLearningBase/src/base.jl:202-227]()

## Integration Points

### CommonRLInterface Compatibility

The framework provides bidirectional conversion with CommonRLInterface for ecosystem interoperability:

- `CommonRLEnv{T}` wraps `AbstractEnv` for CommonRL compatibility
- `RLBaseEnv{T}` wraps CommonRL environments for use in ReinforcementLearning.jl
- Automatic trait inference from CommonRL capabilities

### Environment Model Abstraction

The `AbstractEnvironmentModel` provides a foundation for model-based reinforcement learning approaches, supporting:

- Analytic gradient computation
- Sampling-based planning  
- Model-based data generation
- Value-equivalence prediction

**Sources:** [src/ReinforcementLearningBase/src/CommonRLInterface.jl:9-14](), [src/ReinforcementLearningBase/src/CommonRLInterface.jl:65-71](), [src/ReinforcementLearningBase/src/interface.jl:617-630]()

---

