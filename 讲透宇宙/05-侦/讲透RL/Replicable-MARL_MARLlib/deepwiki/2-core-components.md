<!-- source: DeepWiki mcp.deepwiki.com · repo Replicable-MARL/MARLlib · page 2 Core Components · fetched 2026-11-13 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/handbook/architecture.rst](docs/source/handbook/architecture.rst)
- [docs/source/handbook/env.rst](docs/source/handbook/env.rst)
- [docs/source/handbook/installation.rst](docs/source/handbook/installation.rst)
- [docs/source/handbook/intro.rst](docs/source/handbook/intro.rst)
- [docs/source/handbook/quick_start.rst](docs/source/handbook/quick_start.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/resources/benchmarks.rst](docs/source/resources/benchmarks.rst)
- [marllib/marl/__init__.py](marllib/marl/__init__.py)
- [marllib/marl/algos/core/CC/maddpg.py](marllib/marl/algos/core/CC/maddpg.py)
- [marllib/marl/algos/core/IL/ddpg.py](marllib/marl/algos/core/IL/ddpg.py)
- [marllib/marl/algos/core/VD/facmac.py](marllib/marl/algos/core/VD/facmac.py)
- [marllib/marl/algos/run_cc.py](marllib/marl/algos/run_cc.py)
- [marllib/marl/algos/run_il.py](marllib/marl/algos/run_il.py)
- [marllib/marl/algos/run_vd.py](marllib/marl/algos/run_vd.py)

</details>



This page provides an overview of the core components that make up the MARLlib framework - the essential building blocks that enable the library's multi-agent reinforcement learning capabilities. For more detailed information about specific environments, see [Environments](#4), and for algorithms, see [Algorithms](#3).

## System Architecture Overview

MARLlib is built on a modular architecture that separates concerns into distinct components while maintaining integration through well-defined interfaces. This design allows researchers to focus on specific aspects of MARL without worrying about the entire system.

```mermaid
graph TD
    User["User"] --> API["MARLlib API"]
    
    API --> EnvAPI["Environment API"]
    API --> AlgoAPI["Algorithm API"]
    API --> ModelAPI["Model API"]
    API --> TrainAPI["Training API"]
    
    EnvAPI --> make_env["marl.make_env()"]
    AlgoAPI --> algo_init["marl.algos.algorithm()"]
    ModelAPI --> build_model["marl.build_model()"]
    TrainAPI --> algo_fit["algorithm.fit()"]
    
    subgraph "Core Workflow"
        make_env --> algo_init
        algo_init --> build_model
        build_model --> algo_fit
    end
```

Sources:
- [marllib/marl/__init__.py:72-153]()
- [marllib/marl/__init__.py:156-224]()
- [marllib/marl/__init__.py:227-357]()

## Environment System

The Environment System provides a unified interface to various multi-agent environments, handling environment creation, configuration, and agent-environment interactions.

### Environment API

The main entry point is the `make_env()` function, which creates and configures environments:

```python
env = marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)
```

This function loads environment configurations from YAML files, updates them with user-provided parameters, registers the environment with Ray, and returns an environment instance that follows a standardized interface.

### Environment Registry

MARLlib maintains two environment registries:
- `ENV_REGISTRY`: Standard multi-agent environments
- `COOP_ENV_REGISTRY`: Environments modified to provide global rewards (for cooperative tasks)

```mermaid
graph TD
    User["User"] --> MakeEnv["marl.make_env()"]
    
    MakeEnv --> EnvRegistry["Environment Registration"]
    EnvRegistry --> StdReg["ENV_REGISTRY"]
    EnvRegistry --> CoopReg["COOP_ENV_REGISTRY"]
    
    StdReg --> EnvClass["Environment Class"]
    CoopReg --> CoopEnvClass["Cooperative Environment Class"]
    
    EnvClass & CoopEnvClass --> EnvInterface["Environment Interface"]
    EnvInterface --> Reset["reset()"]
    EnvInterface --> Step["step(actions)"]
    EnvInterface --> GetInfo["get_env_info()"]
    
    MakeEnv --> EnvConfig["Environment Configuration"]
    EnvConfig --> YAMLConfig["YAML Config"]
    EnvConfig --> UserParams["User Parameters"]
    EnvConfig --> CmdLineArgs["Command-line Arguments"]
```

Sources:
- [marllib/marl/__init__.py:72-153]()
- [docs/source/handbook/env.rst:8-1050]()

## Algorithm Framework

The Algorithm Framework provides a variety of MARL algorithms categorized by their learning approach:

1. **Independent Learning (IL)**: Agents learn independently without considering other agents
2. **Centralized Critic (CC)**: Uses shared information during training while maintaining decentralized execution
3. **Value Decomposition (VD)**: Decomposes a global value function into individual components

### Algorithm Categories and Pipeline

```mermaid
graph TD
    AlgoManager["_AlgoManager"] --> AlgoCategories["Algorithm Categories"]
    
    AlgoCategories --> IL["Independent Learning (IL)"]
    AlgoCategories --> CC["Centralized Critic (CC)"]
    AlgoCategories --> VD["Value Decomposition (VD)"]
    
    IL --> ILAlgos["IL Algorithms"]
    ILAlgos --> IPPO["IPPO"]
    ILAlgos --> IA2C["IA2C"]
    ILAlgos --> IDDPG["IDDPG"]
    ILAlgos --> IQL["IQL"]
    
    CC --> CCAlgos["CC Algorithms"]
    CCAlgos --> MAPPO["MAPPO"]
    CCAlgos --> MADDPG["MADDPG"]
    CCAlgos --> COMA["COMA"]
    CCAlgos --> HAPPO["HAPPO"]
    
    VD --> VDAlgos["VD Algorithms"]
    VDAlgos --> QMIX["QMIX"]
    VDAlgos --> VDN["VDN"]
    VDAlgos --> FACMAC["FACMAC"]
    VDAlgos --> VDPPO["VDPPO"]
    
    IL --> RunIL["run_il.py"]
    CC --> RunCC["run_cc.py"]
    VD --> RunVD["run_vd.py"]
```

Each algorithm category has its own execution pipeline:
- Independent Learning: [marllib/marl/algos/run_il.py]()
- Centralized Critic: [marllib/marl/algos/run_cc.py]()
- Value Decomposition: [marllib/marl/algos/run_vd.py]()

These pipelines handle policy mapping, space checking, and integration with the Ray training framework.

### Algorithm Initialization and Configuration

Algorithms are initialized using the `marl.algos` interface:

```python
algorithm = marl.algos.mappo(hyperparam_source="mpe")
```

This loads hyperparameters from a specified source (environment-specific tuned values, common defaults, or test settings) and allows further customization through additional parameters.

Sources:
- [marllib/marl/__init__.py:227-357]()
- [marllib/marl/algos/run_il.py:36-157]()
- [marllib/marl/algos/run_cc.py:61-198]()
- [marllib/marl/algos/run_vd.py:38-212]()

## Model Architecture

The Model Architecture in MARLlib defines the neural network structures used by agents for learning and decision-making. Models are selected and configured based on the environment, algorithm, and user preferences.

### Model Building

Models are built using the `build_model()` function:

```python
model = marl.build_model(env, algorithm, {"core_arch": "mlp", "encode_layer": "128-256"})
```

This function selects the appropriate model class based on the algorithm type and configures it based on user preferences.

### Model Types

MARLlib supports different model types for each algorithm category:

```mermaid
graph TD
    BuildModel["marl.build_model()"] --> AlgoType{Algorithm Type}
    
    AlgoType -->|DDPG-based| DDPGModels["DDPG Models"]
    AlgoType -->|Joint Q-Learning| JointQModels["Joint Q Models"]
    AlgoType -->|Other| StandardModels["Standard Models"]
    
    DDPGModels --> DDPGSeriesModels["DDPGSeriesMLP / DDPGSeriesRNN"]
    JointQModels --> JointQModels["JointQMLP / JointQRNN"]
    
    StandardModels --> ModelCategory{Algorithm Category}
    
    ModelCategory -->|"IL"| ILModels["IL Models"]
    ModelCategory -->|"CC"| CCModels["CC Models"]
    ModelCategory -->|"VD"| VDModels["VD Models"]
    
    ILModels --> ILModelTypes["BaseMLP / BaseRNN"]
    CCModels --> CCModelTypes["CentralizedCriticMLP / CentralizedCriticRNN"]
    VDModels --> VDModelTypes["ValueDecompMLP / ValueDecompRNN"]
    
    DDPGSeriesModels & JointQModels & ILModelTypes & CCModelTypes & VDModelTypes --> Encoder["Observation Encoder"]
    Encoder --> FCEncoder["FC Encoder (1D)"]
    Encoder --> CNNEncoder["CNN Encoder (2D+)"]
```

The core architecture can be either MLP (Multi-Layer Perceptron) for memoryless policies or RNN (GRU/LSTM) for policies with memory. Observation encoders are automatically selected based on the observation space dimension.

### Model Components

Model components vary by algorithm type:

- **Independent Learning Models**: Policy networks that map observations to actions
- **Centralized Critic Models**: Policy networks + centralized critic networks that leverage shared information
- **Value Decomposition Models**: Policy networks + value networks + mixing networks that combine individual values

Sources:
- [marllib/marl/__init__.py:156-224]()
- [marllib/marl/algos/core/IL/ddpg.py:302-442]()
- [marllib/marl/algos/core/VD/facmac.py:86-131]()
- [marllib/marl/algos/core/CC/maddpg.py:247-298]()

## Training System

The Training System manages the training process, leveraging Ray for distributed execution and providing a unified interface across different algorithms.

### Training API

Training is initiated through the `algorithm.fit()` method:

```python
algorithm.fit(env, model, stop={"timesteps_total": 1000000}, share_policy="group")
```

This method combines environment, model, and algorithm configurations, then delegates to the appropriate execution pipeline based on the algorithm type.

### Ray Integration and Data Flow

MARLlib leverages Ray for distributed training, with the following components:

```mermaid
sequenceDiagram
    participant User
    participant AlgoFit as algorithm.fit()
    participant RayExec as Ray Execution Plan
    participant Workers
    participant Learner
    participant Environment
    
    User->>AlgoFit: Start training
    AlgoFit->>RayExec: Initialize execution plan
    RayExec->>Workers: Create workers
    
    loop Training Loop
        Workers->>Environment: Collect experiences
        Environment->>Workers: Return observations, rewards
        Workers->>Learner: Send experiences
        Learner->>Learner: Update models
        Learner->>Workers: Synchronize parameters
        Workers->>RayExec: Report metrics
        RayExec->>AlgoFit: Check stopping conditions
    end
    
    AlgoFit->>User: Return results
```

### Policy Sharing

MARLlib supports different policy sharing strategies:

- **all**: All agents share the same policy
- **group**: Agents within predefined groups share policies
- **individual**: Each agent has its own policy

The sharing strategy is configured through the `share_policy` parameter in the `fit()` method and affects how parameters are shared and updated during training.

Sources:
- [marllib/marl/__init__.py:287-334]()
- [marllib/marl/algos/run_il.py:36-157]()
- [marllib/marl/algos/run_cc.py:61-198]()
- [marllib/marl/algos/run_vd.py:38-212]()

## Configuration System

The Configuration System provides flexible configuration options at multiple levels with different priorities:

1. **File-based Configuration**: Default settings in YAML files
2. **API-based Configuration**: Settings provided through API parameters
3. **Command-line Arguments**: Settings provided through command-line arguments

Later configurations override earlier ones, allowing for fine-grained customization while maintaining sensible defaults.

```mermaid
graph TD
    ConfigSystem["Configuration System"] --> ConfigLevels["Configuration Levels"]
    ConfigLevels --> FileBased["File-based (Default)"]
    ConfigLevels --> APIBased["API-based (Override)"]
    ConfigLevels --> CommandLine["Command-line (Highest Priority)"]
    
    ConfigSystem --> ConfigCategories["Configuration Categories"]
    ConfigCategories --> EnvConfig["Environment Config"]
    ConfigCategories --> AlgoConfig["Algorithm Config"]
    ConfigCategories --> ModelConfig["Model Config"]
    ConfigCategories --> TrainConfig["Training Config"]
    
    EnvConfig --> EnvYAML["envs/base_env/config/*.yaml"]
    AlgoConfig --> AlgoYAML["algos/hyperparams/*/algorithm.yaml"]
    ModelConfig --> ModelYAML["models/configs/*.yaml"]
    TrainConfig --> RayYAML["ray/ray.yaml"]
```

Configuration files are structured by category:
- **Environment Configuration**: Controls environment creation and behavior
- **Algorithm Configuration**: Controls algorithm hyperparameters
- **Model Configuration**: Controls model architecture
- **Training Configuration**: Controls training process parameters

This multi-level, category-based approach allows researchers to customize any aspect of the system while maintaining integration between components.

Sources:
- [marllib/marl/__init__.py:43-69]()
- [marllib/marl/__init__.py:72-153]()
- [marllib/marl/__init__.py:244-286]()
- [docs/source/handbook/quick_start.rst:12-86]()

## Integration and Workflow

The integration of all components creates a coherent workflow from environment creation to model training:

```mermaid
graph LR
    subgraph "User API"
        MakeEnv["1. make_env()"]
        AlgoInit["2. algos.algorithm()"]
        BuildModel["3. build_model()"]
        AlgoFit["4. algorithm.fit()"]
    end
    
    subgraph "Internal Processing"
        EnvReg["Environment Registration"]
        AlgoConfig["Algorithm Configuration"]
        ModelSelect["Model Selection"]
        RayExec["Ray Execution"]
    end
    
    MakeEnv --> EnvReg
    AlgoInit --> AlgoConfig
    BuildModel --> ModelSelect
    AlgoFit --> RayExec
    
    EnvReg --> AlgoConfig
    AlgoConfig --> ModelSelect
    ModelSelect --> RayExec
```

The workflow follows these steps:

1. **Environment Creation**: Use `make_env()` to create and configure the environment
2. **Algorithm Initialization**: Use `marl.algos.algorithm()` to initialize the algorithm with appropriate hyperparameters
3. **Model Building**: Use `build_model()` to create the agent models based on environment and algorithm
4. **Training**: Use `algorithm.fit()` to start the training process with the desired configuration

This integrated workflow enables researchers to quickly set up and execute MARL experiments while maintaining flexibility to customize any component.

Sources:
- [marllib/marl/__init__.py:72-334]()
- [README.md:41-57]()
- [docs/source/handbook/quick_start.rst:92-104]()

## Summary

MARLlib's core components work together to provide a comprehensive framework for multi-agent reinforcement learning:

- The **Environment System** provides a unified interface to various multi-agent environments
- The **Algorithm Framework** offers algorithms categorized by their learning approach
- The **Model Architecture** defines neural network structures for different algorithm types
- The **Training System** manages distributed training through Ray integration
- The **Configuration System** enables flexible customization at multiple levels

This modular design allows researchers to focus on specific aspects while ensuring seamless integration between components, making MARLlib a powerful tool for MARL research and development.

---

