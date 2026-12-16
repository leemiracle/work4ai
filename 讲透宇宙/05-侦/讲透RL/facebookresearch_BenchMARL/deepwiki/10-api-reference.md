<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/BenchMARL · page 10 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [benchmarl/algorithms/common.py](benchmarl/algorithms/common.py)
- [benchmarl/conf/experiment/base_experiment.yaml](benchmarl/conf/experiment/base_experiment.yaml)
- [benchmarl/experiment/experiment.py](benchmarl/experiment/experiment.py)
- [benchmarl/experiment/logger.py](benchmarl/experiment/logger.py)
- [docs/source/_static/js/version_alert.js](docs/source/_static/js/version_alert.js)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/usage/citing.rst](docs/source/usage/citing.rst)

</details>



This page provides comprehensive documentation of BenchMARL's programmatic interface, covering the main classes, methods, and configuration objects that developers use to create experiments, implement algorithms, and extend the framework. 

For conceptual information about how these components work together, see [Core Concepts](#3). For guidance on extending BenchMARL with custom implementations, see [Extending BenchMARL](#8.2). For configuration file structure and Hydra integration, see [Configuration System](#7).

## Core API Classes

The BenchMARL API is organized around several key classes that form the foundation of the framework's component architecture.

### Experiment System

The `Experiment` class is the central orchestrator for training runs, while `ExperimentConfig` manages experiment-wide parameters.

```mermaid
classDiagram
    class Experiment {
        +task: TaskClass
        +algorithm_config: AlgorithmConfig
        +model_config: ModelConfig
        +config: ExperimentConfig
        +seed: int
        +on_policy: bool
        +total_frames: int
        +mean_return: float
        +run() void
        +evaluate() void
        +close() void
        +state_dict() OrderedDict
        +load_state_dict(dict) void
    }
    
    class ExperimentConfig {
        +sampling_device: str
        +train_device: str
        +buffer_device: str
        +max_n_frames: int
        +evaluation_interval: int
        +loggers: List[str]
        +get_from_yaml(path) ExperimentConfig
        +validate(on_policy) void
        +train_batch_size(on_policy) int
        +collected_frames_per_batch(on_policy) int
    }
    
    Experiment --> ExperimentConfig : config
    Experiment --> AlgorithmConfig : algorithm_config
    Experiment --> ModelConfig : model_config
    Experiment --> TaskClass : task
```

**Sources:** [benchmarl/experiment/experiment.py:317-481](), [benchmarl/experiment/experiment.py:54-315]()

#### Experiment Class

The `Experiment` class coordinates all components of a training run and manages the training loop.

**Constructor Parameters:**
- `task: Union[Task, TaskClass]` - The environment task to train on
- `algorithm_config: AlgorithmConfig` - Algorithm configuration
- `model_config: ModelConfig` - Neural network model configuration  
- `seed: int` - Random seed for reproducibility
- `config: ExperimentConfig` - Experiment-wide configuration
- `critic_model_config: Optional[ModelConfig]` - Separate critic model config
- `callbacks: Optional[List[Callback]]` - Custom callbacks for training events

**Key Methods:**
- `run()` - Execute the complete training loop until termination conditions are met
- `evaluate()` - Run a single evaluation episode without training
- `close()` - Clean up resources and finalize logging
- `state_dict() -> OrderedDict` - Get serializable experiment state for checkpointing
- `load_state_dict(state_dict: Dict)` - Restore experiment from checkpoint

**Key Properties:**
- `on_policy: bool` - Whether the algorithm requires on-policy data collection
- `total_frames: int` - Total environment frames collected so far
- `mean_return: float` - Average return from the most recent collection batch

**Sources:** [benchmarl/experiment/experiment.py:317-379](), [benchmarl/experiment/experiment.py:647-671](), [benchmarl/experiment/experiment.py:947-987]()

#### ExperimentConfig Class

The `ExperimentConfig` dataclass defines experiment-wide hyperparameters and settings.

**Device Configuration:**
- `sampling_device: str` - Device for environment interaction
- `train_device: str` - Device for neural network training
- `buffer_device: str` - Device for replay buffer storage

**Training Parameters:**
- `max_n_frames: Optional[int]` - Maximum environment frames before termination
- `max_n_iters: Optional[int]` - Maximum training iterations before termination
- `lr: float` - Learning rate for optimizers
- `gamma: float` - Discount factor for reward computation

**Evaluation Settings:**
- `evaluation: bool` - Whether to run periodic evaluation
- `evaluation_interval: int` - Frames between evaluation runs
- `evaluation_episodes: int` - Number of episodes per evaluation
- `evaluation_deterministic_actions: bool` - Use deterministic policy during evaluation

**Key Methods:**
- `get_from_yaml(path: Optional[str]) -> ExperimentConfig` - Load configuration from YAML file
- `validate(on_policy: bool)` - Validate configuration parameters for consistency
- `train_batch_size(on_policy: bool) -> int` - Get training batch size based on algorithm type
- `collected_frames_per_batch(on_policy: bool) -> int` - Get collection batch size

**Sources:** [benchmarl/experiment/experiment.py:54-315](), [benchmarl/conf/experiment/base_experiment.yaml:1-131]()

### Algorithm System

The algorithm system provides abstractions for implementing and configuring MARL algorithms.

```mermaid
classDiagram
    class Algorithm {
        <<abstract>>
        +experiment: Experiment
        +device: str
        +group_map: Dict
        +observation_spec: TensorSpec
        +action_spec: TensorSpec
        +get_loss_and_updater(group) Tuple
        +get_replay_buffer(group) ReplayBuffer
        +get_policy_for_loss(group) TensorDictModule
        +get_policy_for_collection() TensorDictSequential
        +get_parameters(group) Dict
        +process_batch(group, batch) TensorDictBase*
        +_get_loss(group, policy, continuous) Tuple*
        +_get_policy_for_loss(group, config, continuous) TensorDictModule*
    }
    
    class AlgorithmConfig {
        <<abstract>>
        +get_algorithm(experiment) Algorithm
        +get_from_yaml(path) AlgorithmConfig
        +associated_class() Type[Algorithm]*
        +on_policy() bool*
        +supports_continuous_actions() bool*
        +supports_discrete_actions() bool*
        +has_centralized_critic() bool
        +has_independent_critic() bool
    }
    
    Algorithm --> AlgorithmConfig : created_from
    Algorithm --> Experiment : experiment
```

**Sources:** [benchmarl/algorithms/common.py:36-481]()

#### Algorithm Class

The abstract `Algorithm` class defines the interface for implementing MARL algorithms.

**Key Properties:**
- `experiment: Experiment` - Reference to the parent experiment
- `device: DEVICE_TYPING` - Training device for the algorithm
- `group_map: Dict[str, List[str]]` - Mapping of agent groups to agent names
- `observation_spec: TensorSpec` - Specification of agent observations
- `action_spec: TensorSpec` - Specification of agent actions

**Public Methods:**
- `get_loss_and_updater(group: str) -> Tuple[LossModule, TargetNetUpdater]` - Get loss function and target network updater for a group
- `get_replay_buffer(group: str) -> ReplayBuffer` - Get replay buffer configured for a group
- `get_policy_for_loss(group: str) -> TensorDictModule` - Get non-explorative policy for training
- `get_policy_for_collection() -> TensorDictSequential` - Get explorative policies for data collection
- `get_parameters(group: str) -> Dict[str, Iterable]` - Get trainable parameters organized by loss name

**Abstract Methods (must be implemented):**
- `_get_loss(group: str, policy_for_loss: TensorDictModule, continuous: bool) -> Tuple[LossModule, bool]`
- `_get_policy_for_loss(group: str, model_config: ModelConfig, continuous: bool) -> TensorDictModule`
- `_get_policy_for_collection(policy_for_loss: TensorDictModule, group: str, continuous: bool) -> TensorDictModule`
- `process_batch(group: str, batch: TensorDictBase) -> TensorDictBase`
- `_get_parameters(group: str, loss: LossModule) -> Dict[str, Iterable]`

**Sources:** [benchmarl/algorithms/common.py:36-365]()

#### AlgorithmConfig Class

The abstract `AlgorithmConfig` dataclass provides configuration for algorithm implementations.

**Key Methods:**
- `get_algorithm(experiment: Experiment) -> Algorithm` - Instantiate the algorithm with this configuration
- `get_from_yaml(path: Optional[str]) -> AlgorithmConfig` - Load configuration from YAML file

**Abstract Static Methods (must be implemented):**
- `associated_class() -> Type[Algorithm]` - Return the Algorithm class this config creates
- `on_policy() -> bool` - Whether the algorithm requires on-policy data collection
- `supports_continuous_actions() -> bool` - Whether the algorithm handles continuous action spaces
- `supports_discrete_actions() -> bool` - Whether the algorithm handles discrete action spaces

**Optional Static Methods:**
- `has_centralized_critic() -> bool` - Whether the algorithm uses centralized critics (default: False)
- `has_independent_critic() -> bool` - Whether the algorithm uses independent critics (default: False)

**Sources:** [benchmarl/algorithms/common.py:367-481]()

### Environment System

The environment system abstracts different multi-agent environments through the `Task` and `TaskClass` interfaces.

```mermaid
classDiagram
    class TaskClass {
        +config: Dict
        +name: str
        +get_env_fun(num_envs, continuous_actions, seed, device) Callable
        +observation_spec(env) TensorSpec
        +action_spec(env) TensorSpec  
        +state_spec(env) TensorSpec
        +group_map(env) Dict
        +max_steps(env) int
        +get_env_transforms(env) List[Transform]
        +supports_continuous_actions() bool
        +supports_discrete_actions() bool
        +has_render(env) bool
        +env_name() str
    }
    
    class Task {
        <<enum>>
        +get_task() TaskClass
        +get_from_yaml(path) TaskClass
    }
    
    Task --> TaskClass : creates
    TaskClass --> Experiment : used_by
```

**Sources:** Based on environment system usage in [benchmarl/experiment/experiment.py:445-502]()

## Configuration Loading API

BenchMARL provides standardized methods for loading configurations from YAML files across all component types.

```mermaid
flowchart TD
    A["YAML Config Files"] --> B["Hydra Framework"]
    B --> C["Config Dataclasses"]
    
    C --> D["ExperimentConfig.get_from_yaml()"]
    C --> E["AlgorithmConfig.get_from_yaml()"]
    C --> F["ModelConfig.get_from_yaml()"]
    C --> G["TaskClass.get_from_yaml()"]
    
    D --> H["Experiment Constructor"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Experiment.run()"]
```

**Configuration Loading Pattern:**

All major components follow a consistent pattern for configuration loading:

```python
# Load from default YAML location
config = ExperimentConfig.get_from_yaml()

# Load from custom path  
config = ExperimentConfig.get_from_yaml("/path/to/config.yaml")

# Same pattern for all config types
algorithm_config = AlgorithmConfig.get_from_yaml()
model_config = ModelConfig.get_from_yaml()
task = Task.VMAS.Navigation.get_from_yaml()
```

**Sources:** [benchmarl/experiment/experiment.py:256-278](), [benchmarl/algorithms/common.py:404-424]()

## Logging and Monitoring API

The `Logger` class handles experiment monitoring, metrics collection, and integration with external logging services.

```mermaid
classDiagram
    class Logger {
        +experiment_config: ExperimentConfig
        +loggers: List[TorchRLLogger]
        +json_writer: JsonWriter
        +log_collection(batch, task, total_frames, step) float
        +log_training(group, training_td, step) void
        +log_evaluation(rollouts, total_frames, step, video_frames) void
        +log_hparams(**kwargs) void
        +log(dict_to_log, step) void
        +commit() void
        +finish() void
    }
    
    class JsonWriter {
        +path: Path
        +run_data: Dict
        +data: Dict
        +write(total_frames, metrics, evaluation_step) void
    }
    
    Logger --> JsonWriter : json_writer
    Logger --> Experiment : used_by
```

**Sources:** [benchmarl/experiment/logger.py:29-458]()

### Logger Class

The `Logger` class coordinates multiple logging backends and handles metric aggregation.

**Constructor Parameters:**
- `experiment_name: str` - Name identifier for the experiment
- `folder_name: str` - Directory path for log files
- `experiment_config: ExperimentConfig` - Configuration object with logging settings
- `group_map: Dict[str, List[str]]` - Agent group organization
- `seed: int` - Experiment random seed

**Key Methods:**
- `log_collection(batch: TensorDictBase, task: Task, total_frames: int, step: int) -> float` - Log training data collection metrics
- `log_training(group: str, training_td: TensorDictBase, step: int)` - Log algorithm training metrics  
- `log_evaluation(rollouts: List[TensorDictBase], total_frames: int, step: int, video_frames: Optional[List])` - Log evaluation results
- `log_hparams(**kwargs)` - Log hyperparameters and configuration
- `commit()` - Commit pending log entries to backends
- `finish()` - Finalize logging and clean up resources

**Supported Logging Backends:**
- CSV files for tabular data
- TensorBoard for scalar metrics and videos
- Weights & Biases (wandb) for cloud-based tracking
- MLflow for experiment management

**Sources:** [benchmarl/experiment/logger.py:29-280]()

## Callback System API

The callback system enables custom logic injection at key points during experiment execution.

```mermaid
classDiagram
    class CallbackNotifier {
        +callbacks: List[Callback]
        +_on_setup() void
        +_on_batch_collected(batch) void
        +_on_train_step(batch, group) Optional[TensorDictBase]
        +_on_train_end(training_td, group) void
        +_on_evaluation_end(rollouts) void
    }
    
    class Callback {
        <<abstract>>
        +on_setup(experiment) void
        +on_batch_collected(batch) void  
        +on_train_step(batch, group) Optional[TensorDictBase]
        +on_train_end(training_td, group) void
        +on_evaluation_end(rollouts) void
    }
    
    Experiment --|> CallbackNotifier
    CallbackNotifier --> Callback : manages
```

**Callback Hook Points:**
- `on_setup(experiment: Experiment)` - Called after experiment initialization
- `on_batch_collected(batch: TensorDictBase)` - Called after each data collection batch
- `on_train_step(batch: TensorDictBase, group: str) -> Optional[TensorDictBase]` - Called during each training step
- `on_train_end(training_td: TensorDictBase, group: str)` - Called after training iteration completes
- `on_evaluation_end(rollouts: List[TensorDictBase])` - Called after evaluation episodes

**Sources:** [benchmarl/experiment/experiment.py:317-347](), callback usage in [benchmarl/experiment/experiment.py:721-751]()

## Benchmark API

The `Benchmark` class orchestrates multiple experiments for systematic evaluation across algorithm and environment combinations.

```mermaid
flowchart TD
    A["Benchmark"] --> B["Experiment 1<br/>(Alg1 + Env1)"]
    A --> C["Experiment 2<br/>(Alg1 + Env2)"]  
    A --> D["Experiment 3<br/>(Alg2 + Env1)"]
    A --> E["Experiment 4<br/>(Alg2 + Env2)"]
    
    B --> F["Results Aggregation"]
    C --> F
    D --> F  
    E --> F
    
    F --> G["Statistical Analysis"]
    F --> H["Comparative Reporting"]
```

**Key Benchmark Methods:**
- `run()` - Execute all configured experiment combinations
- `run_sequential()` - Run experiments one after another
- `run_parallel()` - Run experiments concurrently when possible

**Sources:** Based on benchmark system architecture shown in diagrams

## API Usage Patterns

### Basic Experiment Setup

```python
# Load configurations
experiment_config = ExperimentConfig.get_from_yaml()
algorithm_config = MappoConfig.get_from_yaml()
model_config = MlpConfig.get_from_yaml()
task = VmasTask.NAVIGATION.get_from_yaml()

# Create and run experiment
experiment = Experiment(
    task=task,
    algorithm_config=algorithm_config,
    model_config=model_config,
    seed=42,
    config=experiment_config
)
experiment.run()
```

### Custom Algorithm Implementation

```python
class CustomAlgorithm(Algorithm):
    def _get_loss(self, group, policy_for_loss, continuous):
        # Implement loss function
        pass
        
    def _get_policy_for_loss(self, group, model_config, continuous):
        # Implement policy network
        pass
        
    def process_batch(self, group, batch):
        # Process collected data
        return batch

@dataclass        
class CustomAlgorithmConfig(AlgorithmConfig):
    @staticmethod
    def associated_class():
        return CustomAlgorithm
        
    @staticmethod  
    def on_policy():
        return True
```

**Sources:** [benchmarl/algorithms/common.py:280-364](), [benchmarl/algorithms/common.py:404-481]()