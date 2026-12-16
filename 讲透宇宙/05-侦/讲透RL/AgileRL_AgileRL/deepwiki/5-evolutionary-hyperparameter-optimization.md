<!-- source: DeepWiki mcp.deepwiki.com · repo AgileRL/AgileRL · page 5 Evolutionary Hyperparameter Optimization · fetched 2026-11-13 -->

# Evolutionary Hyperparameter Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agilerl/hpo/mutation.py](agilerl/hpo/mutation.py)
- [agilerl/protocols.py](agilerl/protocols.py)
- [agilerl/utils/utils.py](agilerl/utils/utils.py)
- [docs/api/components/replay_buffer.rst](docs/api/components/replay_buffer.rst)
- [docs/api/hpo/mutation.rst](docs/api/hpo/mutation.rst)
- [docs/api/hpo/tournament.rst](docs/api/hpo/tournament.rst)
- [tests/test_hpo/test_mutation.py](tests/test_hpo/test_mutation.py)

</details>





This document covers AgileRL's core evolutionary hyperparameter optimization (EvoHPO) system, which automatically optimizes neural network architectures, parameters, and RL hyperparameters during training. The system creates populations of agents, applies various mutations, and uses tournament selection to evolve better-performing agents over time.

For information about specific training loops that use this system, see [LLM Post-Training](#3). For details about the evolvable neural network architectures, see [Neural Network Architecture](#6).

## Overview

AgileRL's evolutionary approach replaces traditional hyperparameter tuning by treating RL agents as individuals in an evolving population. During training, agents are periodically evaluated, selected based on fitness, and mutated to explore the hyperparameter space.

### EvoHPO System Architecture

```mermaid
graph TB
    subgraph "Population Management"
        CREATE_POP["create_population()"]
        POPULATION["Population of Agents"]
        ELITE["Elite Agent"]
    end
    
    subgraph "Selection Process"
        TOURNAMENT["TournamentSelection"]
        SELECT_METHOD["select()"]
        ELITISM["_elitism()"]
        TOURNAMENT_SELECT["_tournament()"]
    end
    
    subgraph "Mutation System"
        MUTATIONS["Mutations"]
        NO_MUT["no_mutation()"]
        ARCH_MUT["architecture_mutate()"]
        PARAM_MUT["parameter_mutation()"]
        ACT_MUT["activation_mutation()"]
        RL_HP_MUT["rl_hyperparam_mutation()"]
    end
    
    subgraph "Training Integration"
        TRAIN_LOOP["Training Loop"]
        TOURNAMENT_AND_MUT["tournament_selection_and_mutation()"]
        FITNESS_EVAL["Fitness Evaluation"]
    end
    
    CREATE_POP["agilerl.utils.utils.create_population"] --> POPULATION["agilerl.population.Population"]
    POPULATION --> TRAIN_LOOP
    TRAIN_LOOP --> FITNESS_EVAL
    FITNESS_EVAL --> TSM_FUNC["agilerl.utils.utils.tournament_selection_and_mutation"]
    TSM_FUNC --> TOURNAMENT["agilerl.hpo.tournament.TournamentSelection"]
    TOURNAMENT --> SELECT_METHOD["agilerl.hpo.tournament.TournamentSelection.select"]
    SELECT_METHOD --> ELITISM["agilerl.hpo.tournament.TournamentSelection._elitism"]
    SELECT_METHOD --> TOURNAMENT_SELECT["agilerl.hpo.tournament.TournamentSelection._tournament"]
    TSM_FUNC --> MUTATIONS["agilerl.hpo.mutation.Mutations"]
    MUTATIONS --> NO_MUT["agilerl.hpo.mutation.Mutations.no_mutation"]
    MUTATIONS --> ARCH_MUT["agilerl.hpo.mutation.Mutations.architecture_mutate"]
    MUTATIONS --> PARAM_MUT["agilerl.hpo.mutation.Mutations.parameter_mutation"]
    MUTATIONS --> ACT_MUT["agilerl.hpo.mutation.Mutations.activation_mutation"]
    MUTATIONS --> RL_HP_MUT["agilerl.hpo.mutation.Mutations.rl_hyperparam_mutation"]
    MUTATIONS --> POPULATION
    TOURNAMENT --> ELITE
```

Sources: [agilerl/utils/utils.py:154-552](), [agilerl/hpo/tournament.py:11-191](), [agilerl/hpo/mutation.py:132-489]()

## Population Creation and Management

The evolutionary system begins by creating a population of identical agents using the `create_population` function. Each agent is assigned a unique index and can be configured with custom network architectures and hyperparameters.

### Population Creation Process

```mermaid
graph LR
    subgraph "Input Parameters"
        ALGO["algo: str"]
        OBS_SPACE["observation_space"]
        ACT_SPACE["action_space"]
        NET_CONFIG["net_config"]
        INIT_HP["INIT_HP"]
        HP_CONFIG["hp_config"]
    end
    
    subgraph "Algorithm Selection"
        DQN_CREATE["DQN Creation"]
        DDPG_CREATE["DDPG Creation"]
        PPO_CREATE["PPO Creation"]
        MA_CREATE["Multi-Agent Creation"]
        LLM_CREATE["LLM Creation"]
    end
    
    subgraph "Population Output"
        POP_LIST["PopulationType"]
        AGENT_0["Agent[0]"]
        AGENT_N["Agent[n]"]
    end
    
    ALGO --> DQN_CREATE["agilerl.algorithms.DQN"]
    ALGO --> DDPG_CREATE["agilerl.algorithms.DDPG"]
    ALGO --> PPO_CREATE["agilerl.algorithms.PPO"]
    ALGO --> MA_CREATE["agilerl.algorithms.MADDPG / MATD3 / IPPO"]
    ALGO --> LLM_CREATE["agilerl.algorithms.LLMAlgorithm"]
    
    OBS_SPACE --> DQN_CREATE
    ACT_SPACE --> DQN_CREATE
    NET_CONFIG --> DQN_CREATE
    INIT_HP --> DQN_CREATE
    HP_CONFIG --> DQN_CREATE
    
    DQN_CREATE --> POP_LIST["agilerl.population.Population"]
    DDPG_CREATE --> POP_LIST
    PPO_CREATE --> POP_LIST
    MA_CREATE --> POP_LIST
    LLM_CREATE --> POP_LIST
    
    POP_LIST --> AGENT_0["agilerl.wrappers.agent.AgentWrapper"]
    POP_LIST --> AGENT_N
```

The `create_population` function supports all major RL algorithms:

| Algorithm | Class | Key Parameters |
|-----------|-------|----------------|
| DQN | `DQN` [agilerl/utils/utils.py:23-34]() | `batch_size`, `lr`, `learn_step`, `gamma`, `tau` |
| Rainbow DQN | `RainbowDQN` [agilerl/utils/utils.py:23-34]() | `beta`, `prior_eps`, `num_atoms`, `v_min`, `v_max` |
| DDPG | `DDPG` [agilerl/utils/utils.py:23-34]() | `lr_actor`, `lr_critic`, `O_U_noise`, `expl_noise` |
| TD3 | `TD3` [agilerl/utils/utils.py:23-34]() | `policy_freq`, additional critic networks |
| PPO | `PPO` [agilerl/utils/utils.py:23-34]() | `gae_lambda`, `clip_coef`, `ent_coef`, `vf_coef` |
| MADDPG | `MADDPG` [agilerl/utils/utils.py:23-34]() | `agent_ids`, multi-agent specific parameters |
| MATD3 | `MATD3` [agilerl/utils/utils.py:23-34]() | Multi-agent TD3 parameters |
| IPPO | `IPPO` [agilerl/utils/utils.py:23-34]() | Independent PPO for multi-agent |
| GRPO | `GRPO` [agilerl/utils/utils.py:62-64]() | LLM-specific parameters, `group_size`, `temperature` |

Sources: [agilerl/utils/utils.py:154-552]()

## Tournament Selection

The `TournamentSelection` class implements the selection mechanism that determines which agents survive and reproduce. It uses fitness-based selection with optional elitism to maintain the best-performing agent. For details, see [Tournament Selection](#5.2).

### Tournament Selection Components

```mermaid
graph TB
    subgraph "TournamentSelection Class"
        INIT["__init__()"]
        SELECT["select()"]
        ELITISM["_elitism()"]
        TOURNAMENT["_tournament()"]
        SELECT_STANDARD["_select_standard_agents()"]
        SELECT_LLM["_select_llm_agents()"]
    end
    
    subgraph "Selection Parameters"
        TOURNAMENT_SIZE["tournament_size"]
        ELITISM_FLAG["elitism"]
        POP_SIZE["population_size"]
        EVAL_LOOP["eval_loop"]
    end
    
    subgraph "Fitness Evaluation"
        FITNESS_VALUES["fitness_values"]
        LAST_FITNESS["last_fitness"]
        RANK["rank"]
        MAX_ID["max_id"]
    end
    
    subgraph "Output"
        ELITE_AGENT["Elite Agent"]
        NEW_POP["New Population"]
    end
    
    INIT["agilerl.hpo.tournament.TournamentSelection.__init__"] --> TOURNAMENT_SIZE
    INIT --> ELITISM_FLAG
    INIT --> POP_SIZE
    INIT --> EVAL_LOOP
    
    SELECT["agilerl.hpo.tournament.TournamentSelection.select"] --> SELECT_STANDARD["agilerl.hpo.tournament.TournamentSelection._select_standard_agents"]
    SELECT --> SELECT_LLM["agilerl.hpo.tournament.TournamentSelection._select_llm_agents"]
    
    SELECT_STANDARD --> ELITISM["agilerl.hpo.tournament.TournamentSelection._elitism"]
    SELECT_LLM --> ELITISM
    
    ELITISM --> FITNESS_VALUES
    ELITISM --> LAST_FITNESS
    ELITISM --> RANK
    ELITISM --> MAX_ID
    
    TOURNAMENT["agilerl.hpo.tournament.TournamentSelection._tournament"] --> RANK
    
    SELECT_STANDARD --> ELITE_AGENT
    SELECT_STANDARD --> NEW_POP
    SELECT_LLM --> ELITE_AGENT
    SELECT_LLM --> NEW_POP
```

The selection process differs between standard RL algorithms and LLM algorithms:

**Standard Agents**: Use `_select_standard_agents` which creates clones of selected agents with new indices.
**LLM Agents**: Use `_select_llm_agents` which handles memory management more carefully due to the large size of language models, including cleanup of unwanted agents.

Sources: [agilerl/hpo/tournament.py:11-191]()

## Mutation System

The `Mutations` class implements five types of mutations that can be applied to agents. Each mutation type has a configurable probability and targets different aspects of the agent. For details, see [Mutation System](#5.1).

### Mutation Types and Implementation

```mermaid
graph TB
    subgraph "Mutations Class"
        MUTATIONS_INIT["__init__()"]
        MUTATION_METHOD["mutation()"]
        GET_MUT_OPTIONS["get_mutations_options()"]
    end
    
    subgraph "Mutation Methods"
        NO_MUTATION["no_mutation()"]
        ARCH_MUTATE["architecture_mutate()"]
        PARAM_MUTATION["parameter_mutation()"]
        ACT_MUTATION["activation_mutation()"]
        RL_HP_MUTATION["rl_hyperparam_mutation()"]
    end
    
    subgraph "Architecture Mutations"
        GET_OFFSPRING["get_offspring_eval_modules()"]
        GET_ARCH_METHOD["get_architecture_mut_method()"]
        APPLY_ARCH_MUT["_apply_arch_mutation()"]
        REINIT_BANDIT["_reinit_bandit_grads()"]
    end
    
    subgraph "Parameter Mutations"
        CLASSIC_PARAM_MUT["classic_parameter_mutation()"]
        TO_DEVICE["to_device()"]
        REINIT_OPT["reinit_opt()"]
    end
    
    subgraph "Hyperparameter Mutations"
        HP_CONFIG["hp_config.sample()"]
        MUTATE_PARAM["mutate_param.mutate()"]
        SETATTR["setattr()"]
    end
    
    MUTATIONS_INIT["agilerl.hpo.mutation.Mutations.__init__"] --> GET_MUT_OPTIONS["agilerl.hpo.mutation.Mutations.get_mutations_options"]
    MUTATION_METHOD["agilerl.hpo.mutation.Mutations.mutation"] --> NO_MUTATION["agilerl.hpo.mutation.Mutations.no_mutation"]
    MUTATION_METHOD --> ARCH_MUTATE["agilerl.hpo.mutation.Mutations.architecture_mutate"]
    MUTATION_METHOD --> PARAM_MUTATION["agilerl.hpo.mutation.Mutations.parameter_mutation"]
    MUTATION_METHOD --> ACT_MUTATION["agilerl.hpo.mutation.Mutations.activation_mutation"]
    MUTATION_METHOD --> RL_HP_MUTATION["agilerl.hpo.mutation.Mutations.rl_hyperparam_mutation"]
    
    ARCH_MUTATE --> GET_OFFSPRING["agilerl.utils.mutation_utils.get_offspring_eval_modules"]
    ARCH_MUTATE --> GET_ARCH_METHOD["agilerl.hpo.mutation.Mutations._get_architecture_mut_method"]
    ARCH_MUTATE --> APPLY_ARCH_MUT["agilerl.hpo.mutation.Mutations._apply_arch_mutation"]
    ARCH_MUTATE --> REINIT_BANDIT["agilerl.hpo.mutation.Mutations._reinit_bandit_grads"]
    
    PARAM_MUTATION --> CLASSIC_PARAM_MUT["agilerl.hpo.mutation.Mutations._classic_parameter_mutation"]
    PARAM_MUTATION --> TO_DEVICE
    PARAM_MUTATION --> REINIT_OPT["agilerl.hpo.mutation.Mutations._reinit_opt"]
    
    RL_HP_MUTATION --> HP_CONFIG["agilerl.algorithms.core.registry.HyperparameterConfig.sample"]
    RL_HP_MUTATION --> MUTATE_PARAM["agilerl.algorithms.core.registry.RLParameter.mutate"]
    RL_HP_MUTATION --> SETATTR
```

### Mutation Type Details

| Mutation Type | Method | Target | Key Features |
|---------------|--------|--------|--------------|
| No Mutation | `no_mutation` [agilerl/hpo/mutation.py:492-500]() | None | Returns agent unchanged, sets `mut = "None"` |
| Architecture | `architecture_mutate` [agilerl/hpo/mutation.py:502-696]() | Network structure | Adds/removes layers/nodes, handles bandit algorithms |
| Parameters | `parameter_mutation` [agilerl/hpo/mutation.py:698-800]() | Network weights | Applies noise to weight matrices, supports vectorized operations |
| Activation | `activation_mutation` [agilerl/hpo/mutation.py:802-870]() | Activation functions | Changes activation layers, excluded for policy gradient methods |
| RL Hyperparameters | `rl_hyperparam_mutation` [agilerl/hpo/mutation.py:872-1006]() | Learning parameters | Mutates learning rates, batch sizes, etc. |

**Architecture Mutations**: Use the evolvable module's `sample_mutation_method` [agilerl/protocols.py:169-174]() to determine specific architectural changes. The same mutation is applied consistently across all evaluation networks (policy, critics, etc.).

**Parameter Mutations**: Implement sophisticated weight perturbation with three strategies:
- Normal mutation: Add noise proportional to current weight magnitude
- Super mutation: Add larger noise with higher probability
- Reset mutation: Completely reinitialize weights

**RL Hyperparameter Mutations**: Sample from a configured `HyperparameterConfig` [agilerl/algorithms/core/registry.py:37]() and apply multiplicative/additive changes to parameters like learning rates, batch sizes, and algorithm-specific parameters.

Sources: [agilerl/hpo/mutation.py:132-1006]()

## Integration with Training

The evolutionary system integrates with training through the `tournament_selection_and_mutation` function, which orchestrates the complete evolutionary cycle.

### Training Integration Workflow

```mermaid
graph TB
    subgraph "Training Loop"
        TRAIN_START["Training Iteration"]
        FITNESS_CALC["Calculate Fitness"]
        EVO_TRIGGER["Evolution Trigger"]
    end
    
    subgraph "tournament_selection_and_mutation()"
        TSM_FUNC["tournament_selection_and_mutation()"]
        ACCELERATOR_CHECK["Accelerator Check"]
        UNWRAP_MODELS["unwrap_models()"]
        TOURNAMENT_SELECT["tournament.select()"]
        MUTATION_APPLY["mutation.mutation()"]
        WRAP_MODELS["wrap_models()"]
        SAVE_ELITE["Save Elite"]
    end
    
    subgraph "Distributed Training Support"
        MAIN_PROCESS["Main Process Only"]
        TEMP_MODELS["Temporary Model Storage"]
        MODEL_SYNC["Model Synchronization"]
        LLM_CONSOLIDATE["consolidate_mutations()"]
    end
    
    subgraph "Output"
        NEW_POPULATION["Updated Population"]
        ELITE_SAVED["Elite Checkpoint"]
    end
    
    TRAIN_START --> FITNESS_CALC
    FITNESS_CALC --> EVO_TRIGGER
    EVO_TRIGGER --> TSM_FUNC["agilerl.utils.utils.tournament_selection_and_mutation"]
    
    TSM_FUNC --> ACCELERATOR_CHECK["agilerl.distributed.is_distributed"]
    ACCELERATOR_CHECK --> UNWRAP_MODELS["accelerate.Accelerator.unwrap_model"]
    UNWRAP_MODELS --> TOURNAMENT_SELECT["agilerl.hpo.tournament.TournamentSelection.select"]
    TOURNAMENT_SELECT --> MUTATION_APPLY["agilerl.hpo.mutation.Mutations.mutation"]
    MUTATION_APPLY --> WRAP_MODELS["accelerate.Accelerator.prepare"]
    WRAP_MODELS --> SAVE_ELITE
    
    ACCELERATOR_CHECK --> MAIN_PROCESS["agilerl.distributed.is_main_process"]
    MAIN_PROCESS --> TEMP_MODELS
    TEMP_MODELS --> MODEL_SYNC["agilerl.distributed.broadcast_object_list"]
    MUTATION_APPLY --> LLM_CONSOLIDATE["agilerl.utils.algo_utils.consolidate_mutations"]
    
    SAVE_ELITE --> NEW_POPULATION
    SAVE_ELITE --> ELITE_SAVED
```

### Distributed Training Considerations

The system handles distributed training through HuggingFace Accelerate:

1.  **Model Unwrapping**: Models are unwrapped from the accelerator before selection/mutation [agilerl/utils/utils.py:620-621]().
2.  **Main Process Execution**: Selection and mutation occur only on the main process [agilerl/utils/utils.py:623]().
3.  **Model Synchronization**: Updated models are saved and loaded across processes [agilerl/utils/utils.py:630-631]().
4.  **LLM Special Handling**: Language models use `consolidate_mutations` [agilerl/utils/algo_utils.py:100]() to broadcast changes.

### Configuration Parameters

The evolutionary system accepts several configuration parameters:

```python
# Mutation probabilities (relative weights)
mutation_config = {
    'no_mutation': 0.4,                      # No mutation
    'architecture': 0.2,                     # Architecture mutation
    'new_layer_prob': 0.5,                   # New layer mutation (type of architecture mutation)
    'parameters': 0.2,                       # Network parameters mutation
    'activation': 0.1,                       # Activation layer mutation
    'rl_hp': 0.1,                            # Learning HP mutation
    'mutation_sd': 0.1,                      # Mutation strength
    'dormant_threshold': 0.01,               # Normalised score at or below which a neuron is dormant
    'activation_selection': ["ReLU", "ELU", "GELU"], # Activation functions to choose from
    'mutate_elite': True,                    # Mutate elite member of population
    'rand_seed': 1,                          # Random seed
    'device': "cpu",                         # Device for accelerated computing
}

# Tournament selection config
tournament_config = {
    'tournament_size': 2,
    'elitism': True,
    'population_size': 6,
    'eval_loop': 5  # Fitness evaluation window
}
```

Sources: [agilerl/utils/utils.py:605-696](), [agilerl/hpo/mutation.py:163-177](), [agilerl/hpo/tournament.py:24-39]()

## Fitness Evaluation and Tracking

Agents track their performance through fitness scores stored in their `fitness` attribute. The tournament selection uses the mean of the last `eval_loop` fitness scores to determine agent ranking.

### Fitness Management

```mermaid
graph LR
    subgraph "Agent Fitness Tracking"
        FITNESS_LIST["agent.fitness[]"]
        STEPS_LIST["agent.steps[]"]
        INDEX["agent.index"]
    end
    
    subgraph "Evaluation Process"
        LAST_FITNESS["last_fitness = mean(fitness[-eval_loop:])"]
        RANK_CALC["rank = argsort(last_fitness)"]
        ELITE_SELECT["elite = population[best_rank]"]
    end
    
    subgraph "Mutation Tracking"
        MUT_ATTR["agent.mut"]
        MUT_HOOK["agent.mutation_hook()"]
        INSPECT_ATTR["inspect_attributes()"]
    end
    
    FITNESS_LIST --> LAST_FITNESS
    LAST_FITNESS --> RANK_CALC
    RANK_CALC --> ELITE_SELECT
    
    MUT_ATTR --> MUT_HOOK
    MUT_HOOK --> INSPECT_ATTR
```

Agents maintain several tracking attributes:
- `fitness`: List of fitness scores over time
- `steps`: List of training steps corresponding to fitness evaluations  
- `mut`: String indicating the last mutation applied
- `index`: Unique identifier for the agent

The system also provides utility functions like `print_hyperparams` and `plot_population_score` for monitoring evolutionary progress.

Sources: [agilerl/utils/utils.py:822-852](), [agilerl/hpo/tournament.py:66-71]()

---

