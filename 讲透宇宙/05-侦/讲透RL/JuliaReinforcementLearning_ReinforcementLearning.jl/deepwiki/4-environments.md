<!-- source: DeepWiki mcp.deepwiki.com · repo JuliaReinforcementLearning/ReinforcementLearning.jl · page 4 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/homepage/blog/a_practical_introduction_to_RL.jl/index.html](docs/homepage/blog/a_practical_introduction_to_RL.jl/index.html)
- [docs/homepage/blog/ospp_final_term_report_210370741/index.md](docs/homepage/blog/ospp_final_term_report_210370741/index.md)
- [src/ReinforcementLearningEnvironments/README.md](src/ReinforcementLearningEnvironments/README.md)
- [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl](src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl)
- [src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl](src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/GraphShortestPathEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/GraphShortestPathEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl)
- [src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl](src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl)
- [src/ReinforcementLearningEnvironments/src/plots.jl](src/ReinforcementLearningEnvironments/src/plots.jl)
- [src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl](src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl)
- [src/ReinforcementLearningEnvironments/test/runtests.jl](src/ReinforcementLearningEnvironments/test/runtests.jl)

</details>



This document covers the environment ecosystem in ReinforcementLearning.jl, including built-in environments, third-party integrations, and the dynamic loading architecture that enables broad environment support with minimal dependencies. For information about implementing custom environments, see [Creating Custom Environments](#4.4). For environment wrappers and transformations, see [Environment Wrappers](#4.3).

## Environment Ecosystem Architecture

The ReinforcementLearningEnvironments.jl package serves as a comprehensive hub for reinforcement learning environments, implementing a modular architecture that separates built-in environments from third-party integrations through a dynamic loading system.

```mermaid
graph TB
    subgraph "ReinforcementLearningEnvironments.jl"
        MainModule["ReinforcementLearningEnvironments.jl<br/>Main Module"]
        BuiltIn["environments/environments.jl<br/>Built-in Environment Registry"]
        Converters["converters.jl<br/>Environment Converters"]
    end
    
    subgraph "Built-in Environments"
        Classic["Classic Control<br/>CartPoleEnv, MountainCarEnv<br/>PendulumEnv"]
        Games["Game Environments<br/>KuhnPokerEnv, MontyHallEnv<br/>TigerProblemEnv"]
        Bandits["Bandit Problems<br/>MultiArmBanditsEnv"]
        Graphs["Graph Problems<br/>GraphShortestPathEnv"]
    end
    
    subgraph "Third-party Integrations"
        AtariInteg["atari.jl<br/>@require ArcadeLearningEnvironment"]
        GymInteg["gym.jl<br/>@require PyCall"]
        PettingZooInteg["pettingzoo.jl<br/>@require PyCall"] 
        OpenSpielInteg["open_spiel.jl<br/>@require OpenSpiel"]
        SnakeInteg["snake.jl<br/>@require SnakeGames"]
        AcrobotInteg["AcrobotEnv.jl<br/>@require OrdinaryDiffEq"]
    end
    
    subgraph "External Dependencies"
        ALE["ArcadeLearningEnvironment<br/>Atari Games"]
        PyCall["PyCall<br/>Python Bridge"]
        OpenSpiel["OpenSpiel<br/>Game Theory"]
        SnakeGames["SnakeGames<br/>Snake Variants"]
        DiffEq["OrdinaryDiffEq<br/>Differential Equations"]
    end
    
    MainModule --> BuiltIn
    MainModule --> Converters
    
    BuiltIn --> Classic
    BuiltIn --> Games  
    BuiltIn --> Bandits
    BuiltIn --> Graphs
    
    MainModule -.->|"@require"| AtariInteg
    MainModule -.->|"@require"| GymInteg
    MainModule -.->|"@require"| PettingZooInteg
    MainModule -.->|"@require"| OpenSpielInteg
    MainModule -.->|"@require"| SnakeInteg
    MainModule -.->|"@require"| AcrobotInteg
    
    AtariInteg --> ALE
    GymInteg --> PyCall
    PettingZooInteg --> PyCall
    OpenSpielInteg --> OpenSpiel
    SnakeInteg --> SnakeGames
    AcrobotInteg --> DiffEq
```

**Environment Ecosystem Architecture**

The architecture enables the package to provide a wide range of environments while maintaining minimal required dependencies. Built-in environments have no external dependencies, while third-party environments are loaded conditionally when their dependencies are available.

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:1-37](), [src/ReinforcementLearningEnvironments/src/environments/environments.jl:11]()

## Dynamic Loading System

The package uses Julia's `@require` macro to implement conditional dependency loading, allowing users to access third-party environments only when the necessary dependencies are installed.

```mermaid
graph LR
    subgraph "Package Initialization"
        Init["__init__() Function"]
        RequireChecks["@require Dependency Checks"]
    end
    
    subgraph "Conditional Loading"
        AtariCheck["@require ArcadeLearningEnvironment<br/>UUID: b7f77d8d-088d-5e02-8ac0-89aab2acc977"]
        PyCallCheck["@require PyCall<br/>UUID: 438e738f-606a-5dbb-bf0a-cddfbfd45ab0"]
        OpenSpielCheck["@require OpenSpiel<br/>UUID: ceb70bd2-fe3f-44f0-b81f-41608acaf2f2"]
        SnakeCheck["@require SnakeGames<br/>UUID: 34dccd9f-48d6-4445-aa0f-8c2e373b5429"]
        DiffEqCheck["@require OrdinaryDiffEq<br/>UUID: 1dea7af3-3e70-54e6-95c3-0bf5283fa5ed"]
        PlotsCheck["@require Plots<br/>UUID: 91a5bcdd-55d7-5caf-9e0b-520d859cae80"]
    end
    
    subgraph "Environment Files"
        AtariFile["environments/3rd_party/atari.jl"]
        GymFile["environments/3rd_party/gym.jl"]
        PettingZooFile["environments/3rd_party/pettingzoo.jl"]
        OpenSpielFile["environments/3rd_party/open_spiel.jl"]
        SnakeFile["environments/3rd_party/snake.jl"]
        AcrobotFile["environments/3rd_party/AcrobotEnv.jl"]
        PlotsFile["plots.jl"]
    end
    
    Init --> RequireChecks
    RequireChecks --> AtariCheck
    RequireChecks --> PyCallCheck
    RequireChecks --> OpenSpielCheck
    RequireChecks --> SnakeCheck
    RequireChecks --> DiffEqCheck
    RequireChecks --> PlotsCheck
    
    AtariCheck -.->|"if available"| AtariFile
    PyCallCheck -.->|"if available"| GymFile
    PyCallCheck -.->|"if available"| PettingZooFile
    OpenSpielCheck -.->|"if available"| OpenSpielFile
    SnakeCheck -.->|"if available"| SnakeFile
    DiffEqCheck -.->|"if available"| AcrobotFile
    PlotsCheck -.->|"if available"| PlotsFile
```

**Dynamic Loading System with @require Macro**

The dynamic loading mechanism ensures that:
- Core functionality works without any optional dependencies
- Third-party environments become available when dependencies are installed
- PyCall enables multiple Python-based environment libraries (Gym, PettingZoo)
- Plotting functionality is conditionally available

**Sources:** [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:15-35]()

## Built-in Environments

ReinforcementLearningEnvironments.jl includes several built-in environments that require no external dependencies, covering classic control problems, game theory scenarios, and educational examples.

### Classic Control Environments

| Environment | Description | State Space | Action Space | Key Features |
|-------------|-------------|-------------|--------------|--------------|
| `CartPoleEnv` | Balance pole on moving cart | 4D continuous | Discrete (2) or Continuous | Configurable physics parameters |
| `MountainCarEnv` | Drive underpowered car up hill | 2D continuous | Discrete (3) or Continuous | Goal position and velocity constraints |
| `PendulumEnv` | Swing pendulum to upright position | 3D continuous | Discrete or Continuous | Torque limits and energy costs |

The `CartPoleEnv` implements the classic pole balancing problem with configurable parameters:

```mermaid
graph TB
    subgraph "CartPoleEnv Structure"
        CartPoleEnv["CartPoleEnv{T,ACT}"]
        Params["CartPoleEnvParams{T}<br/>gravity, masscart, masspole<br/>halflength, forcemag, dt<br/>thetathreshold, xthreshold<br/>max_steps"]
        State["state::Vector{T}<br/>[x, xdot, theta, thetadot]"]
        Action["action::ACT<br/>Int (discrete) or Float (continuous)"]
        Physics["_step! Function<br/>Physics simulation<br/>Termination checking"]
    end
    
    subgraph "Configuration Options"
        Discrete["Discrete Actions<br/>action ∈ {1, 2}<br/>mapped to {-1, 1} force"]
        Continuous["Continuous Actions<br/>action ∈ [-1, 1]<br/>direct force control"]
        Parameters["Configurable Parameters<br/>T=Float64, continuous=false<br/>gravity=9.8, dt=0.02<br/>Custom physics parameters"]
    end
    
    CartPoleEnv --> Params
    CartPoleEnv --> State
    CartPoleEnv --> Action
    Params --> Physics
    
    Action --> Discrete
    Action --> Continuous
    CartPoleEnv --> Parameters
```

**CartPoleEnv Architecture and Configuration**

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:1-141](), [src/ReinforcementLearningEnvironments/src/environments/examples/MountainCarEnv.jl:1-137](), [src/ReinforcementLearningEnvironments/src/environments/examples/PendulumEnv.jl:1-123]()

### Game Theory and Multi-Agent Environments

| Environment | Type | Players | Information | Key Concepts |
|-------------|------|---------|-------------|--------------|
| `KuhnPokerEnv` | Imperfect Information Game | 2 + Chance | Private cards | Sequential actions, bluffing |
| `MontyHallEnv` | Decision Problem | 1 | Full action set | Conditional probability |
| `TigerProblemEnv` | POMDP | 1 | Partial observation | Belief state, observation noise |
| `MultiArmBanditsEnv` | Bandit Problem | 1 | Minimal action set | Exploration vs exploitation |

The `KuhnPokerEnv` demonstrates implementation of games with chance players and imperfect information:

```mermaid
graph TB
    subgraph "KuhnPokerEnv Game Flow"
        Start["Game Start<br/>cards=[], actions=[]"]
        ChancePhase["Chance Player Phase<br/>Deal cards to players"]
        Player1["Player 1 Action<br/>pass or bet"]
        Player2["Player 2 Action<br/>pass or bet"]
        Resolution["Game Resolution<br/>Compare cards, calculate rewards"]
    end
    
    subgraph "Game State Components"
        Cards["cards::Vector{Symbol}<br/>[:J, :Q, :K] combinations"]
        Actions["actions::Vector{Symbol}<br/>[:pass, :bet] sequence"]
        Players["Players<br/>Player(1), Player(2)<br/>CHANCE_PLAYER"]
        Rewards["KUHN_POKER_REWARD_TABLE<br/>Terminal rewards based on<br/>cards and actions"]
    end
    
    subgraph "Information Structure"
        PrivateInfo["InformationSet{Tuple{Vararg{Symbol}}}<br/>Player sees own card + actions"]
        PublicInfo["Public State<br/>Action sequence visible"]
        ChanceInfo["Chance Player Info<br/>Cards dealt so far"]
    end
    
    Start --> ChancePhase
    ChancePhase --> Player1
    Player1 --> Player2
    Player2 --> Resolution
    
    ChancePhase --> Cards
    Player1 --> Actions
    Player2 --> Actions
    Resolution --> Rewards
    
    Cards --> PrivateInfo
    Actions --> PublicInfo
    Cards --> ChanceInfo
```

**KuhnPokerEnv Game Structure and Information Flow**

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:1-166](), [src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl:1-117](), [src/ReinforcementLearningEnvironments/src/environments/examples/TigerProblemEnv.jl:1-78](), [src/ReinforcementLearningEnvironments/src/environments/examples/MultiArmBanditsEnv.jl:1-101]()

## Third-party Environment Integration

The package supports several major third-party environment libraries through conditional loading, enabling access to hundreds of environments when the appropriate dependencies are installed.

### Python Environment Libraries

| Integration | Environments | Requirements | Key Features |
|-------------|--------------|--------------|--------------|
| OpenAI Gym | 100+ environments | PyCall, Python gym | Classic RL benchmarks |
| PettingZoo | Multi-agent environments | PyCall, Python pettingzoo | Cooperative and competitive games |
| Atari | Arcade Learning Environment | ArcadeLearningEnvironment.jl | Classic Atari games |
| OpenSpiel | Game theory environments | OpenSpiel.jl | Strategic games, tournaments |

### Specialized Environment Packages

The package also integrates with Julia-specific environment packages:

- **SnakeGames.jl**: Snake game variants for testing navigation algorithms
- **OrdinaryDiffEq.jl**: Enables `AcrobotEnv` with continuous dynamics simulation

The `AcrobotEnv` demonstrates integration with differential equation solvers for complex dynamics:

```mermaid
graph TB
    subgraph "AcrobotEnv Integration"
        AcrobotEnv["AcrobotEnv{T}<br/>Double pendulum dynamics"]
        Params["AcrobotEnvParams{T}<br/>link_length_a, link_length_b<br/>link_mass_a, link_mass_b<br/>Physical parameters"]
        ODESystem["OrdinaryDiffEq Integration<br/>dsdt() governing equations<br/>RK4 solver"]
    end
    
    subgraph "Dynamic Loading"
        RequireCheck["@require OrdinaryDiffEq<br/>UUID: 1dea7af3-3e70-54e6-95c3-0bf5283fa5ed"]
        IncludeFile["include('environments/3rd_party/AcrobotEnv.jl')"]
        ODEProblem["ODEProblem(dsdt, s_augmented, (0.0, dt), env)"]
        Solver["solve(ode, RK4())"]
    end
    
    subgraph "Physics Simulation"
        StateVector["s_augmented = [theta1, theta2, dtheta1, dtheta2, torque]"]
        Dynamics["dsdt function<br/>Compute derivatives<br/>Handle constraints"]
        Integration["Numerical integration<br/>dt timestep<br/>Velocity bounds"]
    end
    
    AcrobotEnv --> Params
    AcrobotEnv --> ODESystem
    
    RequireCheck --> IncludeFile
    IncludeFile --> ODEProblem
    ODEProblem --> Solver
    
    ODESystem --> StateVector
    StateVector --> Dynamics
    Dynamics --> Integration
```

**AcrobotEnv Integration with OrdinaryDiffEq**

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/3rd_party/AcrobotEnv.jl:1-226](), [src/ReinforcementLearningEnvironments/src/ReinforcementLearningEnvironments.jl:19-33]()

## Environment Interface and Traits

All environments in the ecosystem implement the `AbstractEnv` interface defined in ReinforcementLearningBase.jl, with trait functions that classify environment characteristics.

### Core Interface Methods

| Method | Purpose | Required/Optional |
|--------|---------|------------------|
| `act!(env, action)` | Execute action in environment | Required |
| `reset!(env)` | Reset environment to initial state | Required |
| `state(env, style, player)` | Get current state/observation | Required |
| `reward(env)` | Get current reward | Required |
| `is_terminated(env)` | Check if episode ended | Required |
| `action_space(env)` | Define valid actions | Required |
| `state_space(env)` | Define state space | Optional |

### Environment Trait System

Environments are classified using trait functions that describe their characteristics:

```mermaid
graph TB
    subgraph "Environment Traits"
        NumAgent["NumAgentStyle<br/>SINGLE_AGENT vs MultiAgent(n)"]
        Dynamic["DynamicStyle<br/>SEQUENTIAL vs SIMULTANEOUS"]
        ActionStyle["ActionStyle<br/>MINIMAL_ACTION_SET vs FULL_ACTION_SET"]
        InfoStyle["InformationStyle<br/>PERFECT_INFORMATION vs IMPERFECT_INFORMATION"]
        StateStyle["StateStyle<br/>Observation{T} vs InternalState{T}"]
        RewardStyle["RewardStyle<br/>STEP_REWARD vs TERMINAL_REWARD"]
        UtilityStyle["UtilityStyle<br/>ZERO_SUM vs GENERAL_SUM"]
        ChanceStyle["ChanceStyle<br/>DETERMINISTIC vs STOCHASTIC"]
    end
    
    subgraph "Example Classifications"
        CartPole["CartPoleEnv<br/>SINGLE_AGENT, SEQUENTIAL<br/>MINIMAL_ACTION_SET<br/>PERFECT_INFORMATION<br/>STEP_REWARD, DETERMINISTIC"]
        KuhnPoker["KuhnPokerEnv<br/>MultiAgent(2), SEQUENTIAL<br/>MINIMAL_ACTION_SET<br/>IMPERFECT_INFORMATION<br/>TERMINAL_REWARD, ZERO_SUM<br/>EXPLICIT_STOCHASTIC"]
        MontyHall["MontyHallEnv<br/>SINGLE_AGENT, SEQUENTIAL<br/>FULL_ACTION_SET<br/>IMPERFECT_INFORMATION<br/>TERMINAL_REWARD, STOCHASTIC"]
    end
    
    NumAgent --> CartPole
    Dynamic --> CartPole
    ActionStyle --> CartPole
    InfoStyle --> CartPole
    
    NumAgent --> KuhnPoker
    ActionStyle --> KuhnPoker
    InfoStyle --> KuhnPoker
    RewardStyle --> KuhnPoker
    
    ActionStyle --> MontyHall
    InfoStyle --> MontyHall
    ChanceStyle --> MontyHall
```

**Environment Trait Classification System**

The trait system enables algorithms to automatically adapt to different environment types and provides compile-time optimizations for environment-specific behaviors.

**Sources:** [src/ReinforcementLearningEnvironments/src/environments/examples/CartPoleEnv.jl:84-96](), [src/ReinforcementLearningEnvironments/src/environments/examples/KuhnPokerEnv.jl:158-166](), [src/ReinforcementLearningEnvironments/src/environments/examples/MontyHallEnv.jl:109-116]()

## Testing and Validation

The package includes comprehensive testing infrastructure to ensure environment implementations follow the standard interface and behave correctly.

### Test Infrastructure

| Test Type | Purpose | Implementation |
|-----------|---------|----------------|
| Interface Tests | Verify required methods | `RLBase.test_interfaces!(env)` |
| Runnable Tests | Check episode execution | `RLBase.test_runnable!(env)` |
| Integration Tests | Test third-party loading | Conditional test execution |
| Environment-Specific Tests | Validate domain logic | Custom test scenarios |

The testing system automatically validates that environments implement the required interface correctly and can execute complete episodes without errors.

**Sources:** [src/ReinforcementLearningEnvironments/test/environments/examples/cart_pole.jl:1-12](), [src/ReinforcementLearningEnvironments/test/runtests.jl:1-28]()

---

