<!-- source: DeepWiki mcp.deepwiki.com · repo FilippoAiraldi/mpc-reinforcement-learning · page 4 MPC Integration · fetched 2026-12-07 -->

# MPC Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [src/mpcrl/agents/common/agent.py](src/mpcrl/agents/common/agent.py)
- [src/mpcrl/core/warmstart.py](src/mpcrl/core/warmstart.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document explains how Model Predictive Control (MPC) serves as both policy provider and function approximator in the MPCRL framework. The MPC controller acts as the core component that bridges optimal control theory with reinforcement learning by providing actions to the environment while simultaneously approximating value functions used in RL algorithms.

For information about specific RL agents that use MPC integration, see [Agents](#3). For details about learnable parameter management within MPC controllers, see [Learnable Parameters](#2.1). For warmstart strategies specific to MPC solvers, see [Warm Start Strategies](#4.1).

## MPC as Policy Provider and Function Approximator

The fundamental innovation of the MPCRL framework is using a single parametrized MPC controller to serve dual roles in the reinforcement learning loop. The MPC controller with parameters θ provides:

1. **Policy Provider**: Computes optimal actions given current state
2. **Value Function Approximator**: Estimates state value V_θ(s) and action-value Q_θ(s,a) functions

```mermaid
graph TD
    State["State s"] --> MPC["MPC Controller θ"]
    MPC --> Action["Optimal Action u*"]
    MPC --> V["State Value V_θ(s)"]
    MPC --> Q["Action Value Q_θ(s,a)"]
    
    Action --> Env["Environment"]
    Env --> Reward["Reward r"]
    Env --> NextState["Next State s'"]
    
    V --> RL["RL Algorithm"]
    Q --> RL
    Reward --> RL
    NextState --> RL
    
    RL --> ParamUpdate["Parameter Update Δθ"]
    ParamUpdate --> MPC
```

**MPC Integration in MPCRL Framework**

Sources: [src/mpcrl/agents/common/agent.py:40-57](), [docs/index.rst:28-38]()

## Agent-MPC Integration Architecture

The `Agent` class in MPCRL implements the core integration between MPC controllers and RL algorithms. Each agent maintains separate MPC instances for different value function approximations:

```mermaid
graph LR
    Agent["Agent[SymType]"] --> V_MPC["self._V: Mpc[SymType]"]
    Agent --> Q_MPC["self._Q: Mpc[SymType]"]
    Agent --> OriginalMPC["Original MPC"]
    
    V_MPC --> StateValue["V_θ(s)"]
    Q_MPC --> ActionValue["Q_θ(s,a)"]
    OriginalMPC --> Policy["π_θ(s)"]
    
    Agent --> Exploration["ExplorationStrategy"]
    Agent --> Warmstart["WarmStartStrategy"]
    Agent --> FixedParams["fixed_parameters"]
```

**Agent Class MPC Integration Components**

The agent creates modified versions of the original MPC for value function approximation:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `self._V` | State value function V_θ(s) | MPC with cost perturbation |
| `self._Q` | Action-value function Q_θ(s,a) | MPC with action constraint |
| Original MPC | Policy provider π_θ(s) | Unmodified MPC controller |

Sources: [src/mpcrl/agents/common/agent.py:169-170](), [src/mpcrl/agents/common/agent.py:189-198]()

## Value Function Setup and Constraints

The MPC integration involves creating specialized parameter and constraint configurations for value function approximation:

```mermaid
graph TD
    SetupVQ["_setup_V_and_Q()"] --> CostPerturbParam["cost_perturbation_parameter"]
    SetupVQ --> InitActionParam["init_action_parameter"]
    SetupVQ --> InitActionConstraint["init_action_constraint"]
    
    CostPerturbParam --> V_Function["V_θ(s) Approximation"]
    InitActionParam --> Q_Function["Q_θ(s,a) Approximation"]
    InitActionConstraint --> Q_Function
    
    V_Function --> PerturbMethod["cost_perturbation_method = 'normal'"]
    Q_Function --> BoundRemoval["remove_bounds_on_initial_action"]
```

**MPC Value Function Parameter Configuration**

The framework uses specific parameter names for MPC modifications:

| Parameter | Default Name | Purpose |
|-----------|--------------|---------|
| `cost_perturbation_parameter` | `"cost_perturbation"` | Perturbs cost in V_θ(s) |
| `init_action_parameter` | `"a_init"` | Initial action for Q_θ(s,a) |
| `init_action_constraint` | `"a_init"` | Constraint for Q_θ(s,a) |

Sources: [src/mpcrl/agents/common/agent.py:110-127]()

## MPC Solver Integration and Warmstarting

The MPCRL framework integrates sophisticated warmstart strategies to improve MPC solver performance and handle nonlinear, non-convex optimization problems:

```mermaid
graph TD
    WarmStart["WarmStartStrategy"] --> StorePolicy["store_always: bool"]
    WarmStart --> StructuredPoints["structured_points"]
    WarmStart --> RandomPoints["random_points"]
    
    StructuredPoints --> StructuredGen["StructuredStartPoints"]
    RandomPoints --> RandomGen["RandomStartPoints"]
    
    StructuredGen --> InitCond["Initial Conditions"]
    RandomGen --> InitCond
    PrevSol["Previous Solution"] --> InitCond
    
    InitCond --> MPCSolver["MPC NLP Solver"]
    MPCSolver --> Solution["Optimal Solution"]
    Solution --> NextIteration["Next MPC Call"]
```

**Warmstart Strategy Integration with MPC**

The `WarmStartStrategy` class provides multiple approaches for initializing MPC solvers:

| Strategy Type | Configuration | Purpose |
|---------------|---------------|---------|
| `"last-successful"` | `store_always = False` | Use last successful solution |
| `"last"` | `store_always = True` | Use last solution regardless |
| Random Points | `RandomStartPoints` | Generate random initial guesses |
| Structured Points | `StructuredStartPoints` | Generate structured initial guesses |

Sources: [src/mpcrl/core/warmstart.py:39-80](), [src/mpcrl/core/warmstart.py:95-135]()

## Multistart MPC Integration

For highly nonlinear problems, the framework supports multistart MPC controllers that solve the same optimization problem multiple times with different initial conditions:

```mermaid
graph LR
    MultiMPC["MultistartNlp MPC"] --> StartPoint1["Start Point 1"]
    MultiMPC --> StartPoint2["Start Point 2"]
    MultiMPC --> StartPointN["Start Point N"]
    
    StartPoint1 --> Solver1["NLP Solver 1"]
    StartPoint2 --> Solver2["NLP Solver 2"] 
    StartPointN --> SolverN["NLP Solver N"]
    
    Solver1 --> Solution1["Solution 1"]
    Solver2 --> Solution2["Solution 2"]
    SolverN --> SolutionN["Solution N"]
    
    Solution1 --> BestSol["Best Solution"]
    Solution2 --> BestSol
    SolutionN --> BestSol
```

**Multistart MPC Architecture**

The framework validates multistart configurations to ensure compatibility between warmstart strategies and MPC multistart capabilities:

```python
# Validation logic from agent initialization
if mpc.is_multi and ws_points != 0 and mpc.nlp.starts - ws_points not in (0, 1):
    raise ValueError("Incompatible multistart and warmstart configuration")
```

Sources: [src/mpcrl/agents/common/agent.py:146-157]()

## Practical MPC Integration Examples

The test suite demonstrates several patterns for integrating MPC controllers with RL agents:

### Q-Learning MPC Integration

```mermaid
graph TD
    QLearningMPC["QLearningLinearMpc()"] --> LearnablePars["LearnableParametersDict"]
    LearnablePars --> LstdAgent["LstdQLearningAgent"]
    
    LstdAgent --> UpdateStrategy["update_strategy=1"]
    LstdAgent --> Optimizer["NewtonMethod"]
    LstdAgent --> DiscountFactor["discount_factor"]
    
    Environment["MonitorEpisodes(TimeLimit(LtiSystem))"] --> LstdAgent
    LstdAgent --> Training["agent.train()"]
```

**Q-Learning Agent MPC Integration**

Sources: [tests/test_examples.py:65-98]()

### DPG MPC Integration

```mermaid
graph TD
    DpgMPC["DpgLinearMpc()"] --> DpgPars["LearnableParametersDict"]
    DpgPars --> DpgAgent["LstdDpgAgent"]
    
    DpgAgent --> RolloutLength["rollout_length=50"]
    DpgAgent --> GradientDescent["GradientDescent"]
    DpgAgent --> GreedyExploration["GreedyExploration"]
    
    DpgEnvironment["MonitorEpisodes(TimeLimit(DpgLtiSystem))"] --> DpgAgent
    DpgAgent --> DpgTraining["agent.train()"]
```

**DPG Agent MPC Integration**

Sources: [tests/test_examples.py:129-165]()

### Global Optimization MPC Integration

For gradient-free optimization, the framework supports Bayesian optimization integration:

```mermaid
graph TD
    CstrMPC["get_cstr_mpc()"] --> MultistartMPC["multistart=4"]
    MultistartMPC --> GlobOptAgent["GlobOptLearningAgent"]
    
    RandomStartPoints["RandomStartPoints"] --> WarmstartStrategy["WarmStartStrategy"]
    WarmstartStrategy --> GlobOptAgent
    
    BoTorchOpt["BoTorchOptimizer"] --> GlobOptAgent
    LearnableParams["LearnableParametersDict"] --> GlobOptAgent
    
    CstrEnv["NoisyFilterObservation(CstrEnv)"] --> GlobOptAgent
```

**Global Optimization MPC Integration**

Sources: [tests/test_examples.py:199-239]()

---

