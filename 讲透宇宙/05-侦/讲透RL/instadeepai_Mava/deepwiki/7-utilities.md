<!-- source: DeepWiki mcp.deepwiki.com · repo instadeepai/Mava · page 7 Utilities · fetched 2026-11-13 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mava/__init__.py](mava/__init__.py)
- [mava/configs/arch/sebulba.yaml](mava/configs/arch/sebulba.yaml)
- [mava/configs/default/rec_iql_sebulba.yaml](mava/configs/default/rec_iql_sebulba.yaml)
- [mava/configs/logger/logger.yaml](mava/configs/logger/logger.yaml)
- [mava/evaluator.py](mava/evaluator.py)
- [mava/systems/ppo/sebulba/ff_ippo.py](mava/systems/ppo/sebulba/ff_ippo.py)
- [mava/utils/config.py](mava/utils/config.py)
- [mava/utils/logger.py](mava/utils/logger.py)
- [mava/utils/make_env.py](mava/utils/make_env.py)
- [mava/wrappers/__init__.py](mava/wrappers/__init__.py)
- [mava/wrappers/episode_metrics.py](mava/wrappers/episode_metrics.py)
- [mava/wrappers/gym.py](mava/wrappers/gym.py)

</details>



The Mava utilities package provides foundational tools and infrastructure that support the operational aspects of multi-agent reinforcement learning (MARL) in JAX. This section documents the core utilities for environment creation, logging, evaluation, and configuration management that underpin the Mava framework.

## Environment Creation Utilities

The environment creation utilities provide standardized functions for instantiating and configuring various environment types with a consistent interface.

### Environment Factory

The environment factory system is implemented in the `make_env.py` module, which creates and configures environments for training and evaluation.

```mermaid
graph TD
    subgraph "Environment Factory System"
        Config["Configuration Object"] --> make["make()"]
        make --> EnvType{"Environment Type"}
        EnvType -->|"Jumanji"| makeJumanji["make_jumanji_env()"]
        EnvType -->|"JaxMarl"| makeJaxMarl["make_jaxmarl_env()"] 
        EnvType -->|"Matrax"| makeMatrax["make_matrax_env()"]
        EnvType -->|"Gigastep"| makeGigastep["make_gigastep_env()"]
        EnvType -->|"Gym"| makeGym["make_gym_env()"]
        
        makeJumanji & makeJaxMarl & makeMatrax & makeGigastep --> AddWrappers["add_extra_wrappers()"]
        makeGym --> GymToJumanji["GymToJumanji"]
        
        AddWrappers --> TrainEnv["train_env: MarlEnv"]
        AddWrappers --> EvalEnv["eval_env: MarlEnv"]
        GymToJumanji --> EnvOut["Standardized Environment"]
    end
```

Sources: [mava/utils/make_env.py:267-292]()

The environment factory leverages various registries that map environment names to appropriate generator and wrapper classes:

```
Environment Type    Registry Variable       Supported Environments
------------------  ---------------------   -------------------------
Jumanji             _jumanji_registry       RobotWarehouse, LevelBasedForaging, Connector, VectorConnector, Cleaner
JaxMarl             _jaxmarl_registry       Smax, MaBrax, MPE
Matrax              _matrax_registry        Matrax
Gigastep            _gigastep_registry      Gigastep
Gymnasium           _gym_registry           RobotWarehouse, LevelBasedForaging, SMACLite
```

Sources: [mava/utils/make_env.py:64-84]()

### Standard Wrappers

The `add_extra_wrappers` function applies standard wrappers to ensure consistent environment interfaces:

```mermaid
graph TD
    subgraph "Environment Wrapper Flow"
        Env["Raw Environment"] --> Config{"config.system.add_agent_id & ~config.env.implicit_agent_id?"}
        Config -->|"True"| AgentID["AgentIDWrapper"]
        Config -->|"False"| AutoReset["AutoResetWrapper"]
        AgentID --> AutoReset
        AutoReset --> RecordMetrics["RecordEpisodeMetrics"]
        RecordMetrics --> StandardizedEnv["Standardized Environment"]
    end
```

Sources: [mava/utils/make_env.py:87-101](), [mava/wrappers/__init__.py:16-36]()

## Logging System

The logging system in Mava provides infrastructure for recording metrics during training, evaluation, and inference.

```mermaid
graph TD
    subgraph "Logging System Architecture"
        SystemInteraction["System Components"] --> Metrics["Metrics Dictionary"]
        Metrics --> MavaLogger["MavaLogger"]
        MavaLogger --> CustomMetricsFn["custom_metrics_fn"]
        CustomMetricsFn --> ProcessedMetrics["Processed Metrics"]
        
        LogEvent["LogEvent Enum"] --> MavaLogger
        LogEvent --> TRAIN["TRAIN: trainer"]
        LogEvent --> EVAL["EVAL: evaluator"]
        LogEvent --> ACT["ACT: actor"]
        LogEvent --> ABSOLUTE["ABSOLUTE: absolute"]
        LogEvent --> MISC["MISC: misc"]
        
        MavaLogger --> MultiLogger["MultiLogger"]
        
        MultiLogger --> ConsoleLogger["ConsoleLogger\n(Terminal Output)"]
        MultiLogger --> NeptuneLogger["NeptuneLogger\n(Neptune.ai Integration)"]
        MultiLogger --> JsonLogger["JsonLogger\n(marl-eval Compatible)"]
        MultiLogger --> TensorboardLogger["TensorboardLogger\n(TensorBoard Integration)"]
    end
```

Sources: [mava/utils/logger.py:42-48](), [mava/utils/logger.py:91-155](), [mava/utils/logger.py:190-209]()

### MavaLogger

The `MavaLogger` class serves as the main entry point for all logging operations:

```python
class MavaLogger:
    def __init__(self, config: DictConfig, custom_metrics_fn: Callable = winrate_custom_metric)
    def log_config(self, config: Dict | None = None) -> None
    def log(self, metrics: Metrics, t: int, t_eval: int, event: LogEvent) -> None
    def stop(self) -> None
```

The logger supports various event types through the `LogEvent` enum, enabling categorization of metrics by their source:

```python
class LogEvent(Enum):
    ACT = "actor"      # Metrics from acting in the environment
    TRAIN = "trainer"  # Metrics from training/learning
    EVAL = "evaluator" # Metrics from evaluation
    ABSOLUTE = "absolute" # Final evaluation metrics
    MISC = "misc"      # Miscellaneous metrics
```

Sources: [mava/utils/logger.py:42-48](), [mava/utils/logger.py:91-155]()

### Backend Loggers

Mava supports multiple logging backends through a common `BaseLogger` interface:

```mermaid
graph TD
    subgraph "Logger Implementation Hierarchy"
        BaseLogger["BaseLogger\n(Abstract Base Class)"] --> MultiLogger["MultiLogger"]
        BaseLogger --> ConsoleLogger["ConsoleLogger"]
        BaseLogger --> NeptuneLogger["NeptuneLogger"]
        BaseLogger --> JsonLogger["JsonLogger"]
        BaseLogger --> TensorboardLogger["TensorboardLogger"]
        
        MultiLogger -->|"contains"| Loggers["Multiple Logger Instances"]
    end
```

Each logger implements methods to:
- Log individual statistics (`log_stat`)
- Log configuration (`log_config`)
- Log dictionaries of metrics (`log_dict`)
- Clean up resources (`stop`)

Sources: [mava/utils/logger.py:157-187](), [mava/utils/logger.py:190-209]()

### Custom Metrics

The logging system supports custom metric transformations, such as calculating win rates from episode outcomes:

```python
def winrate_custom_metric(metrics: Metrics) -> Metrics:
    """Calculate win rate from episode metrics."""
    if "won_episode" not in metrics:
        return metrics
    
    # Count episodes and wins
    is_terminal_steps = metrics.get("is_terminal_step", np.array([]))
    n_episodes: int = np.sum(is_terminal_steps)
    
    if n_episodes == 0:
        return metrics
        
    n_won_episodes: int = np.sum(metrics["won_episode"])
    win_rate: float = (n_won_episodes / n_episodes) * 100
    
    # Update metrics dictionary
    metrics["win_rate"] = win_rate
    metrics.pop("won_episode")
    
    return metrics
```

Sources: [mava/utils/logger.py:50-88]()

## Evaluation System

The evaluation system provides tools for assessing agent performance in environments.

```mermaid
graph TD
    subgraph "Evaluation System Architecture"
        Config["Configuration"] --> get_eval_fn["get_eval_fn()"]
        Env["Environment"] --> get_eval_fn
        ActorFn["ActorApply Function"] --> make_ff_eval_act_fn["make_ff_eval_act_fn()"]
        ActorFn --> make_rec_eval_act_fn["make_rec_eval_act_fn()"]
        
        make_ff_eval_act_fn & make_rec_eval_act_fn --> act_fn["act_fn: EvalActFn"]
        act_fn --> get_eval_fn
        
        get_eval_fn --> EvaluationFunction["eval_fn: EvalFn"]
        
        EvaluationFunction --> ResetEnv["Reset Environment"]
        ResetEnv --> EnvStep["Step Environment"]
        EnvStep --> CollectMetrics["Collect Metrics"]
        CollectMetrics --> CheckDone{"Episode Done?"}
        CheckDone -->|"No"| EnvStep
        CheckDone -->|"Yes"| AggregateMetrics["Aggregate Metrics"]
        AggregateMetrics --> ReturnMetrics["Return Metrics Dictionary"]
    end
```

Sources: [mava/evaluator.py:82-171](), [mava/evaluator.py:174-208]()

### EvalFn Generation

The `get_eval_fn` function creates an evaluation function that can assess agent performance:

```python
def get_eval_fn(
    env: MarlEnv, 
    act_fn: EvalActFn, 
    config: DictConfig, 
    absolute_metric: bool
) -> EvalFn:
    """Creates a function that can be used to evaluate agents on a given environment."""
    # Configure evaluation parameters
    n_devices = jax.device_count()
    eval_episodes = (
        config.arch.num_absolute_metric_eval_episodes
        if absolute_metric
        else config.arch.num_eval_episodes
    )
    # ...
    
    def eval_fn(params: FrozenDict, key: PRNGKey, init_act_state: ActorState) -> Metrics:
        """Evaluates the given params on an environment and returns relevant metrics."""
        # ...implementation...
    
    def timed_eval_fn(params: FrozenDict, key: PRNGKey, init_act_state: ActorState) -> Metrics:
        """Wrapper around eval function to time it and add steps per second metric."""
        # ...implementation...
    
    return timed_eval_fn
```

Sources: [mava/evaluator.py:82-171]()

### Actor Functions

Mava provides utility functions to create standardized actor functions for both feedforward and recurrent networks:

```python
def make_ff_eval_act_fn(actor_apply_fn: ActorApply, config: DictConfig) -> EvalActFn:
    """Makes an act function for feedforward networks."""
    
    def eval_act_fn(params, timestep, key, actor_state):
        pi = actor_apply_fn(params, timestep.observation)
        action = pi.mode() if config.arch.evaluation_greedy else pi.sample(seed=key)
        return action, {}
        
    return eval_act_fn

def make_rec_eval_act_fn(actor_apply_fn: RecActorApply, config: DictConfig) -> EvalActFn:
    """Makes an act function for recurrent networks."""
    
    def eval_act_fn(params, timestep, key, actor_state):
        # Handle recurrent state
        hidden_state = actor_state["hidden_state"]
        # Process observation with recurrent network
        hidden_state, pi = actor_apply_fn(params, hidden_state, processed_obs)
        action = pi.mode() if config.arch.evaluation_greedy else pi.sample(seed=key)
        return action, {"hidden_state": hidden_state}
        
    return eval_act_fn
```

Sources: [mava/evaluator.py:174-208]()

## Configuration Utilities

The configuration utilities ensure that system parameters are valid and consistent.

```mermaid
graph TD
    subgraph "Configuration System"
        Config["Configuration Object"] --> check_total_timesteps["check_total_timesteps()"]
        
        Config --> ArchCheck{"Architecture?"}
        ArchCheck -->|"Anakin"| AnakinConfig["Anakin Configuration"]
        ArchCheck -->|"Sebulba"| SebulbaConfig["Sebulba Configuration"]
        
        SebulbaConfig --> SebulbaChecks["base_sebulba_checks()\nppo_sebulba_checks()"]
        
        check_total_timesteps & AnakinConfig & SebulbaChecks --> ValidatedConfig["Validated Configuration"]
    end
```

Sources: [mava/utils/config.py:21-46](), [mava/utils/config.py:47-81]()

### Total Timesteps Calculation

The `check_total_timesteps` function calculates and validates the total number of environment timesteps for training:

```python
def check_total_timesteps(config: DictConfig) -> DictConfig:
    """Check if total_timesteps is set, if not, set it based on other parameters"""
    
    # Determine architecture-specific parameters
    if config.arch.architecture_name == "anakin":
        n_devices = len(jax.devices())
        update_batch_size = config.system.update_batch_size
    else:
        n_devices = 1  # Sebulba uses a single device for updating
        update_batch_size = 1
    
    # Calculate total timesteps or number of updates
    if config.system.total_timesteps is None:
        config.system.total_timesteps = int(
            n_devices
            * config.system.num_updates
            * config.system.rollout_length
            * update_batch_size
            * config.arch.num_envs
        )
    else:
        config.system.num_updates = int(
            config.system.total_timesteps
            // config.system.rollout_length
            // update_batch_size
            // config.arch.num_envs
            // n_devices
        )
        
    return config
```

Sources: [mava/utils/config.py:47-81]()

### Sebulba Configuration Checks

For the Sebulba architecture, special configuration checks ensure parameter compatibility:

```python
def base_sebulba_checks(config: DictConfig) -> None:
    """Checks that the given config does not have conflicting values."""
    # Ensure number of updates is greater than number of evaluations
    assert config.system.num_updates > config.arch.num_evaluation
    
    # Calculate updates per evaluation
    config.system.num_updates_per_eval = config.system.num_updates // config.arch.num_evaluation
    
    # Ensure environment count is divisible by learner device count
    assert config.arch.num_envs % len(config.arch.learner_device_ids) == 0
```

Sources: [mava/utils/config.py:21-33]()

## Episode Metrics Recording

The `RecordEpisodeMetrics` wrapper tracks episode metrics such as returns and lengths.

```mermaid
graph TD
    subgraph "Episode Metrics Recording"
        Env["Environment Step"] --> UpdateMetrics["Update Running Metrics"]
        UpdateMetrics --> IsDone{"Episode Done?"}
        IsDone -->|"Yes"| FinalizeMetrics["Store Final Metrics"]
        IsDone -->|"No"| ContinueTracking["Continue Tracking"]
        
        FinalizeMetrics --> ResetCounters["Reset Running Counters"]
        
        ResetCounters & ContinueTracking --> NextStep["Next Step"]
    end
```

The wrapper maintains:
- Running counters for episode returns and lengths
- Final episode metrics for completed episodes
- Terminal step flags for identifying episode boundaries

Sources: [mava/wrappers/episode_metrics.py:47-112]()

## Checkpointing

The checkpointing system enables saving and loading model parameters and experiment state.

```mermaid
graph TD
    subgraph "Checkpointing System"
        CheckpointConfig["Checkpointing Configuration"] --> SaveModel{"save_model?"}
        SaveModel -->|"True"| Checkpointer["Checkpointer"]
        SaveModel -->|"False"| NoCheckpoints["No Checkpoints"]
        
        Checkpointer --> SaveInterval["save_interval_steps"]
        Checkpointer --> MaxKeep["max_to_keep"]
        Checkpointer --> KeepPeriod["keep_period"]
        
        CheckpointConfig --> LoadModel{"load_model?"}
        LoadModel -->|"True"| RestoreParams["restore_params()"]
        LoadModel -->|"False"| NoRestore["Start Fresh"]
    end
```

Configuration parameters for checkpointing include:
- `save_model`: Whether to save model checkpoints
- `save_interval_steps`: Number of steps between saving checkpoints
- `max_to_keep`: Maximum number of checkpoints to maintain
- `load_model`: Whether to load a model checkpoint
- `checkpoint_uid`: Unique identifier for the checkpoint

Sources: [mava/configs/logger/logger.yaml:44-56]()

## Summary

The utilities package in Mava provides critical infrastructure components that enable:
1. Standardized environment creation and configuration
2. Comprehensive metric logging across multiple backends
3. Robust evaluation of agent performance
4. Parameter validation and configuration management
5. State tracking and checkpointing

These utilities form the foundation upon which the rest of the Mava framework is built, allowing researchers to focus on algorithm development rather than infrastructure concerns.

---

