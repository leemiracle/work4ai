# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to RecSim, a configurable simulation platform for recommender systems research. It covers the platform's core purpose, architectural design, and key components. For detailed installation and setup instructions, see [Getting Started](#2). For in-depth exploration of specific components, see [Agents](#4), [Environments](#5), and [Choice Models](#6).

## What is RecSim?

RecSim is a configurable platform for authoring simulation environments for recommender systems that naturally supports sequential interaction with users. The platform enables researchers and practitioners to create new environments that reflect particular aspects of user behavior and item structure at a level of abstraction well-suited to pushing the limits of current reinforcement learning and recommender system techniques.

RecSim allows the creation of environments with configurable assumptions about:
- User preferences and item familiarity
- User latent state and its dynamics  
- Choice models and other user response behavior

The platform serves as a bridge between reinforcement learning research and recommender systems, providing a standardized framework for experimentation and comparison of different approaches.

**Sources:** [README.md:1-15]()

## Core Architecture

RecSim follows a modular architecture that separates concerns across four main layers: agents, environments, choice models, and infrastructure. This design enables flexible composition of different components to create diverse simulation scenarios.

### RecSim Platform Architecture

```mermaid
graph TB
    subgraph "RecSim Core Platform"
        MainEntry["main.py"]
        RunnerLib["runner_lib"]
        GinConfig["gin configuration"]
    end
    
    subgraph "Agent Layer"
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        DQNAgentRecSim["DQNAgentRecSim"]
        ClusterBanditAgent["ClusterBanditAgent"] 
        GreedyPCTRAgent["GreedyPCTRAgent"]
        RandomAgent["RandomAgent"]
    end
    
    subgraph "Environment Layer"
        SingleUserEnvironment["SingleUserEnvironment"]
        InterestExploration["Interest Exploration Environment"]
        InterestEvolution["Interest Evolution Environment"]
    end
    
    subgraph "Choice Models"
        AbstractChoiceModel["AbstractChoiceModel"]
        MultinomialLogitChoiceModel["MultinomialLogitChoiceModel"]
        ExponentialCascadeChoiceModel["ExponentialCascadeChoiceModel"]
    end
    
    subgraph "External Dependencies"
        Dopamine["dopamine-rl"]
        TensorFlow["tensorflow"]
        Gym["gym"]
    end
    
    MainEntry --> RunnerLib
    MainEntry --> GinConfig
    RunnerLib --> AbstractAgent
    RunnerLib --> SingleUserEnvironment
    
    AbstractAgent --> DQNAgentRecSim
    AbstractAgent --> ClusterBanditAgent
    AbstractAgent --> GreedyPCTRAgent
    AbstractAgent --> RandomAgent
    
    SingleUserEnvironment --> InterestExploration
    SingleUserEnvironment --> InterestEvolution
    
    InterestExploration --> AbstractChoiceModel
    InterestEvolution --> AbstractChoiceModel
    
    AbstractChoiceModel --> MultinomialLogitChoiceModel
    AbstractChoiceModel --> ExponentialCascadeChoiceModel
    
    DQNAgentRecSim --> Dopamine
    Dopamine --> TensorFlow
    SingleUserEnvironment --> Gym
```

**Sources:** [README.md:1-97](), [setup.py:29-37]()

## Key Components

### Agents

Agents represent recommendation algorithms that learn to make decisions based on user interactions. RecSim provides several categories of agents:

| Agent Type | Base Class | Key Implementations | Purpose |
|------------|------------|-------------------|---------|
| Deep RL | `DQNAgentRecSim` | `FullSlateQAgent`, `SlateDecompQAgent` | Complex sequential decision making |
| Bandit | `ClusterBanditAgent` | UCB1, Thompson Sampling, GLM-UCB | Multi-armed bandit approaches |
| Baseline | `AbstractEpisodicRecommenderAgent` | `GreedyPCTRAgent`, `RandomAgent` | Simple comparison baselines |

For detailed information about agent implementations, see [Agents](#4).

### Environments  

Environments simulate the user-item interaction ecosystem, including user behavior, document availability, and response dynamics. RecSim includes two primary simulation environments:

- **Interest Exploration Environment**: Models users discovering new content areas
- **Interest Evolution Environment**: Simulates how user preferences change over time

For comprehensive environment documentation, see [Environments](#5).

### Choice Models

Choice models determine how users select items from presented recommendations. These models capture different assumptions about user decision-making processes:

- `MultinomialLogitChoiceModel`: Standard logistic choice behavior
- `ExponentialCascadeChoiceModel`: Sequential consideration with position effects
- `ProportionalCascadeChoiceModel`: Proportional cascade selection

For complete choice model specifications, see [Choice Models](#6).

**Sources:** [README.md:88-90]()

## Component Interaction Flow

The following diagram illustrates how RecSim components interact during a simulation episode:

### Simulation Execution Flow

```mermaid
graph TD
    subgraph "Experiment Setup"
        GinConfigFiles["gin configuration files"]
        TrainRunner["TrainRunner"]
        EvalRunner["EvalRunner"]
    end
    
    subgraph "Core Simulation Loop"
        Environment["Environment.step()"]
        Agent["Agent.step()"]
        UserModel["User.generate_response()"]
        ChoiceModel["ChoiceModel.score_documents()"]
        DocumentSampler["DocumentSampler.sample_document()"]
    end
    
    subgraph "Data Recording"
        TFRecordLogger["episode logging to tfrecord"]
        TensorBoardMetrics["tensorboard metrics"]
        CheckpointManager["checkpoint management"]
    end
    
    GinConfigFiles --> TrainRunner
    GinConfigFiles --> EvalRunner
    TrainRunner --> Environment
    EvalRunner --> Environment
    
    Environment --> UserModel
    Environment --> DocumentSampler
    Environment --> Agent
    
    Agent --> Environment
    UserModel --> ChoiceModel
    ChoiceModel --> Environment
    
    Environment --> TFRecordLogger
    Environment --> TensorBoardMetrics
    Agent --> CheckpointManager
```

The simulation follows this execution pattern:

1. **Configuration**: Gin files specify agent, environment, and experimental parameters
2. **Initialization**: `TrainRunner` or `EvalRunner` instantiate configured components  
3. **Episode Loop**: Environment and agent exchange observations, actions, and rewards
4. **User Response**: User models generate responses using choice models and document samplers
5. **Data Recording**: Metrics and episode data are logged for analysis

**Sources:** [README.md:60-78]()

## Platform Dependencies

RecSim builds upon several key external libraries:

| Dependency | Version Requirement | Purpose |
|------------|-------------------|---------|
| `dopamine-rl` | >= 2.0.5 | Deep reinforcement learning framework |
| `tensorflow` | 1.15.0 | Machine learning backend |
| `gym` | Latest | Standard RL environment interface |
| `gin-config` | Latest | Configuration management |
| `numpy`, `scipy` | Latest | Numerical computing |

The platform requires TensorFlow 1.15.0, which is the final 1.x release including GPU support for Ubuntu and Windows.

**Sources:** [setup.py:29-37](), [README.md:49-56]()

## Configuration and Extensibility

RecSim uses the Gin configuration framework to enable flexible experimentation without code changes. Key configuration points include:

- Agent selection and hyperparameters
- Environment and user model parameters  
- Choice model specifications
- Training and evaluation settings

The modular architecture supports easy extension through:
- Custom agent implementations inheriting from base classes
- New environment definitions with configurable user and document models
- Pluggable choice models for different user behavior assumptions

For detailed configuration management, see [Configuration Management](#7.2). For extension patterns, see [Custom Environment Development](#5.3).

**Sources:** [README.md:63-71]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)
- [setup.py](setup.py)

</details>



This document guides you through installing RecSim, understanding its core concepts, and running your first recommender systems simulation. It covers the essential setup steps, basic usage patterns, and initial exploration of the platform.

For detailed information about developing custom environments, see [Custom Environment Development](#5.3). For comprehensive agent development guidance, see [Agents](#4).

## Installation and Dependencies

RecSim can be installed using pip, but requires careful attention to dependency versions due to its reliance on TensorFlow 1.15.0 and the Dopamine reinforcement learning framework.

### Core Installation

The recommended installation approach involves installing Dopamine first, followed by RecSim:

```bash
pip install git+https://github.com/google/dopamine.git
pip install recsim
```

### Dependencies

RecSim requires the following core dependencies:

| Package | Purpose | Notes |
|---------|---------|--------|
| `dopamine-rl >= 2.0.5` | RL framework backend | Must be latest version from GitHub |
| `tensorflow` | Deep learning framework | Requires TensorFlow 1.15.0 |
| `gin-config` | Configuration management | Enables flexible experiment setup |
| `gym` | Environment interface | Provides OpenAI Gym compatibility |
| `numpy`, `scipy` | Scientific computing | Core numerical operations |
| `absl-py` | Google utilities | Logging and flags |

**Important**: TensorFlow 1.15.0 is the final 1.x release and is required for compatibility with Dopamine. This version includes GPU support for Ubuntu and Windows.

Sources: [README.md:41-56](), [setup.py:29-37]()

## Core Simulation Architecture

RecSim implements a configurable simulation platform where agents interact with environments through a structured loop. Understanding this architecture is essential for effective usage.

### Simulation Components

```mermaid
graph TB
    subgraph "Core Simulation Loop"
        Agent["Agent<br/>(AbstractEpisodicRecommenderAgent)"]
        Environment["Environment<br/>(environment.Environment)"]
        UserModel["User Model<br/>(AbstractUserModel)"]
        DocSampler["Document Sampler<br/>(AbstractDocumentSampler)"]
        ChoiceModel["Choice Model<br/>(MultinomialLogitChoiceModel)"]
    end
    
    subgraph "Data Flow"
        Observation["Observation<br/>{user, doc, response}"]
        Action["Action<br/>(slate indices)"]
        Reward["Reward<br/>(float)"]
    end
    
    subgraph "Infrastructure"
        Runner["Runner<br/>(TrainRunner/EvalRunner)"]
        GymWrapper["Gym Wrapper<br/>(RecSimGymEnv)"]
        TensorBoard["TensorBoard<br/>(logging)"]
    end
    
    Runner --> Environment
    Runner --> Agent
    Environment --> UserModel
    Environment --> DocSampler
    UserModel --> ChoiceModel
    
    Environment --> Observation
    Agent --> Action
    Environment --> Reward
    
    GymWrapper --> Environment
    Runner --> TensorBoard
```

Sources: [README.md:1-15](), [recsim/colab/RecSim_Overview.ipynb:40-61]()

### Simulation Loop Details

Each simulation step follows this precise sequence:

```mermaid
sequenceDiagram
    participant R as "Runner"
    participant A as "Agent"
    participant E as "Environment"
    participant U as "UserModel"
    participant D as "DocSampler"
    
    R->>E: reset()
    E->>U: reset_user()
    E->>D: sample_documents()
    E->>A: initial_observation
    
    loop Episode Steps
        A->>E: step(slate)
        E->>U: simulate_response(slate)
        U->>E: responses
        E->>U: update_state(responses)
        E->>D: resample_documents()
        E->>A: observation, reward, done
    end
```

Sources: [recsim/colab/RecSim_Overview.ipynb:50-61](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:45-54]()

## Running Your First Simulation

### Basic Example Setup

RecSim provides pre-built environments and agents for immediate experimentation. The Interest Exploration environment demonstrates core functionality:

**Environment Configuration:**
```python
env_config = {
    'slate_size': 2,           # Number of items recommended per step
    'num_candidates': 15,      # Size of document corpus
    'resample_documents': True, # Refresh corpus each step
    'seed': 0                  # Random seed for reproducibility
}
```

**Command Line Execution:**
```bash
cd recsim/recsim
python main.py --logtostderr \
  --base_dir="/tmp/recsim/interest_exploration_full_slate_q" \
  --agent_name=full_slate_q \
  --environment_name=interest_exploration \
  --episode_log_file='episode_logs.tfrecord' \
  --gin_bindings=simulator.runner_lib.Runner.max_steps_per_episode=100 \
  --gin_bindings=simulator.runner_lib.TrainRunner.num_iterations=10 \
  --gin_bindings=simulator.runner_lib.TrainRunner.max_training_steps=100 \
  --gin_bindings=simulator.runner_lib.EvalRunner.max_eval_episodes=5
```

Sources: [README.md:58-78]()

### Programmatic Usage

For programmatic control, use the `runner_lib` module:

```python
from recsim.environments import interest_evolution
from recsim.agents import full_slate_q_agent
from recsim.simulator import runner_lib

def create_agent(sess, environment, eval_mode, summary_writer=None):
    kwargs = {
        'observation_space': environment.observation_space,
        'action_space': environment.action_space,
        'summary_writer': summary_writer,
        'eval_mode': eval_mode,
    }
    return full_slate_q_agent.FullSlateQAgent(sess, **kwargs)

runner = runner_lib.TrainRunner(
    base_dir='/tmp/recsim/',
    create_agent_fn=create_agent,
    env=interest_evolution.create_environment(env_config),
    max_training_steps=50,
    num_iterations=10
)
runner.run_experiment()
```

Sources: [recsim/colab/RecSim_Overview.ipynb:139-222]()

### Key Configuration Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `slate_size` | Items shown to user per recommendation | 2-10 |
| `num_candidates` | Total documents available | 10-100 |
| `resample_documents` | Whether to refresh corpus | True/False |
| `max_steps_per_episode` | Length of user sessions | 50-200 |
| `max_training_steps` | Total training iterations | 1000-10000 |

Sources: [recsim/colab/RecSim_Overview.ipynb:166-191]()

## Understanding Observations and Actions

### Observation Structure

RecSim observations are dictionaries with three keys:

```mermaid
graph LR
    subgraph "Observation Dictionary"
        User["'user'<br/>Observable user features"]
        Doc["'doc'<br/>Document corpus features"]
        Response["'response'<br/>User response to last slate"]
    end
    
    subgraph "Document Features"
        DocID["Document ID<br/>(integer)"]
        Features["Feature Dict<br/>(environment-specific)"]
    end
    
    subgraph "Response Features"  
        Click["Click<br/>(binary)"]
        Engagement["Engagement<br/>(float)"]
        Meta["Metadata<br/>(environment-specific)"]
    end
    
    Doc --> DocID
    Doc --> Features
    Response --> Click
    Response --> Engagement
    Response --> Meta
```

### Action Format

Actions are slates represented as lists of document indices:

```python
# Recommend documents at positions 0, 1 from the corpus
slate = [0, 1]  # MultiDiscrete action space

# Action space specification
action_space = MultiDiscrete([num_candidates] * slate_size)
```

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:187-195](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:336-427]()

## Monitoring and Visualization

### TensorBoard Integration

RecSim automatically logs metrics to TensorBoard for experiment monitoring:

```bash
tensorboard --logdir=/tmp/recsim/interest_exploration_full_slate_q/ --port=2222
```

**Key Metrics Available:**
- Cumulative reward per episode
- User satisfaction metrics
- Agent learning curves
- Environment-specific statistics

### Episode Logs

Detailed simulation data is saved in TFRecord format:

```bash
# Episode logs location
/tmp/recsim/episode_logs.tfrecord
```

These logs contain complete interaction histories for offline analysis.

Sources: [README.md:74-81](), [recsim/colab/RecSim_Overview.ipynb:260-276]()

## Available Environments and Agents

### Pre-built Environments

| Environment | Purpose | Key Features |
|-------------|---------|--------------|
| `interest_exploration` | User topic discovery | Clustered documents, exploration-exploitation |
| `interest_evolution` | Dynamic preferences | User state evolution, temporal dynamics |

### Pre-built Agents

| Agent | Algorithm | Suitable For |
|-------|-----------|--------------|
| `full_slate_q` | Deep Q-Network | Complex state spaces |
| `slate_decomp_q` | Decomposed Q-learning | Large action spaces |
| `cluster_bandit` | Multi-armed bandits | Exploration scenarios |
| `greedy_pctr` | Greedy baseline | Comparison benchmarks |

Sources: [README.md:84-90](), [recsim/colab/RecSim_Overview.ipynb:117-120]()

## Next Steps

### Learning Path

1. **Explore Tutorials**: Start with the Colab notebooks in [Tutorials and Examples](#8.3)
2. **Understand Environments**: Read [Environments](#5) for detailed environment concepts  
3. **Study Agents**: Review [Agents](#4) for recommendation algorithm development
4. **Custom Development**: Use [Custom Environment Development](#5.3) for creating new scenarios

### Advanced Usage

- **Configuration Management**: Learn Gin configuration in [Configuration Management](#7.2)
- **Experiment Infrastructure**: Explore [Experiment Infrastructure](#7) for large-scale experiments
- **Extension Patterns**: Study [Development Guide](#8) for contribution workflows

### Common Next Steps

1. Modify existing environments with custom reward functions
2. Implement simple baseline agents for comparison
3. Create custom user models for specific scenarios
4. Design new document sampling strategies

Sources: [README.md:82-97]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/choice_model_test.py](recsim/choice_model_test.py)
- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)

</details>



This document explains the fundamental concepts and abstractions that form the foundation of RecSim. It covers the basic building blocks that developers need to understand to create agents, environments, and run simulations. For specific implementation details about agents, see [Agents](#4). For environment development, see [Environments](#5). For experiment setup and configuration, see [Experiment Infrastructure](#7).

## Simulation Overview

RecSim implements a reinforcement learning framework where recommendation agents interact with simulated users and document corpora through discrete time steps. The core abstraction is an episodic interaction loop where agents observe user states and document features, select slates of items to recommend, and receive user responses and rewards.

```mermaid
graph TB
    subgraph "Core Simulation Loop"
        Start[Episode Start] --> Reset[Environment Reset]
        Reset --> UserSample[Sample User]
        UserSample --> DocSample[Sample Documents]
        DocSample --> AgentObs[Agent Observes State]
        AgentObs --> AgentAct[Agent Selects Slate]
        AgentAct --> UserChoice[User Choice Model]
        UserChoice --> UserResp[Generate Response]
        UserResp --> UserUpdate[Update User State]
        UserUpdate --> Reward[Calculate Reward]
        Reward --> Terminal{Episode Terminal?}
        Terminal -->|No| DocSample
        Terminal -->|Yes| Start
    end
    
    subgraph "Core Components"
        Agent["AbstractEpisodicRecommenderAgent"]
        Environment["Environment"]
        UserModel["AbstractUserModel"]
        DocSampler["AbstractDocumentSampler"]
        ChoiceModel["AbstractChoiceModel"]
    end
    
    Agent --> AgentObs
    Agent --> AgentAct
    Environment --> Reset
    Environment --> Reward
    UserModel --> UserSample
    UserModel --> UserChoice
    UserModel --> UserResp
    UserModel --> UserUpdate
    DocSampler --> DocSample
    ChoiceModel --> UserChoice
```

Sources: [recsim/colab/RecSim_Overview.ipynb:46-58](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:46-53]()

## Agents

Agents implement recommendation algorithms that select slates of documents to present to users. All agents inherit from `AbstractEpisodicRecommenderAgent` and must implement a `step()` method that takes observations and returns action slates.

```mermaid
graph TD
    subgraph "Agent Architecture"
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        AbstractAgent --> DQNAgent["DQNAgentRecSim"]
        AbstractAgent --> BanditAgent["ClusterBanditAgent"]
        AbstractAgent --> SimpleAgent["GreedyPCTRAgent"]
        AbstractAgent --> RandomAgent["RandomAgent"]
        
        DQNAgent --> FullSlateQ["FullSlateQAgent"]
        DQNAgent --> SlateDecompQ["SlateDecompQAgent"]
        
        BanditAgent --> UCB1["UCB1Algorithm"]
        BanditAgent --> ThompsonSampling["ThompsonSampling"]
        
        subgraph "Hierarchical Layers"
            ClusterStats["ClusterClickStatsLayer"]
            AbstractBandit["AbstractClickBanditLayer"]
            HistoryLayer["FixedLengthHistoryLayer"]
        end
        
        ClusterStats --> AbstractBandit
        AbstractBandit --> BanditAgent
    end
```

The agent receives observations containing:
- `user`: Observable user state features
- `doc`: Dictionary mapping document IDs to observable document features  
- `response`: User responses to the previous recommendation slate

Agents return action slates as lists of document indices referencing the `doc` observation dictionary.

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:189-196](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:483-516]()

## Environments

Environments encapsulate the simulation dynamics through three main components: user models, document models, and choice models. The `Environment` class orchestrates these components to generate observations and handle agent actions.

### Document Model

Documents represent recommendable items with observable and latent features. Each document inherits from `AbstractDocument` and provides an `observation_space()` and `create_observation()` method.

```mermaid
graph LR
    subgraph "Document System"
        AbstractDoc["AbstractDocument"]
        DocSampler["AbstractDocumentSampler"]
        
        AbstractDoc --> LTSDoc["LTSDocument"]
        AbstractDoc --> IEDoc["IEDocument"]
        AbstractDoc --> IEvDoc["IEvDocument"]
        
        DocSampler --> LTSSampler["LTSDocumentSampler"]
        DocSampler --> IESampler["IETopicDocumentSampler"]
        DocSampler --> IEvSampler["IEvVideoSampler"]
        
        LTSSampler --> LTSDoc
        IESampler --> IEDoc
        IEvSampler --> IEvDoc
    end
    
    subgraph "Document Features"
        Observable["Observable Features"]
        Latent["Latent Features"]
        
        Observable --> Quality["quality"]
        Observable --> ClusterID["cluster_id"]
        Observable --> Features["features"]
        
        Latent --> Kaleness["kaleness"]
        Latent --> PopularityScore["popularity_score"]
    end
```

Document samplers generate document corpora according to specified distributions. The sampler's `sample_document()` method creates document instances with both observable features (visible to agents) and latent features (used internally by the simulation).

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:145-172](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:194-205]()

### User Model

User models simulate user behavior through state evolution and response generation. They consist of user states, user samplers, and response models.

```mermaid
graph TB
    subgraph "User Model Components"
        UserModel["AbstractUserModel"]
        UserState["AbstractUserState"]
        UserSampler["AbstractUserSampler"]
        Response["AbstractResponse"]
        
        UserModel --> UserState
        UserModel --> UserSampler
        UserModel --> Response
        
        UserState --> IEUserState["IEUserState"]
        UserState --> IEvUserState["IEvUserState"]
        UserState --> LTSUserState["LTSUserState"]
        
        UserSampler --> StaticSampler["LTSStaticUserSampler"]
        UserSampler --> IESampler["IEUserSampler"]
        
        Response --> IEResponse["IEResponse"]
        Response --> LTSResponse["LTSResponse"]
    end
    
    subgraph "User Model Methods"
        SimulateResponse["simulate_response()"]
        UpdateState["update_state()"]
        IsTerminal["is_terminal()"]
        ScoreDocument["score_document()"]
    end
    
    UserModel --> SimulateResponse
    UserModel --> UpdateState
    UserModel --> IsTerminal
    UserState --> ScoreDocument
```

User models implement:
- `simulate_response()`: Generates user responses to recommended slates
- `update_state()`: Updates user state based on interactions
- `is_terminal()`: Determines episode termination

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:328-371](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:539-687]()

### Choice Models

Choice models determine how users select items from recommended slates. RecSim provides several implementations of `AbstractChoiceModel`:

| Choice Model | Description | Key Parameters |
|--------------|-------------|----------------|
| `MultinomialLogitChoiceModel` | Multinomial logit selection | `choice_features` |
| `MultinomialProportionalChoiceModel` | Proportional selection | `min_normalizer` |
| `ExponentialCascadeChoiceModel` | Exponential cascade model | `attention_prob`, `score_scaling` |
| `ProportionalCascadeChoiceModel` | Proportional cascade model | `attention_prob`, `min_normalizer` |

Choice models use the user state's `score_document()` method to compute utilities for each document, then apply their selection mechanism to choose an item.

Sources: [recsim/choice_model_test.py:51-84](), [recsim/choice_model_test.py:117-166]()

## Observation and Action Spaces

RecSim uses OpenAI Gym-compatible observation and action spaces to define the agent-environment interface.

### Observation Space

The observation space is a `Dict` space with three keys:

```mermaid
graph LR
    subgraph "Observation Dictionary"
        ObsSpace["observation_space"]
        
        ObsSpace --> UserObs["'user'"]
        ObsSpace --> DocObs["'doc'"]
        ObsSpace --> RespObs["'response'"]
        
        UserObs --> UserFeatures["User Observable Features"]
        DocObs --> DocDict["Dict[doc_id, features]"]
        RespObs --> ResponseTuple["Tuple[Response, ...]"]
        
        UserFeatures --> UserBox["Box() or Dict()"]
        DocDict --> DocFeatures["Document Features"]
        ResponseTuple --> ResponseDict["Dict[metric, value]"]
    end
```

- `user`: Observable user state features as defined by `UserState.observation_space()`
- `doc`: Dictionary mapping document IDs to observable document features
- `response`: Tuple of user responses to the previous slate (None on first step)

### Action Space

The action space represents document slates as `MultiDiscrete` vectors where each element is an index into the document corpus.

```python
# Example: slate_size=3, num_candidates=10
action_space = MultiDiscrete([10, 10, 10])
# Agent returns: [2, 7, 1] representing documents at indices 2, 7, 1
```

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:189-196](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:320-327](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:336-376]()

## Simulation Infrastructure

The simulation infrastructure provides experiment orchestration through the `Environment` class and Gym wrapper.

```mermaid
graph TB
    subgraph "Infrastructure Components"
        Environment["Environment"]
        GymEnv["RecSimGymEnv"]
        Runner["runner_lib"]
        
        Environment --> UserModel["user_model"]
        Environment --> DocSampler["document_sampler"]
        Environment --> NumCandidates["num_candidates"]
        Environment --> SlateSize["slate_size"]
        
        GymEnv --> Environment
        GymEnv --> RewardFn["reward_function"]
        
        Runner --> TrainRunner["TrainRunner"]
        Runner --> EvalRunner["EvalRunner"]
        
        TrainRunner --> CreateAgent["create_agent_fn"]
        TrainRunner --> CreateEnv["environment"]
        EvalRunner --> CreateAgent
        EvalRunner --> CreateEnv
    end
    
    subgraph "Gym Interface"
        Reset["reset()"]
        Step["step(action)"]
        ObsSpace["observation_space"]
        ActionSpace["action_space"]
    end
    
    GymEnv --> Reset
    GymEnv --> Step
    GymEnv --> ObsSpace
    GymEnv --> ActionSpace
```

The `RecSimGymEnv` wrapper provides the standard Gym interface:
- `reset()`: Starts a new episode and returns initial observation
- `step(action)`: Executes an action and returns (observation, reward, done, info)
- Properties for `observation_space` and `action_space`

The runner library (`runner_lib`) orchestrates training and evaluation experiments, handling checkpointing, logging, and episode management.

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:737-744](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:810-896](), [recsim/colab/RecSim_Overview.ipynb:147-156]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agent_test.py](recsim/agent_test.py)
- [recsim/agents/bandits/glm_algorithms_test.py](recsim/agents/bandits/glm_algorithms_test.py)
- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)

</details>



This document provides a comprehensive guide to recommendation agents in RecSim, covering the agent architecture, base classes, and the different types of agents available. Agents are the core decision-making components that consume observations about users and documents, then generate recommendation slates.

For specific agent implementations, see [Deep Reinforcement Learning Agents](#4.1), [Bandit Algorithms](#4.2), [Simple Baseline Agents](#4.3), and [Agent Enhancement Layers](#4.4). For information about environments that agents interact with, see [Environments](#5).

## Agent Architecture Overview

RecSim agents follow a hierarchical architecture where all agents inherit from base abstract classes and implement a common interface for interacting with the simulation environment.

**Agent Architecture Hierarchy**

```mermaid
graph TD
    AbstractAgent["AbstractEpisodicRecommenderAgent"]
    AbstractMultiUser["AbstractMultiUserEpisodicRecommenderAgent"]
    
    DQNRecSim["DQNAgentRecSim"]
    FullSlateQ["FullSlateQAgent"]
    SlateDecompQ["SlateDecompQAgent"]
    
    ClusterBandit["ClusterBanditAgent"]
    UCB1["UCB1Algorithm"]
    KLUCB["KLUCBAlgorithm"]
    ThompsonSampling["ThompsonSamplingAlgorithm"]
    GLM_UCB["UCB_GLM"]
    GLM_TS["GLM_TS"]
    
    GreedyPCTR["GreedyPCTRAgent"]
    RandomAgent["RandomAgent"]
    TabularQ["TabularQAgent"]
    
    ClusterStats["ClusterClickStatsLayer"]
    AbstractBandit["AbstractClickBanditLayer"]
    
    AbstractAgent --> DQNRecSim
    AbstractAgent --> ClusterBandit
    AbstractAgent --> GreedyPCTR
    AbstractAgent --> RandomAgent
    AbstractAgent --> TabularQ
    
    AbstractMultiUser --> AbstractAgent
    
    DQNRecSim --> FullSlateQ
    DQNRecSim --> SlateDecompQ
    
    ClusterBandit --> UCB1
    ClusterBandit --> KLUCB
    ClusterBandit --> ThompsonSampling
    ClusterBandit --> GLM_UCB
    ClusterBandit --> GLM_TS
    
    ClusterStats --> AbstractBandit
    AbstractBandit --> ClusterBandit
```

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:483-515](), [recsim/agent_test.py:36-57]()

## Base Agent Classes

RecSim provides two fundamental base classes that define the agent interface:

### AbstractEpisodicRecommenderAgent

The primary base class for single-user recommendation agents. All agents must inherit from this class and implement the core agent interface.

**Required Methods:**
- `step(reward, observation)`: Processes the reward and observation, returns a recommendation slate
- `bundle_and_checkpoint(checkpoint_dir, iteration_number)`: Saves agent state for checkpointing
- `unbundle(checkpoint_dir, iteration_number, bundle_dict)`: Restores agent state from checkpoint

**Constructor Parameters:**
- `action_space`: OpenAI Gym space defining valid actions (recommendation slates)
- `observation_space`: OpenAI Gym space defining observation format (optional)

### AbstractMultiUserEpisodicRecommenderAgent

Extends the base agent class to handle multi-user environments where multiple users interact simultaneously.

**Agent Initialization Pattern**

```mermaid
graph LR
    Constructor["Agent Constructor"]
    ObsSpace["observation_space"]
    ActionSpace["action_space"]
    SlateSize["slate_size"]
    
    Constructor --> ObsSpace
    Constructor --> ActionSpace
    ActionSpace --> SlateSize
    
    ObsSpace --> Validation["Input Validation"]
    SlateSize --> Validation
    Validation --> Ready["Agent Ready"]
```

Sources: [recsim/agent_test.py:36-58](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:506-515]()

## Agent Data Flow

Agents operate within a structured data flow that defines how they receive information and generate recommendations.

**Agent Observation and Action Flow**

```mermaid
graph TD
    Environment["Environment"]
    Observation["Observation Dict"]
    UserObs["observation['user']"]
    DocObs["observation['doc']"]
    ResponseObs["observation['response']"]
    
    Agent["Agent.step()"]
    SlateGeneration["Slate Generation"]
    ActionSpace["action_space"]
    Slate["Recommendation Slate"]
    
    Environment --> Observation
    Observation --> UserObs
    Observation --> DocObs
    Observation --> ResponseObs
    
    UserObs --> Agent
    DocObs --> Agent
    ResponseObs --> Agent
    
    Agent --> SlateGeneration
    ActionSpace --> SlateGeneration
    SlateGeneration --> Slate
    Slate --> Environment
```

### Observation Structure

Agents receive observations as dictionaries with three keys:

| Key | Description | Content |
|-----|-------------|---------|
| `'user'` | User observable features | User state information visible to the agent |
| `'doc'` | Document observable features | Current corpus of recommendable documents |
| `'response'` | User response | User's reaction to the previous recommendation |

### Action Format

Agents return recommendation slates as lists of document indices. For example, `[0, 1, 2]` represents a slate containing the first three documents from the current corpus.

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:187-255](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:336-376]()

## Hierarchical Agent Layers

RecSim supports hierarchical agent architectures through agent layers that can be stacked to add functionality without modifying base agents.

**Agent Layer Architecture**

```mermaid
graph TD
    Environment["Environment"]
    LayerN["Agent Layer N"]
    LayerPreprocess["Preprocessing"]
    BaseAgent["Base Agent"]
    LayerPostprocess["Postprocessing"]
    Action["Final Action"]
    
    Environment --> LayerN
    LayerN --> LayerPreprocess
    LayerPreprocess --> BaseAgent
    BaseAgent --> LayerPostprocess
    LayerPostprocess --> Action
    Action --> Environment
    
    StatTracker["ClusterClickStatsLayer"]
    BanditLayer["AbstractClickBanditLayer"]
    GreedyBase["GreedyClusterAgent"]
    
    StatTracker --> BanditLayer
    BanditLayer --> GreedyBase
```

### Layer Functionality

Agent layers provide modular functionality through:

- **Preprocessing**: Modify observations before passing to base agents
- **Postprocessing**: Transform base agent actions into final recommendations  
- **State Management**: Maintain additional statistics or history
- **Policy Mixing**: Combine multiple base agents using bandit algorithms

Common layer patterns include:
- Feature injection layers that add computed statistics
- History tracking layers that maintain user interaction history
- Exploration layers that implement multi-armed bandit policies

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:564-593](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:603-631]()

## Agent Types Overview

RecSim provides four main categories of agents:

### Deep Reinforcement Learning Agents
Neural network-based agents that learn recommendation policies through reinforcement learning. These include DQN-based approaches with slate decomposition techniques. See [Deep Reinforcement Learning Agents](#4.1) for details.

### Bandit Algorithms  
Multi-armed bandit agents that balance exploration and exploitation for recommendation. Includes UCB, Thompson Sampling, and GLM-based approaches. See [Bandit Algorithms](#4.2) for details.

### Simple Baseline Agents
Basic agents for comparison and testing, including greedy, random, and tabular Q-learning approaches. See [Simple Baseline Agents](#4.3) for details.

### Agent Enhancement Layers
Hierarchical layers that add functionality like statistics tracking, history management, and policy mixing. See [Agent Enhancement Layers](#4.4) for details.

## Implementation Guidelines

### Creating a Custom Agent

1. **Inherit from Base Class**: Extend `AbstractEpisodicRecommenderAgent`
2. **Implement Required Methods**: Define `step()`, `bundle_and_checkpoint()`, and `unbundle()`
3. **Validate Inputs**: Check observation and action space compatibility
4. **Handle Edge Cases**: Ensure slate size doesn't exceed corpus size

**Basic Agent Template**

```python
class CustomAgent(AbstractEpisodicRecommenderAgent):
    def __init__(self, observation_space, action_space):
        # Validation logic
        super(CustomAgent, self).__init__(action_space)
    
    def step(self, reward, observation):
        # Process observation and return slate
        return recommendation_slate
```

### Agent Testing Patterns

Agents should be tested for:
- Correct slate generation within action space bounds
- Proper handling of observation formats
- Checkpointing and restoration functionality
- Multi-user environment compatibility (if applicable)

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:468-515](), [recsim/agent_test.py:81-128]()

---

# Page: Deep Reinforcement Learning Agents

# Deep Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agents/dopamine/dqn_agent.py](recsim/agents/dopamine/dqn_agent.py)
- [recsim/agents/full_slate_q_agent.py](recsim/agents/full_slate_q_agent.py)
- [recsim/agents/slate_decomp_q_agent.py](recsim/agents/slate_decomp_q_agent.py)

</details>



This page covers RecSim's deep reinforcement learning agents that use DQN (Deep Q-Network) based approaches for recommendation slate selection. These agents leverage neural networks to learn Q-values for documents or slates, enabling sophisticated recommendation strategies that can handle complex user-document interactions.

For simple baseline agents like random and greedy policies, see [Simple Baseline Agents](#4.3). For multi-armed bandit approaches, see [Bandit Algorithms](#4.2).

## Architecture Overview

RecSim's deep RL agents are built on Google's Dopamine framework and extend the base DQN implementation to handle recommendation-specific observation and action spaces. The architecture consists of three main components: a base DQN infrastructure, full slate Q-learning, and slate decomposition Q-learning approaches.

```mermaid
graph TB
    subgraph "Base DQN Infrastructure"
        DQNAgentRecSim["DQNAgentRecSim<br/>(Base Class)"]
        ObservationAdapter["ObservationAdapter<br/>(Converts Dict to Image)"]
        ResponseAdapter["ResponseAdapter<br/>(Flattens Responses)"]
        recsim_dqn_network["recsim_dqn_network<br/>(Neural Network)"]
    end
    
    subgraph "Full Slate Approaches"
        FullSlateQAgent["FullSlateQAgent<br/>(Atomic Slate Actions)"]
        all_possible_slates["_all_possible_slates<br/>(Permutation Generation)"]
        network_adapter_full["_network_adapter<br/>(Q-value per Slate)"]
    end
    
    subgraph "Slate Decomposition Approaches"
        SlateDecompQAgent["SlateDecompQAgent<br/>(Item-level Q-values)"]
        select_slate_functions["select_slate_*<br/>(topk, greedy, optimal)"]
        compute_target_functions["compute_target_*<br/>(sarsa, topk_q, optimal_q)"]
        network_adapter_decomp["_network_adapter<br/>(Q-value per Document)"]
    end
    
    subgraph "External Dependencies"
        dopamine_dqn["dopamine.agents.dqn.DQNAgent"]
        AbstractEpisodicRecommenderAgent["AbstractEpisodicRecommenderAgent"]
    end
    
    dopamine_dqn --> DQNAgentRecSim
    AbstractEpisodicRecommenderAgent --> FullSlateQAgent
    AbstractEpisodicRecommenderAgent --> SlateDecompQAgent
    
    DQNAgentRecSim --> FullSlateQAgent
    DQNAgentRecSim --> SlateDecompQAgent
    DQNAgentRecSim --> ObservationAdapter
    DQNAgentRecSim --> ResponseAdapter
    DQNAgentRecSim --> recsim_dqn_network
    
    FullSlateQAgent --> all_possible_slates
    FullSlateQAgent --> network_adapter_full
    
    SlateDecompQAgent --> select_slate_functions
    SlateDecompQAgent --> compute_target_functions
    SlateDecompQAgent --> network_adapter_decomp
    
    select_slate_functions --> select_slate_topk
    select_slate_functions --> select_slate_greedy
    select_slate_functions --> select_slate_optimal
    
    compute_target_functions --> compute_target_sarsa
    compute_target_functions --> compute_target_topk_q
    compute_target_functions --> compute_target_optimal_q
    compute_target_functions --> compute_target_greedy_q
```

Sources: [recsim/agents/dopamine/dqn_agent.py:1-200](), [recsim/agents/full_slate_q_agent.py:1-158](), [recsim/agents/slate_decomp_q_agent.py:1-798]()

## Base DQN Infrastructure

### DQNAgentRecSim

The `DQNAgentRecSim` class serves as the foundation for all deep RL agents in RecSim. It extends Dopamine's `DQNAgent` to handle RecSim's specific observation spaces that contain user states and document features.

```mermaid
graph LR
    subgraph "Input Processing"
        observation_space["observation_space<br/>(Dict with user/doc)"]
        ObservationAdapter_encode["ObservationAdapter.encode()"]
        padded_image["padded 'image'<br/>(stacked tensor)"]
    end
    
    subgraph "Neural Network"
        recsim_dqn_network_func["recsim_dqn_network(user, doc, scope)"]
        hidden_256["Dense(256, relu)"]
        hidden_32["Dense(32, relu)"]
        q_output["Dense(1) output"]
    end
    
    subgraph "Training Loop"
        wrapped_replay_buffer["wrapped_replay_buffer()"]
        optimizer_selection["optimizer selection<br/>(adam, sgd, rmsprop)"]
        DQNAgent_methods["DQNAgent methods<br/>(step, begin_episode)"]
    end
    
    observation_space --> ObservationAdapter_encode
    ObservationAdapter_encode --> padded_image
    padded_image --> recsim_dqn_network_func
    
    recsim_dqn_network_func --> hidden_256
    hidden_256 --> hidden_32
    hidden_32 --> q_output
    
    q_output --> wrapped_replay_buffer
    wrapped_replay_buffer --> optimizer_selection
    optimizer_selection --> DQNAgent_methods
```

The key innovation is the `ObservationAdapter` which converts RecSim's structured observations into "images" that Dopamine's DQN can process:

| Component | Purpose | Key Method |
|-----------|---------|------------|
| `ObservationAdapter` | Converts user/doc observations to tensor format | `encode()` |
| `ResponseAdapter` | Flattens multi-dimensional user responses | `encode()` |
| `recsim_dqn_network` | Neural network architecture for Q-value estimation | N/A |

Sources: [recsim/agents/dopamine/dqn_agent.py:150-189](), [recsim/agents/dopamine/dqn_agent.py:76-138](), [recsim/agents/dopamine/dqn_agent.py:33-74](), [recsim/agents/dopamine/dqn_agent.py:141-148]()

### Observation and Response Adapters

The adapters bridge RecSim's domain-specific data structures with Dopamine's expected tensor formats:

**ObservationAdapter** [recsim/agents/dopamine/dqn_agent.py:77-137]():
- Takes `Dict` observations with `user` and `doc` keys
- Pads observations to consistent dimensions using `_pad_with_zeros()`
- Stacks user observation as first row, document observations as subsequent rows
- Outputs tensor shape `(num_candidates + 1, max_feature_dim, stack_size)`

**ResponseAdapter** [recsim/agents/dopamine/dqn_agent.py:33-74]():
- Flattens `Tuple` of response dictionaries 
- Maintains consistent ordering via `response_names` property
- Outputs shape `(num_documents, num_response_features)`

Sources: [recsim/agents/dopamine/dqn_agent.py:77-137](), [recsim/agents/dopamine/dqn_agent.py:33-74]()

## Full Slate Q-Learning

### FullSlateQAgent

The `FullSlateQAgent` treats each possible slate (permutation of documents) as a single atomic action. This approach learns Q-values for complete slates rather than individual documents.

```mermaid
graph TB
    subgraph "Slate Generation"
        action_space["action_space.nvec"]
        itertools_permutations["itertools.permutations()"]
        all_possible_slates["_all_possible_slates<br/>(List of tuples)"]
    end
    
    subgraph "Network Architecture"
        network_adapter["_network_adapter()"]
        slate_loop["for slate in _all_possible_slates"]
        user_extraction["user = states[:, 0, :, :]"]
        doc_concatenation["docs = [states[:, i+1, :, :] for i in slate]"]
        q_value_computation["network(user, concat(docs), scope)"]
        q_values_concat["tf.concat(q_value_list, axis=1)"]
    end
    
    subgraph "Action Selection"
        q_argmax["tf.argmax(q_values, axis=1)"]
        slate_mapping["_all_possible_slates[argmax_index]"]
    end
    
    action_space --> itertools_permutations
    itertools_permutations --> all_possible_slates
    
    all_possible_slates --> network_adapter
    network_adapter --> slate_loop
    slate_loop --> user_extraction
    slate_loop --> doc_concatenation
    user_extraction --> q_value_computation
    doc_concatenation --> q_value_computation
    q_value_computation --> q_values_concat
    
    q_values_concat --> q_argmax
    q_argmax --> slate_mapping
```

Key characteristics:
- **Action Space**: Converts `MultiDiscrete` to `Discrete` with `len(_all_possible_slates)` actions
- **Scalability**: Factorial growth in action space (limited to small slate sizes)
- **Network Output**: One Q-value per possible slate permutation
- **Selection**: Direct argmax over slate Q-values

Sources: [recsim/agents/full_slate_q_agent.py:26-72](), [recsim/agents/full_slate_q_agent.py:74-87](), [recsim/agents/full_slate_q_agent.py:98-114]()

## Slate Decomposition Q-Learning

### SlateDecompQAgent

The `SlateDecompQAgent` decomposes the slate optimization problem into item-level Q-value learning combined with specialized slate selection algorithms. This approach scales better than full slate methods.

```mermaid
graph TB
    subgraph "Q-Value Learning"
        network_adapter_decomp["_network_adapter()"]
        item_loop["for i in range(num_candidates)"]
        user_doc_pairs["network(user, doc_i, scope)"]
        q_values_per_doc["q_values shape: [batch, num_candidates]"]
    end
    
    subgraph "Slate Selection Algorithms"
        select_slate_topk_func["select_slate_topk()<br/>(top-k by s*q)"]
        select_slate_greedy_func["select_slate_greedy()<br/>(adaptive greedy)"]
        select_slate_optimal_func["select_slate_optimal()<br/>(exhaustive search)"]
    end
    
    subgraph "Target Computation"
        compute_target_sarsa_func["compute_target_sarsa()<br/>(on-policy updates)"]
        compute_target_topk_q_func["compute_target_topk_q()<br/>(top-k target)"]
        compute_target_optimal_q_func["compute_target_optimal_q()<br/>(optimal target)"]
        compute_target_greedy_q_func["compute_target_greedy_q()<br/>(greedy target)"]
    end
    
    subgraph "Scoring System"
        score_documents_tf["score_documents_tf(user_obs, doc_obs)"]
        affinity_scores["unnormalized scores"]
        prob_computation["compute_probs_tf(slate, scores, no_click)"]
    end
    
    item_loop --> user_doc_pairs
    user_doc_pairs --> q_values_per_doc
    
    q_values_per_doc --> select_slate_topk_func
    q_values_per_doc --> select_slate_greedy_func
    q_values_per_doc --> select_slate_optimal_func
    
    q_values_per_doc --> compute_target_sarsa_func
    q_values_per_doc --> compute_target_topk_q_func
    q_values_per_doc --> compute_target_optimal_q_func
    q_values_per_doc --> compute_target_greedy_q_func
    
    score_documents_tf --> affinity_scores
    affinity_scores --> prob_computation
    prob_computation --> select_slate_topk_func
    prob_computation --> select_slate_greedy_func
    prob_computation --> select_slate_optimal_func
```

### Slate Selection Algorithms

The agent supports multiple slate selection strategies:

| Algorithm | Function | Complexity | Description |
|-----------|----------|------------|-------------|
| **Top-K** | `select_slate_topk` | O(n log k) | Select top-k items by `scores * q_values` |
| **Greedy** | `select_slate_greedy` | O(k²n) | Adaptive greedy maximizing expected reward |
| **Optimal** | `select_slate_optimal` | O(n!/(n-k)!) | Exhaustive search over all combinations |

### Target Computation Methods

Different target computation strategies for training:

| Method | Function | Target Type | Use Case |
|--------|----------|-------------|----------|
| **SARSA** | `compute_target_sarsa` | On-policy | Uses actual next actions taken |
| **Top-K Q** | `compute_target_topk_q` | Off-policy | Uses top-k selection for targets |
| **Optimal Q** | `compute_target_optimal_q` | Off-policy | Uses optimal slate for targets |
| **Greedy Q** | `compute_target_greedy_q` | Off-policy | Uses greedy selection for targets |

Sources: [recsim/agents/slate_decomp_q_agent.py:429-494](), [recsim/agents/slate_decomp_q_agent.py:119-176](), [recsim/agents/slate_decomp_q_agent.py:220-427]()

## Training and Loss Computation

### Training Loop for SlateDecompQAgent

The training process differs significantly from standard DQN due to the click-based reward structure:

```mermaid
graph LR
    subgraph "Reward Processing"
        replay_rewards["replay.rewards[:,:,response_index]"]
        click_indicator["click_indicator [B,S]"]
        item_reward["item_reward [B,S]"]
        clicked_reward["reward = sum(item_reward * click_indicator)"]
    end
    
    subgraph "Q-Value Extraction"
        slate_q_values["slate_q_values = batch_gather(q_values, actions)"]
        replay_click_q["replay_click_q = sum(slate_q_values * click_indicator)"]
    end
    
    subgraph "Loss Computation"
        target_computation["target = _build_target_q_op()"]
        clicked_filtering["filter only clicked examples"]
        mse_loss["loss = mean_squared_error(q_clicked, target_clicked)"]
    end
    
    replay_rewards --> click_indicator
    replay_rewards --> item_reward
    click_indicator --> clicked_reward
    item_reward --> clicked_reward
    
    slate_q_values --> replay_click_q
    click_indicator --> replay_click_q
    
    clicked_reward --> target_computation
    replay_click_q --> clicked_filtering
    target_computation --> clicked_filtering
    clicked_filtering --> mse_loss
```

Key aspects:
- **Click-based Learning**: Only updates Q-values for clicked documents
- **Multi-response Handling**: Extracts click indicators and watch time rewards separately
- **Conditional Training**: Only computes loss when at least one document was clicked

Sources: [recsim/agents/slate_decomp_q_agent.py:523-567](), [recsim/agents/slate_decomp_q_agent.py:568-586]()

## Configuration and Agent Creation

### Agent Factory Function

The `create_agent()` function [recsim/agents/slate_decomp_q_agent.py:730-798]() provides pre-configured agent variants:

| Agent Name | Selection Function | Target Function | Gamma | Description |
|------------|-------------------|-----------------|-------|-------------|
| `slate_topk_sarsa` | `select_slate_topk` | `compute_target_sarsa` | default | Top-k selection with SARSA targets |
| `slate_greedy_sarsa` | `select_slate_greedy` | `compute_target_sarsa` | default | Greedy selection with SARSA targets |
| `myopic_slate_topk_sarsa` | `select_slate_topk` | `compute_target_sarsa` | 0 | Myopic (no future reward) top-k |
| `slate_optimal_optimal_q` | `select_slate_optimal` | `compute_target_optimal_q` | default | Optimal selection and targets |

### Gin Configuration

All agents support Gin configuration for hyperparameter tuning:

```python
@gin.configurable
class SlateDecompQAgent(...)
@gin.configurable  
class ObservationAdapter(...)
```

Key configurable parameters include learning rates, network architectures, epsilon schedules, and replay buffer settings.

Sources: [recsim/agents/slate_decomp_q_agent.py:730-798](), [recsim/agents/dopamine/dqn_agent.py:76](), [recsim/agents/slate_decomp_q_agent.py:429]()

---

# Page: Bandit Algorithms

# Bandit Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agent_test.py](recsim/agent_test.py)
- [recsim/agents/bandits/algorithms_test.py](recsim/agents/bandits/algorithms_test.py)
- [recsim/agents/bandits/glm_algorithms_test.py](recsim/agents/bandits/glm_algorithms_test.py)
- [recsim/agents/cluster_bandit_agent_test.py](recsim/agents/cluster_bandit_agent_test.py)
- [recsim/agents/ucb1_agent_test.py](recsim/agents/ucb1_agent_test.py)

</details>



This document covers the multi-armed bandit algorithms available in RecSim for recommendation agents. These algorithms balance exploration and exploitation by maintaining uncertainty estimates for different arms (recommendation choices) and selecting actions based on upper confidence bounds or posterior sampling. For deep reinforcement learning approaches, see [Deep Reinforcement Learning Agents](#4.1). For simpler baseline approaches, see [Simple Baseline Agents](#4.3).

## Purpose and Scope

Bandit algorithms in RecSim implement classical multi-armed bandit solutions adapted for recommendation scenarios. They maintain statistical models of reward distributions for different choices and use principled exploration strategies. The primary implementation is `ClusterBanditAgent`, which clusters documents and applies bandit algorithms to cluster selection, then greedily selects the highest-quality documents within chosen clusters.

## Core Algorithm Classes

RecSim provides two categories of bandit algorithms: classical algorithms for Bernoulli rewards and generalized linear model (GLM) algorithms for contextual bandits.

### Classical Bandit Algorithms

**Classical Bandit Algorithm Architecture**
```mermaid
graph TB
    subgraph "recsim/agents/bandits/algorithms.py"
        BaseAlg["Base Algorithm Interface"]
        UCB1["UCB1"]
        KLUCB["KLUCB"] 
        ThompsonSampling["ThompsonSampling"]
    end
    
    subgraph "Algorithm Methods"
        GetScore["get_score(time)"]
        GetArm["get_arm(time)"]
        Update["update(arm, reward)"]
        SetState["set_state(pulls, rewards)"]
    end
    
    BaseAlg --> UCB1
    BaseAlg --> KLUCB
    BaseAlg --> ThompsonSampling
    
    UCB1 --> GetScore
    UCB1 --> GetArm
    UCB1 --> Update
    UCB1 --> SetState
    
    KLUCB --> GetScore
    KLUCB --> GetArm
    KLUCB --> Update
    KLUCB --> SetState
    
    ThompsonSampling --> GetScore
    ThompsonSampling --> GetArm
    ThompsonSampling --> Update
    ThompsonSampling --> SetState
```

Sources: [recsim/agents/bandits/algorithms_test.py:23-95]()

| Algorithm | Description | Key Method |
|-----------|-------------|------------|
| `UCB1` | Upper Confidence Bound with confidence radius √(2ln(t)/n) | `get_score()` computes UCB values |
| `KLUCB` | KL-divergence based UCB using Bernoulli KL-divergence | `get_score()` solves KL-UCB optimization |
| `ThompsonSampling` | Bayesian sampling from Beta posterior distributions | `get_score()` samples from Beta distributions |

The algorithms maintain two arrays: `pulls` (number of times each arm was selected) and `reward` (cumulative rewards per arm). During the initial exploration phase, unplayed arms are prioritized.

### GLM-Based Algorithms

**GLM Bandit Algorithm Architecture**
```mermaid
graph TB
    subgraph "recsim/agents/bandits/glm_algorithms.py"
        UCBGLM["UCB_GLM"]
        GLMTS["GLM_TS"]
    end
    
    subgraph "GLM Algorithm Methods"
        GetArmMatrix["get_arm_matrix(arms)"]
        SolveLogistic["solve_logistic_bandit()"]
        GetArmGLM["get_arm(arms)"]
        UpdateGLM["update(reward, arm_context)"]
    end
    
    subgraph "Internal State"
        Arms["_arms: List[np.array]"]
        Rewards["_rewards: List[float]"]
        Dimension["_dim: int"]
        Horizon["_horizon: int"]
    end
    
    UCBGLM --> GetArmMatrix
    UCBGLM --> SolveLogistic
    UCBGLM --> GetArmGLM
    UCBGLM --> UpdateGLM
    
    GLMTS --> GetArmMatrix
    GLMTS --> SolveLogistic
    GLMTS --> GetArmGLM
    GLMTS --> UpdateGLM
    
    UCBGLM --> Arms
    UCBGLM --> Rewards
    UCBGLM --> Dimension
    UCBGLM --> Horizon
    
    GLMTS --> Arms
    GLMTS --> Rewards
    GLMTS --> Dimension
```

Sources: [recsim/agents/bandits/glm_algorithms_test.py:24-94]()

| Algorithm | Description | Context Usage |
|-----------|-------------|---------------|
| `UCB_GLM` | Contextual UCB for logistic bandits with confidence ellipsoids | Uses arm feature vectors as context |
| `GLM_TS` | Thompson Sampling for GLM with Laplace approximation | Samples from approximate posterior |

GLM algorithms maintain arm contexts and rewards, solve logistic regression problems, and compute confidence intervals or sample from posteriors based on feature representations.

## ClusterBanditAgent Implementation

The `ClusterBanditAgent` is the main interface that integrates bandit algorithms with RecSim's recommendation framework.

**ClusterBanditAgent Architecture**
```mermaid
graph TB
    subgraph "ClusterBanditAgent Flow"
        CBAgent["ClusterBanditAgent"]
        ObsSpace["observation_space"]
        ActionSpace["action_space"]
        
        subgraph "Document Processing"
            ExtractFeatures["extract_features()"]
            ClusterDocs["cluster_documents()"]
            SelectClusters["select_clusters_with_bandit()"]
        end
        
        subgraph "Bandit Integration"
            BanditAlgs["Per-cluster bandit algorithms"]
            UpdateStats["update_statistics()"]
            GetReward["extract_reward()"]
        end
        
        subgraph "Slate Generation"
            SortByQuality["sort_documents_by_quality()"]
            BuildSlate["build_final_slate()"]
        end
    end
    
    CBAgent --> ObsSpace
    CBAgent --> ActionSpace
    CBAgent --> ExtractFeatures
    
    ExtractFeatures --> ClusterDocs
    ClusterDocs --> SelectClusters
    SelectClusters --> BanditAlgs
    
    BanditAlgs --> UpdateStats
    UpdateStats --> GetReward
    
    SelectClusters --> SortByQuality
    SortByQuality --> BuildSlate
    
    BuildSlate --> CBAgent
```

Sources: [recsim/agents/cluster_bandit_agent_test.py:25-124]()

The `ClusterBanditAgent` operates in these phases:

1. **Document Clustering**: Groups candidate documents by `cluster_id` field
2. **Cluster Selection**: Uses bandit algorithms to select which clusters to explore
3. **Document Selection**: Greedily selects highest-quality documents within chosen clusters
4. **Statistics Update**: Updates bandit algorithm state based on user responses

### Observation Space Requirements

The agent expects observations with this structure:

```python
observation_space = spaces.Dict({
    'user': {
        'sufficient_statistics': {
            'impression_count': spaces.Box([0]*num_clusters, [inf]*num_clusters),
            'click_count': spaces.Box([0]*num_clusters, [inf]*num_clusters)
        }
    },
    'doc': {doc_id: {'cluster_id': spaces.Discrete(num_clusters)}},
    'response': [{'cluster_id': spaces.Discrete(num_clusters), 
                  'click': spaces.Discrete(2)}]
})
```

Sources: [recsim/agents/cluster_bandit_agent_test.py:27-49]()

## Integration with Enhancement Layers

Bandit agents work with enhancement layers that provide additional functionality:

**Agent Enhancement Integration**
```mermaid
graph LR
    subgraph "Enhancement Layers"
        ClusterStats["ClusterClickStatsLayer"]
        HistoryLayer["FixedLengthHistoryLayer"]
    end
    
    subgraph "Base Agent"
        ClusterBandit["ClusterBanditAgent"]
        BanditAlgorithms["Bandit Algorithms"]
    end
    
    subgraph "Environment Integration"
        IEEnv["Interest Exploration Environment"]
        Observations["User/Document Observations"]
        Rewards["Click Rewards"]
    end
    
    ClusterStats --> ClusterBandit
    HistoryLayer --> ClusterBandit
    ClusterBandit --> BanditAlgorithms
    
    IEEnv --> Observations
    Observations --> ClusterStats
    ClusterStats --> ClusterBandit
    ClusterBandit --> Rewards
    Rewards --> IEEnv
```

Sources: [recsim/agents/ucb1_agent_test.py:27-99]()

The `ClusterClickStatsLayer` automatically maintains sufficient statistics (impression and click counts per cluster) that the `ClusterBanditAgent` requires. This layer transforms raw environment observations into the statistical format expected by bandit algorithms.

## Algorithm Selection and Configuration

Different bandit algorithms can be plugged into `ClusterBanditAgent` based on the exploration strategy needed:

| Scenario | Recommended Algorithm | Reason |
|----------|----------------------|---------|
| Fast convergence needed | `UCB1` | Simple, well-understood confidence bounds |
| Tight confidence bounds | `KLUCB` | Optimal for Bernoulli rewards |
| Bayesian approach | `ThompsonSampling` | Natural uncertainty quantification |
| Rich context features | `UCB_GLM` or `GLM_TS` | Leverages document/user features |

The algorithms share a common interface making them interchangeable within the `ClusterBanditAgent` framework.

Sources: [recsim/agents/bandits/algorithms_test.py:1-96](), [recsim/agents/bandits/glm_algorithms_test.py:1-95](), [recsim/agents/cluster_bandit_agent_test.py:1-128](), [recsim/agents/ucb1_agent_test.py:1-103]()

---

# Page: Simple Baseline Agents

# Simple Baseline Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agents/greedy_pctr_agent_test.py](recsim/agents/greedy_pctr_agent_test.py)
- [recsim/agents/random_agent_test.py](recsim/agents/random_agent_test.py)
- [recsim/agents/tabular_q_agent_test.py](recsim/agents/tabular_q_agent_test.py)

</details>



This document covers the simple baseline recommendation agents provided by RecSim for comparison, testing, and benchmarking purposes. These agents implement straightforward recommendation strategies that serve as baselines against more sophisticated algorithms.

For information about more advanced agents, see [Deep Reinforcement Learning Agents](#4.1) and [Bandit Algorithms](#4.2). For details on agent enhancement layers that can be applied to these baseline agents, see [Agent Enhancement Layers](#4.4).

## Purpose and Scope

Simple baseline agents in RecSim provide fundamental recommendation strategies that are easy to understand, implement, and use as comparison baselines. These agents include random selection, greedy optimization based on predicted metrics, and basic reinforcement learning through tabular Q-learning. They serve as starting points for development and provide performance baselines for evaluating more complex algorithms.

## Agent Architecture Overview

The simple baseline agents inherit from RecSim's abstract agent interfaces and implement minimal recommendation logic. Each agent follows the standard RecSim agent pattern of receiving observations and returning document slates.

```mermaid
graph TD
    AbstractAgent["AbstractEpisodicRecommenderAgent"]
    
    subgraph "Simple Baseline Agents"
        RandomAgent["RandomAgent"]
        GreedyPCTRAgent["GreedyPCTRAgent"] 
        TabularQAgent["TabularQAgent"]
    end
    
    subgraph "Core Methods"
        StepMethod["step()"]
        BundleMethod["bundle_and_checkpoint()"]
        UnbundleMethod["unbundle()"]
    end
    
    AbstractAgent --> RandomAgent
    AbstractAgent --> GreedyPCTRAgent
    AbstractAgent --> TabularQAgent
    
    RandomAgent --> StepMethod
    GreedyPCTRAgent --> StepMethod
    TabularQAgent --> StepMethod
    
    RandomAgent --> BundleMethod
    GreedyPCTRAgent --> BundleMethod
    TabularQAgent --> BundleMethod
    
    RandomAgent --> UnbundleMethod
    GreedyPCTRAgent --> UnbundleMethod
    TabularQAgent --> UnbundleMethod
```

**Sources**: [recsim/agents/random_agent_test.py:58-59](), [recsim/agents/greedy_pctr_agent_test.py:56-57](), [recsim/agents/tabular_q_agent_test.py:43-49]()

## RandomAgent

The `RandomAgent` implements the simplest possible recommendation strategy by randomly selecting documents from the candidate set. This agent serves as a basic baseline and is useful for testing environment dynamics without any recommendation logic bias.

### Key Features

| Feature | Description |
|---------|-------------|
| **Selection Strategy** | Uniform random selection from candidate documents |
| **Reproducibility** | Configurable random seed for deterministic behavior |
| **No Learning** | Stateless agent that doesn't adapt to user feedback |
| **Simplicity** | Minimal implementation with no hyperparameters |

### Implementation Details

The `RandomAgent` creates slates by randomly sampling from the available candidate documents without replacement. The agent maintains no internal state between steps and ignores all user feedback and observations.

```mermaid
graph LR
    CandidateDocs["candidate_documents"]
    RandomSampling["np.random.choice()"]
    SlateGeneration["slate_generation"]
    OutputSlate["output_slate"]
    
    CandidateDocs --> RandomSampling
    RandomSampling --> SlateGeneration
    SlateGeneration --> OutputSlate
    
    RandomSeed["random_seed"] --> RandomSampling
```

**Sources**: [recsim/agents/random_agent_test.py:59](), [recsim/agents/random_agent_test.py:86-87]()

## GreedyPCTRAgent

The `GreedyPCTRAgent` implements a greedy recommendation strategy that selects documents with the highest predicted click-through rates (PCTR). This agent uses a user model to score documents and greedily selects the top-scoring items.

### Key Features

| Feature | Description |
|---------|-------------|
| **Scoring Strategy** | Uses user state to score each candidate document |
| **Selection Method** | Greedy selection of highest-scoring documents |
| **User Model Integration** | Leverages `avg_user_state` for document scoring |
| **Deterministic** | Given the same state, always produces the same recommendations |

### Document Scoring and Selection

The agent implements a `findBestDocuments` method that sorts documents by their scores and selects the top documents for the slate. The scoring is performed using the user model's ability to predict user preferences.

```mermaid
graph TD
    UserState["user_model.avg_user_state"]
    CandidateDocs["candidate_documents"]
    
    subgraph "Scoring Process"
        ScoreComputation["score_document()"]
        ScoreList["document_scores[]"]
    end
    
    subgraph "Selection Process"
        FindBest["findBestDocuments()"]
        SortScores["np.argsort()"]
        TopDocuments["top_documents"]
    end
    
    UserState --> ScoreComputation
    CandidateDocs --> ScoreComputation
    ScoreComputation --> ScoreList
    
    ScoreList --> FindBest
    FindBest --> SortScores  
    SortScores --> TopDocuments
```

**Sources**: [recsim/agents/greedy_pctr_agent_test.py:29-34](), [recsim/agents/greedy_pctr_agent_test.py:62-67]()

## TabularQAgent

The `TabularQAgent` implements tabular Q-learning for recommendation, maintaining a table of Q-values for state-action pairs. This agent learns from user feedback to improve recommendation quality over time.

### Key Features

| Feature | Description |
|---------|-------------|
| **Learning Algorithm** | Tabular Q-learning with configurable learning rate |
| **Exploration Policies** | Multiple policies including epsilon-greedy and min-count |
| **State Discretization** | Converts continuous observations to discrete states |
| **Slate Enumeration** | Supports both ordinal and non-ordinal slate generation |

### Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `learning_rate` | float | Q-learning update rate |
| `gamma` | float | Discount factor for future rewards |
| `exploration_policy` | string | Policy for exploration ('epsilon_greedy', 'min_count') |
| `ordinal_slates` | boolean | Whether slate ordering matters |

### Q-Learning Implementation

The agent maintains internal data structures for Q-values and state-action counts, updating them based on observed rewards. The discretization process converts continuous observations into discrete states suitable for tabular learning.

```mermaid
graph TD
    subgraph "State Processing"
        Observation["observation"]
        Discretization["_discretize_gym_leaf()"]
        DiscreteState["discrete_state"]
    end
    
    subgraph "Action Selection"
        SlateEnumeration["_enumerate_slates()"]
        QValueLookup["_q_value_table"]
        ExplorationPolicy["exploration_policy"]
        ActionSelection["selected_action"]
    end
    
    subgraph "Learning Update"
        PreviousState["_previous_state_action_index"]
        RewardObservation["reward"]
        QValueUpdate["Q-value update"]
        CountUpdate["_state_action_counts"]
    end
    
    Observation --> Discretization
    Discretization --> DiscreteState
    
    DiscreteState --> SlateEnumeration
    SlateEnumeration --> QValueLookup
    QValueLookup --> ExplorationPolicy
    ExplorationPolicy --> ActionSelection
    
    PreviousState --> QValueUpdate
    RewardObservation --> QValueUpdate
    QValueUpdate --> QValueLookup
    QValueUpdate --> CountUpdate
```

**Sources**: [recsim/agents/tabular_q_agent_test.py:43-49](), [recsim/agents/tabular_q_agent_test.py:96-149](), [recsim/agents/tabular_q_agent_test.py:151-167]()

## Common Interface and Usage Patterns

All simple baseline agents implement the standard RecSim agent interface, providing consistent methods for interaction and state management.

### Standard Agent Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `step(reward, observation)` | Generate recommendation slate | Core recommendation logic |
| `bundle_and_checkpoint(checkpoint_dir, iteration_number)` | Save agent state | Serialization for checkpointing |
| `unbundle(checkpoint_dir, iteration_number, bundle_dict)` | Restore agent state | Deserialization from checkpoint |

### Initialization Patterns

Simple baseline agents typically require minimal configuration compared to more complex agents:

```mermaid
graph LR
    subgraph "Agent Initialization"
        ActionSpace["action_space"]
        AgentConfig["agent_config"]
        
        subgraph "Agent-Specific Parameters"
            RandomSeed["random_seed (RandomAgent)"]
            UserModel["avg_user_state (GreedyPCTRAgent)"]
            LearningParams["learning_rate, gamma (TabularQAgent)"]
        end
        
        AgentConstructor["Agent Constructor"]
        AgentInstance["agent_instance"]
    end
    
    ActionSpace --> AgentConstructor
    AgentConfig --> AgentConstructor
    RandomSeed --> AgentConstructor
    UserModel --> AgentConstructor
    LearningParams --> AgentConstructor
    
    AgentConstructor --> AgentInstance
```

**Sources**: [recsim/agents/random_agent_test.py:59](), [recsim/agents/greedy_pctr_agent_test.py:56-57](), [recsim/agents/tabular_q_agent_test.py:43-49]()

## Testing and Validation

Each simple baseline agent includes comprehensive test coverage that validates core functionality, state management, and integration with RecSim environments.

### Test Coverage Areas

| Test Category | Validation Focus |
|---------------|------------------|
| **Basic Functionality** | Correct slate generation and format |
| **State Management** | Bundle/unbundle operations for checkpointing |
| **Parameter Validation** | Proper handling of configuration parameters |
| **Integration Testing** | Compatibility with RecSim environments |

### Environment Integration

The agents are tested with both Interest Exploration and Interest Evolution environments, demonstrating their compatibility with different simulation scenarios:

```mermaid
graph TD
    subgraph "Test Environments"
        IEEnvironment["Interest Exploration Environment"]
        IEvEnvironment["Interest Evolution Environment"] 
        TestEnvironment["Test Environment"]
    end
    
    subgraph "Agent Testing"
        RandomAgentTest["RandomAgentTest"]
        GreedyAgentTest["GreedyPCTRAgentTest"]
        TabularAgentTest["TabularQAgentTest"]
    end
    
    subgraph "Validation Areas"
        SlateValidation["slate_indices_and_length"]
        StateManagement["bundle_and_unbundle"]
        LearningValidation["value_estimation"]
    end
    
    IEEnvironment --> RandomAgentTest
    IEvEnvironment --> RandomAgentTest
    IEEnvironment --> GreedyAgentTest
    TestEnvironment --> TabularAgentTest
    
    RandomAgentTest --> SlateValidation
    RandomAgentTest --> StateManagement
    GreedyAgentTest --> SlateValidation
    GreedyAgentTest --> StateManagement
    TabularAgentTest --> LearningValidation
    TabularAgentTest --> StateManagement
```

**Sources**: [recsim/agents/random_agent_test.py:43-64](), [recsim/agents/greedy_pctr_agent_test.py:36-67](), [recsim/agents/tabular_q_agent_test.py:52-68]()

---

# Page: Agent Enhancement Layers

# Agent Enhancement Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agents/layers/cluster_click_statistics_test.py](recsim/agents/layers/cluster_click_statistics_test.py)
- [recsim/agents/layers/fixed_length_history_test.py](recsim/agents/layers/fixed_length_history_test.py)

</details>



This document covers RecSim's agent enhancement layers, which provide a hierarchical architecture for augmenting recommendation agents with additional functionality. Enhancement layers wrap base agents and modify their observation spaces or internal state tracking without changing the core recommendation logic.

For information about the base agent implementations, see [Deep Reinforcement Learning Agents](#4.1), [Bandit Algorithms](#4.2), and [Simple Baseline Agents](#4.3).

## Architecture Overview

Agent enhancement layers implement a decorator pattern that allows modular composition of agent functionality. Each layer wraps a base agent and augments it with specific capabilities like statistics tracking, history management, or observation transformation.

```mermaid
graph TD
    subgraph "Enhancement Layer Architecture"
        Environment["Environment"]
        
        subgraph "Layered Agent Stack"
            Layer1["ClusterClickStatsLayer"]
            Layer2["FixedLengthHistoryLayer"] 
            BaseAgent["ClusterBanditAgent"]
        end
        
        ObsSpace["Original Observation Space"]
        AugmentedSpace["Augmented Observation Space"]
    end
    
    Environment --> Layer1
    Layer1 --> Layer2
    Layer2 --> BaseAgent
    
    ObsSpace --> Layer1
    Layer1 --> AugmentedSpace
    Layer2 --> AugmentedSpace
```

**Layered Agent Architecture**: Enhancement layers wrap base agents in a chain, with each layer augmenting the observation space and adding specific functionality.

Sources: [recsim/agents/layers/cluster_click_statistics_test.py:54-60](), [recsim/agents/layers/fixed_length_history_test.py:41-51]()

## Design Patterns

Enhancement layers follow consistent design patterns for integration with the RecSim framework:

### Observation Space Augmentation

All enhancement layers modify the observation space by wrapping the original user observation in a structured format:

```mermaid
graph LR
    subgraph "Original Observation"
        OrigUser["user: Discrete(2)"]
        OrigResponse["response: spaces"]
        OrigDoc["doc: spaces"]
    end
    
    subgraph "Augmented Observation"
        AugUser["user: Dict"]
        RawObs["raw_observation"]
        SuffStats["sufficient_statistics"]
        AugResponse["response: spaces"]
        AugDoc["doc: spaces"]
    end
    
    OrigUser --> AugUser
    OrigUser --> RawObs
    AugUser --> SuffStats
    OrigResponse --> AugResponse
    OrigDoc --> AugDoc
```

**Observation Augmentation Pattern**: Layers wrap the user observation in a dictionary containing the original observation and layer-specific statistics.

Sources: [recsim/agents/layers/cluster_click_statistics_test.py:74-100](), [recsim/agents/layers/fixed_length_history_test.py:67-83]()

### Layer Construction Pattern

Each enhancement layer accepts a base agent class and wraps it during initialization:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `base_agent` | Wrapped agent instance | Passed to layer constructor |
| `observation_space` | Original observation space | Modified and passed to base agent |
| `action_space` | Action space | Passed through unchanged |
| `**kwargs` | Additional parameters | Forwarded to base agent |

Sources: [recsim/agents/layers/cluster_click_statistics_test.py:56-72](), [recsim/agents/layers/fixed_length_history_test.py:43-66]()

## Cluster Click Statistics Layer

The `ClusterClickStatsLayer` tracks click-through rates and impression counts for different content clusters, enabling cluster-based bandit algorithms to make informed decisions.

### Functionality

The layer maintains running statistics for each cluster:

```mermaid
graph TD
    subgraph "Click Statistics Tracking"
        Response["Response Observation"]
        ClickExtract["Extract click & cluster_id"]
        
        subgraph "Statistics Storage"
            ImpCount["impression_count[cluster]"]
            ClickCount["click_count[cluster]"] 
        end
        
        ObsAug["Augmented Observation"]
    end
    
    Response --> ClickExtract
    ClickExtract --> ImpCount
    ClickExtract --> ClickCount
    ImpCount --> ObsAug
    ClickCount --> ObsAug
```

**Click Statistics Flow**: The layer processes response observations to extract click events and cluster assignments, maintaining running counts.

### Statistics Structure

The layer augments observations with cluster-level statistics:

| Statistic | Type | Shape | Description |
|-----------|------|-------|-------------|
| `impression_count` | `Box(float32)` | `(num_clusters,)` | Total impressions per cluster |
| `click_count` | `Box(float32)` | `(num_clusters,)` | Total clicks per cluster |

### Update Process

The layer's `_update()` method processes each response tuple to extract cluster information:

1. Iterates through slate responses
2. Extracts `click` and `cluster_id` from each response
3. Increments appropriate counters
4. Handles `None` responses gracefully

Sources: [recsim/agents/layers/cluster_click_statistics_test.py:102-127]()

## Fixed Length History Layer

The `FixedLengthHistoryLayer` maintains a sliding window of recent observations, enabling agents to consider temporal patterns in user behavior.

### Configuration

The layer provides flexible configuration for what observation components to track:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `history_length` | `int` | Required | Number of historical observations to maintain |
| `remember_user` | `bool` | `False` | Whether to track user state history |
| `remember_response` | `bool` | `False` | Whether to track response history |
| `remember_doc` | `bool` | `False` | Whether to track document history |

### History Management

```mermaid
graph LR
    subgraph "History Buffer Management"
        NewObs["New Observation"]
        Buffer["History Buffer"]
        
        subgraph "Buffer Contents"
            Slot1["[t-2]"]
            Slot2["[t-1]"] 
            Slot3["[t]"]
        end
        
        SuffStats["sufficient_statistics"]
    end
    
    NewObs --> Buffer
    Buffer --> Slot1
    Buffer --> Slot2  
    Buffer --> Slot3
    Slot1 --> SuffStats
    Slot2 --> SuffStats
    Slot3 --> SuffStats
```

**History Buffer Management**: The layer maintains a fixed-size circular buffer of observations, exposing them as sufficient statistics.

### Observation Structure

The layer creates a sufficient statistics space containing historical observations:

- Each history slot contains a complete observation matching the original observation space
- Unused slots are filled with `None` values
- The buffer is exposed as a tuple of length `history_length`

Sources: [recsim/agents/layers/fixed_length_history_test.py:53-83](), [recsim/agents/layers/fixed_length_history_test.py:85-92]()

## Integration with Base Agents

Enhancement layers are designed to work seamlessly with RecSim's agent hierarchy, particularly with cluster-based bandit agents:

### Typical Usage Pattern

```mermaid
graph TD
    subgraph "Agent Construction Chain"
        Config["gin.configurable parameters"]
        
        subgraph "Layer Stack"
            ClickStats["ClusterClickStatsLayer"]
            History["FixedLengthHistoryLayer"]
            BaseAgent["ClusterBanditAgent"]
        end
        
        FinalAgent["Enhanced Agent Instance"]
    end
    
    Config --> ClickStats
    ClickStats --> History
    History --> BaseAgent
    BaseAgent --> FinalAgent
```

**Enhancement Chain**: Multiple layers can be stacked to combine different enhancements, with each layer wrapping the next in the chain.

### Observation Space Compatibility

Layers ensure that augmented observation spaces remain compatible with base agents by:

1. Preserving original `doc` and `response` observation spaces unchanged
2. Wrapping only the `user` observation in the enhancement structure
3. Providing the original observation as `raw_observation` for backward compatibility

Sources: [recsim/agents/layers/cluster_click_statistics_test.py:74-77](), [recsim/agents/layers/fixed_length_history_test.py:68-71]()

## Implementation Details

### Base Class Structure

Enhancement layers implement common interfaces for observation processing:

| Method | Purpose | Responsibility |
|--------|---------|----------------|
| `_update(observation)` | Process new observation | Extract relevant information and update internal state |
| `_create_observation()` | Generate augmented observation | Combine original observation with layer statistics |

### Error Handling

Layers handle edge cases gracefully:

- **None Responses**: Click statistics layer skips processing when response is `None`
- **Initialization**: History layer properly initializes empty buffer slots
- **Space Validation**: Both layers validate observation space compatibility during construction

Sources: [recsim/agents/layers/cluster_click_statistics_test.py:103-104](), [recsim/agents/layers/fixed_length_history_test.py:87-92]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)
- [recsim/simulator/environment_test.py](recsim/simulator/environment_test.py)

</details>



This page covers RecSim environments that simulate user behavior and document interactions. Environments coordinate the simulation loop between recommender agents, user models, and document corpora. For information about specific agent implementations that interact with these environments, see [Agents](#4). For details about experiment orchestration and configuration, see [Experiment Infrastructure](#7).

## Architecture Overview

RecSim environments implement a dynamic Bayesian network where agents make recommendations, users respond, and state evolves over time. The environment coordinates multiple components to simulate realistic recommendation scenarios.

### Environment Component Architecture

```mermaid
graph TB
    subgraph "Environment Coordination"
        Env["environment.Environment"]
        MultiEnv["environment.MultiUserEnvironment"]
    end
    
    subgraph "User Modeling"
        UserModel["user.AbstractUserModel"]
        UserState["user.AbstractUserState"] 
        UserSampler["user.AbstractUserSampler"]
        Response["user.AbstractResponse"]
    end
    
    subgraph "Document Modeling"
        Doc["document.AbstractDocument"]
        DocSampler["document.AbstractDocumentSampler"]
    end
    
    subgraph "Choice Modeling"
        ChoiceModel["choice_model.AbstractChoiceModel"]
        MultinomialLogit["choice_model.MultinomialLogitChoiceModel"]
    end
    
    subgraph "Concrete Environments"
        IE["environments.interest_exploration"]
        IEv["environments.interest_evolution"]
    end
    
    Env --> UserModel
    Env --> DocSampler
    MultiEnv --> UserModel
    
    UserModel --> UserState
    UserModel --> UserSampler  
    UserModel --> Response
    UserModel --> ChoiceModel
    
    ChoiceModel --> MultinomialLogit
    
    DocSampler --> Doc
    
    IE --> Env
    IEv --> Env
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:31-54](), [recsim/simulator/environment_test.py:20-37]()

### Simulation Flow

The environment implements a step-based simulation where agents observe state, make recommendations, and receive feedback:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant UserModel
    participant DocSampler
    participant ChoiceModel
    
    Agent->>Environment: reset()
    Environment->>UserModel: reset_user()
    Environment->>DocSampler: sample_documents()
    Environment-->>Agent: observation
    
    loop Simulation Steps
        Agent->>Environment: step(slate)
        Environment->>UserModel: simulate_response(slate)
        UserModel->>ChoiceModel: choose_item()
        ChoiceModel-->>UserModel: selected_item
        UserModel-->>Environment: responses
        Environment->>UserModel: update_state(slate, responses)
        Environment->>DocSampler: sample_documents()
        Environment-->>Agent: observation, reward, done
    end
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:46-53](), [recsim/colab/RecSim_Overview.ipynb:50-58]()

## Core Components

### User Models

User models simulate user behavior through state evolution, choice modeling, and response generation. The base class `user.AbstractUserModel` requires implementing three key methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `simulate_response()` | Generate user responses to recommended slate | List of `AbstractResponse` objects |
| `update_state()` | Evolve user state based on recommendations and responses | None (modifies state in-place) |
| `is_terminal()` | Determine if simulation should end | Boolean |

User state is represented by `user.AbstractUserState` subclasses that maintain:
- Dynamic state variables (e.g., satisfaction, interests)
- Static user parameters (e.g., behavioral tendencies)
- Observable features exposed to agents via `create_observation()`

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:537-544](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:310-317]()

### Document Models

Document models represent the content corpus through two abstractions:

**Documents** (`document.AbstractDocument`) contain:
- Observable features exposed to agents via `create_observation()`
- Latent features that affect user behavior but are hidden from agents
- Unique document IDs for tracking

**Document Samplers** (`document.AbstractDocumentSampler`) generate document corpora:
- `sample_document()` method returns new document instances
- Can implement static or dynamic document generation strategies
- Control document feature distributions

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:140-144](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:181-182]()

### Choice Models

Choice models determine how users select items from recommendation slates. The base class `choice_model.AbstractChoiceModel` provides:

- `score_documents()` - Compute selection scores for each document  
- `choose_item()` - Sample user's choice based on scores

Common implementations include:
- `MultinomialLogitChoiceModel` - Logistic choice with configurable features
- `ExponentialCascadeChoiceModel` - Position-dependent examination model
- `ProportionalCascadeChoiceModel` - Linear position effects

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:576](), [recsim/choice_model/__init__.py]()

## Environment Types

### Single-User Environment

The `environment.Environment` class simulates individual user sessions:

```python
environment.Environment(
    user_model,           # AbstractUserModel instance
    document_sampler,     # AbstractDocumentSampler instance  
    num_candidates,       # Number of documents in corpus
    slate_size,          # Number of items in recommendation slate
    resample_documents=True  # Whether to resample corpus each step
)
```

The environment maintains document corpora and coordinates the simulation loop between user models and agents.

Sources: [recsim/simulator/environment_test.py:35-37](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:739-744]()

### Multi-User Environment

The `environment.MultiUserEnvironment` class enables simultaneous simulation of multiple users:

- Takes list of user models instead of single user model
- Agent provides list of slates (one per user)
- Returns list of observations and responses
- Useful for modeling diverse user populations

Sources: [recsim/simulator/environment_test.py:76-77](), [recsim/simulator/environment_test.py:95-96]()

## Available Environments

RecSim includes two main simulation environments:

| Environment | Purpose | Key Features |
|-------------|---------|--------------|
| **Interest Exploration** | User discovery of new content topics | Clustered bandit structure, topic-based preferences |
| **Interest Evolution** | Dynamic user preference changes | Video content, temporal interest evolution |

Both environments provide `create_environment(config)` functions for easy instantiation with configuration dictionaries.

For detailed information about each environment:
- Interest Exploration: See [Interest Exploration Environment](#5.1)
- Interest Evolution: See [Interest Evolution Environment](#5.2)  
- Creating custom environments: See [Custom Environment Development](#5.3)

Sources: [recsim/colab/RecSim_Overview.ipynb:117-119](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:127-128]()

## Integration with OpenAI Gym

Environments integrate with standard reinforcement learning frameworks through the `recsim_gym.RecSimGymEnv` wrapper:

```python
gym_env = recsim_gym.RecSimGymEnv(environment, reward_function)
```

This provides the standard Gym interface (`reset()`, `step()`, `observation_space`, `action_space`) while supporting RecSim's slate-based recommendation paradigm.

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:810](), [recsim/simulator/recsim_gym.py]()

---

# Page: Interest Exploration Environment

# Interest Exploration Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agents/cluster_bandit_agent_test.py](recsim/agents/cluster_bandit_agent_test.py)
- [recsim/environments/interest_exploration_test.py](recsim/environments/interest_exploration_test.py)

</details>



## Purpose and Scope

The Interest Exploration Environment is one of RecSim's core simulation environments designed to model scenarios where users discover and explore new content across different topics or clusters. This environment simulates user behavior when presented with diverse content recommendations, allowing researchers to study exploration-exploitation tradeoffs in recommendation systems.

For information about environments that model changing user preferences over time, see [Interest Evolution Environment](#5.2). For guidance on creating custom environments, see [Custom Environment Development](#5.3).

## Overview

The Interest Exploration Environment (`interest_exploration` module) provides a simulation where users can discover content from different topic clusters. The environment is particularly useful for studying how recommendation algorithms balance showing users familiar content versus introducing them to new topics they might find interesting.

The environment implements the standard RecSim simulation loop with specialized user and document models that capture topic-based content exploration scenarios.

## Architecture and Components

```mermaid
graph TB
    subgraph "Interest Exploration Environment"
        IEEnv["create_environment()"]
        IEConfig["Environment Configuration"]
    end
    
    subgraph "User Modeling"
        IEUserModel["IE User Model"]
        UserState["User State"]
        SufficientStats["Sufficient Statistics"]
    end
    
    subgraph "Document Modeling"  
        IEDocSampler["IETopicDocumentSampler"]
        Documents["Topic Documents"]
        ClusterID["cluster_id"]
    end
    
    subgraph "Observation Space"
        UserObs["user observation"]
        DocObs["doc observation"] 
        ResponseObs["response observation"]
    end
    
    subgraph "Configuration Parameters"
        NumCandidates["num_candidates"]
        SlateSize["slate_size"] 
        ResampleDocs["resample_documents"]
        Seed["seed"]
    end
    
    IEConfig --> IEEnv
    IEConfig --> NumCandidates
    IEConfig --> SlateSize
    IEConfig --> ResampleDocs
    IEConfig --> Seed
    
    IEEnv --> IEUserModel
    IEEnv --> IEDocSampler
    
    IEUserModel --> UserState
    IEUserModel --> SufficientStats
    
    IEDocSampler --> Documents
    Documents --> ClusterID
    
    IEEnv --> UserObs
    IEEnv --> DocObs
    IEEnv --> ResponseObs
    
    UserState --> UserObs
    Documents --> DocObs
    UserObs --> ResponseObs
    DocObs --> ResponseObs
```

**Interest Exploration Environment Architecture**

Sources: [recsim/environments/interest_exploration_test.py:26-53]()

## Environment Configuration

The Interest Exploration Environment is configured through a dictionary with the following key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_candidates` | int | Number of candidate documents available for recommendation |
| `slate_size` | int | Number of documents to recommend in each slate |
| `resample_documents` | bool | Whether to resample documents between episodes |
| `seed` | int | Random seed for reproducible simulations |

The environment is instantiated using the `create_environment()` function with these configuration parameters.

Sources: [recsim/environments/interest_exploration_test.py:31-37]()

## Document Model and Topic Structure

```mermaid
graph LR
    subgraph "Document Sampling"
        IETopicDocSampler["IETopicDocumentSampler"]
        SampleDocument["sample_document()"]
        DocumentObservation["create_observation()"]
    end
    
    subgraph "Document Properties"
        ClusterID["cluster_id"]
        DocumentFeatures["Document Features"]
        TopicAssignment["Topic Assignment"]
    end
    
    subgraph "Agent Integration"
        BanditAgent["ClusterBanditAgent"]
        DocumentSelection["Document Selection"]
        TopicClusters["Topic Clusters"]
    end
    
    IETopicDocSampler --> SampleDocument
    SampleDocument --> DocumentObservation
    DocumentObservation --> ClusterID
    ClusterID --> DocumentFeatures
    DocumentFeatures --> TopicAssignment
    
    DocumentObservation --> BanditAgent
    BanditAgent --> DocumentSelection
    DocumentSelection --> TopicClusters
    TopicClusters --> ClusterID
```

**Document Model and Topic Structure**

The environment uses `IETopicDocumentSampler` to generate documents with topic-based clustering. Each document has a `cluster_id` that determines its topic assignment, enabling agents to learn topic preferences and make exploration decisions.

Sources: [recsim/agents/cluster_bandit_agent_test.py:69-73](), [recsim/agents/cluster_bandit_agent_test.py:109-113]()

## Observation Space Structure

The Interest Exploration Environment provides observations with three main components:

### User Observations
- Contains user state information including sufficient statistics
- Tracks `impression_count` and `click_count` for different topic clusters
- Enables agents to learn user preferences across topics

### Document Observations  
- Dictionary mapping document IDs to document features
- Each document includes `cluster_id` for topic identification
- Provides necessary information for topic-aware recommendation

### Response Observations
- Records user responses to previous recommendations
- Includes `click` indicator and corresponding `cluster_id`
- Enables learning from user feedback on different topics

Sources: [recsim/agents/cluster_bandit_agent_test.py:27-49](), [recsim/environments/interest_exploration_test.py:44-52]()

## Integration with Agents

The Interest Exploration Environment is designed to work seamlessly with various RecSim agents, particularly those that can leverage topic structure:

### Cluster Bandit Integration
The environment is frequently used with `ClusterBanditAgent`, which can exploit the topic structure by:
- Tracking statistics per topic cluster
- Making exploration decisions based on cluster performance
- Balancing exploitation of known good clusters with exploration of new ones

### Observation Processing
Agents receive sufficient statistics that summarize user interactions with different topic clusters, enabling efficient learning without requiring full interaction history.

Sources: [recsim/agents/cluster_bandit_agent_test.py:60-82](), [recsim/agents/cluster_bandit_agent_test.py:75-82]()

## Usage Example

The typical usage pattern follows the standard RecSim environment interface:

1. **Environment Creation**: Use `create_environment()` with appropriate configuration
2. **Reset**: Call `env.reset()` to get initial observations  
3. **Step Loop**: Repeatedly call `env.step(slate)` with agent-selected document slates
4. **Observation Processing**: Extract user, document, and response information from observations

The environment maintains standard Gym compatibility while providing the specialized topic-based structure needed for exploration research.

Sources: [recsim/environments/interest_exploration_test.py:40-52]()

---

# Page: Interest Evolution Environment

# Interest Evolution Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agents/random_agent_test.py](recsim/agents/random_agent_test.py)
- [recsim/environments/interest_evolution_test.py](recsim/environments/interest_evolution_test.py)

</details>



## Purpose and Scope

The Interest Evolution Environment models dynamic user behavior in video recommendation systems where user preferences change over time based on their consumption patterns. This environment simulates a scenario where users have evolving interests, limited time budgets, and derive utility from watching videos that affects their future engagement patterns.

For information about static interest modeling, see [Interest Exploration Environment](#5.1). For guidance on creating custom environments, see [Custom Environment Development](#5.3).

## Architecture Overview

The Interest Evolution Environment implements a sophisticated user simulation where preferences evolve based on consumption history and satisfaction with recommended content.

### Core Components

```mermaid
graph TD
    IEvEnvironment["IEvEnvironment"]
    IEvUserModel["IEvUserModel"]
    IEvUserState["IEvUserState"]
    IEvVideoSampler["IEvVideoSampler"]
    IEvVideo["IEvVideo"]
    IEvResponse["IEvResponse"]
    ChoiceModel["MultinomialLogitChoiceModel"]
    
    IEvEnvironment --> IEvUserModel
    IEvEnvironment --> IEvVideoSampler
    IEvUserModel --> IEvUserState
    IEvUserModel --> ChoiceModel
    IEvUserModel --> IEvResponse
    IEvVideoSampler --> IEvVideo
    
    IEvUserModel -.->|"simulate_response()"| IEvResponse
    IEvUserModel -.->|"update_state()"| IEvUserState
    IEvUserModel -.->|"is_terminal()"| IEvUserState
```

Sources: [recsim/environments/interest_evolution_test.py:43-54](), [recsim/agents/random_agent_test.py:46-55]()

## User Model (`IEvUserModel`)

The `IEvUserModel` implements time-aware user behavior with evolving preferences and satisfaction-based engagement.

### User State Components

The user state maintains several key properties that evolve throughout the simulation:

| Property | Type | Purpose |
|----------|------|---------|
| `time_budget` | float | Remaining time user has for content consumption |
| `user_quality_factor` | float | User's sensitivity to content quality |
| `document_quality_factor` | float | Weighting factor for document quality in utility calculation |
| `user_update_alpha` | float | Learning rate for time budget updates based on satisfaction |

### Time Budget Mechanism

```mermaid
graph LR
    InitialBudget["Initial Time Budget"]
    WatchTime["Watch Time"]
    ReceivedUtility["Received Utility"]
    UpdatedBudget["Updated Time Budget"]
    
    InitialBudget --> WatchTime
    WatchTime --> ReceivedUtility
    ReceivedUtility --> UpdatedBudget
    
    UpdatedBudget -.->|"budget = budget - watch_time + alpha * utility"| InitialBudget
```

The time budget update formula implements user satisfaction dynamics:
- Users spend time watching content (decreases budget)  
- Users gain time budget based on utility received (satisfaction extends engagement)
- The `user_update_alpha` parameter controls how much satisfaction affects future engagement

Sources: [recsim/environments/interest_evolution_test.py:76-99]()

## Document Model (`IEvVideo`)

Videos in the Interest Evolution Environment are characterized by multiple attributes that affect user utility and choice behavior.

### Video Properties

| Property | Type | Description |
|----------|------|-------------|
| `doc_id` | int | Unique identifier for the video |
| `features` | numpy.array | Feature vector representation |
| `cluster_id` | int | Content cluster/topic identifier |
| `video_length` | float | Duration of the video |
| `quality` | float | Intrinsic quality score of the video |

### Video Sampling

The `IEvVideoSampler` generates videos with realistic distributions of these properties, supporting diverse content catalogs for simulation.

Sources: [recsim/environments/interest_evolution_test.py:60-65](), [recsim/environments/interest_evolution_test.py:85-90](), [recsim/agents/random_agent_test.py:33-41]()

## Response Model (`IEvResponse`)

User responses capture both engagement decisions and consumption patterns.

### Response Components

```mermaid
graph TD
    UserChooses["User Makes Choice"]
    ClickDecision["clicked: bool"]
    WatchTimeCalc["watch_time calculation"]
    TimeBudgetCheck["time_budget vs video_length"]
    ActualWatchTime["actual watch_time"]
    
    UserChooses --> ClickDecision
    ClickDecision -->|"if clicked"| WatchTimeCalc
    WatchTimeCalc --> TimeBudgetCheck
    TimeBudgetCheck --> ActualWatchTime
    
    ActualWatchTime -.->|"min(time_budget, video_length)"| WatchTimeCalc
```

### Response Properties

| Property | Type | Description |
|----------|------|-------------|
| `clicked` | bool | Whether user selected this video |
| `watch_time` | float | Actual time spent watching (limited by time budget) |
| `cluster_id` | int | Content cluster of watched video |
| `quality` | float | Quality of watched video |

The watch time calculation implements realistic viewing constraints where users cannot watch beyond their available time budget.

Sources: [recsim/environments/interest_evolution_test.py:55-74](), [recsim/environments/interest_evolution_test.py:91-92]()

## User State Evolution Algorithm

The core innovation of the Interest Evolution Environment is its dynamic user state updates based on consumption satisfaction.

### Utility Calculation and State Update

```mermaid
graph TD
    ExpectedUtility["Expected Utility from Choice Model"]
    DocumentQuality["Document Quality"]
    QualityFactors["User & Document Quality Factors"]
    ReceivedUtility["received_utility = user_factor * expected * doc_factor * quality"]
    TimeBudgetUpdate["time_budget -= watch_time + alpha * watch_time * received_utility"]
    
    ExpectedUtility --> ReceivedUtility
    DocumentQuality --> ReceivedUtility
    QualityFactors --> ReceivedUtility
    ReceivedUtility --> TimeBudgetUpdate
```

The algorithm implements a feedback loop where:
1. Users form expectations about content utility (via choice model scores)
2. Users experience actual utility based on content quality and personal factors
3. Positive utility experiences extend user engagement (increase time budget)
4. The `user_update_alpha` parameter controls the strength of this feedback effect

### Terminal Condition

The simulation episode terminates when the user's time budget is exhausted (`time_budget <= 0`), modeling realistic session boundaries.

Sources: [recsim/environments/interest_evolution_test.py:93-99](), [recsim/environments/interest_evolution_test.py:101-108]()

## Usage Example

The Interest Evolution Environment integrates with the standard RecSim framework:

```python
# Configuration from test usage
slate_size = 2
num_candidates = 5

# User model with choice behavior and response generation  
user_model = iev.IEvUserModel(
    slate_size,
    choice_model_ctor=choice_model.MultinomialLogitChoiceModel,
    response_model_ctor=iev.IEvResponse)

# Document sampling for diverse content
document_sampler = iev.IEvVideoSampler()

# Environment construction
ievsim = environment.Environment(
    user_model, 
    document_sampler,
    num_candidates, 
    slate_size)
```

The environment supports standard RL interfaces with observations containing both user state and document features, enabling sophisticated recommendation policies that account for user evolution dynamics.

Sources: [recsim/agents/random_agent_test.py:44-64](), [recsim/agents/random_agent_test.py:72-87]()

---

# Page: Custom Environment Development

# Custom Environment Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)
- [recsim/simulator/environment_test.py](recsim/simulator/environment_test.py)

</details>



This page provides a guide for creating custom RecSim environments from scratch. It covers the implementation of user models, document samplers, choice models, and the assembly of these components into a complete simulation environment.

For information about the pre-built environments, see [Interest Exploration Environment](#5.1) and [Interest Evolution Environment](#5.2). For details on experiment infrastructure, see [Experiment Infrastructure](#7).

## Environment Architecture Overview

A RecSim environment consists of interconnected components that simulate the recommendation ecosystem. Each component implements specific abstract base classes and follows a defined interface contract.

### Component Hierarchy

```mermaid
graph TB
    Env["environment.Environment"]
    UserModel["AbstractUserModel"]
    DocSampler["AbstractDocumentSampler"]
    
    UserState["AbstractUserState"]
    UserSampler["AbstractUserSampler"]
    Response["AbstractResponse"]
    Document["AbstractDocument"]
    ChoiceModel["AbstractChoiceModel"]
    
    Env --> UserModel
    Env --> DocSampler
    
    UserModel --> UserState
    UserModel --> UserSampler
    UserModel --> Response
    UserModel --> ChoiceModel
    
    DocSampler --> Document
    
    UserState --> |"create_observation()"|UserObs["User Observable Features"]
    Document --> |"create_observation()"|DocObs["Document Observable Features"]
    Response --> |"create_observation()"|RespObs["User Response"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:31-54]()

### Simulation Flow

```mermaid
graph LR
    Start["`**reset()**`"] --> UserSample["`**sample_user()**`"]
    UserSample --> DocSample["`**sample_document()**`"]
    DocSample --> AgentStep["`**agent.step()**`"]
    AgentStep --> ChoiceStep["`**choice_model.choose_item()**`"]
    ChoiceStep --> ResponseGen["`**simulate_response()**`"]
    ResponseGen --> StateUpdate["`**update_state()**`"]
    StateUpdate --> Terminal{"`**is_terminal()**`"}
    Terminal -->|No| DocSample
    Terminal -->|Yes| End["`**Episode Complete**`"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:46-54]()

## Document Components

Document components define the corpus of recommendable items and their features. Two classes must be implemented for each environment.

### AbstractDocument Implementation

Custom documents inherit from `AbstractDocument` and implement:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(doc_id, **features)` | Initialize document with unique ID and features | None |
| `create_observation()` | Generate observable features for agent | numpy.ndarray |
| `observation_space()` | Define feature space specification | gym.spaces.Space |

```mermaid
graph TB
    AbstractDoc["AbstractDocument"]
    CustomDoc["LTSDocument"]
    
    AbstractDoc --> CustomDoc
    
    CustomDoc --> |"kaleness: float"|Features["Document Features"]
    CustomDoc --> |"create_observation()"|ObsArray["numpy.array([kaleness])"]
    CustomDoc --> |"observation_space()"|BoxSpace["spaces.Box(shape=(1,), low=0.0, high=1.0)"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:157-172]()

### AbstractDocumentSampler Implementation

Document samplers generate documents according to a distribution:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(doc_ctor, **kwargs)` | Initialize with document constructor | None |
| `sample_document()` | Generate a document instance | AbstractDocument |

The sampler maintains internal state like document counters and uses `self._rng` for random sampling.

```mermaid
graph TB
    AbstractSampler["AbstractDocumentSampler"]
    CustomSampler["LTSDocumentSampler"]
    
    AbstractSampler --> CustomSampler
    
    CustomSampler --> |"sample_document()"|DocInstance["LTSDocument(doc_id, kaleness)"]
    CustomSampler --> |"self._doc_count++"|Counter["Document ID Counter"]
    CustomSampler --> |"self._rng.random_sample()"|Kaleness["Random Kaleness Value"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:194-205]()

## User Components

User components model user behavior, state transitions, and responses to recommendations. Four classes work together to define user dynamics.

### AbstractUserState Implementation

User state contains all user parameters and implements observation methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(**state_params)` | Initialize user state variables | None |
| `create_observation()` | Generate observable user features | numpy.ndarray |
| `observation_space()` | Define user observation space | gym.spaces.Space |
| `score_document(doc_obs)` | Score documents for choice model | float |

```mermaid
graph TB
    UserState["LTSUserState"]
    
    UserState --> |"satisfaction"|Dynamic["Dynamic State"]
    UserState --> |"memory_discount, sensitivity"|Static["Static Parameters"]
    UserState --> |"create_observation()"|NoisyObs["Noisy Satisfaction + Noise"]
    UserState --> |"score_document()"|DocScore["1 - kaleness (prefer chocolate)"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:328-371]()

### AbstractUserSampler Implementation

User samplers generate initial user states for episodes:

```mermaid
graph TB
    UserSampler["LTSStaticUserSampler"]
    
    UserSampler --> |"sample_user()"|UserInstance["LTSUserState"]
    UserSampler --> |"_state_parameters"|ConfigDict["Static User Parameters"]
    UserSampler --> |"starting_nke calculation"|InitialState["Random Initial Satisfaction"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:395-425]()

### AbstractResponse Implementation

Response classes define user feedback to recommendations:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(**response_data)` | Initialize response with feedback | None |
| `create_observation()` | Generate observable response | dict |
| `response_space()` | Define response space specification | gym.spaces.Space |

```mermaid
graph TB
    Response["LTSResponse"]
    
    Response --> |"clicked: bool"|ClickStatus["Click Decision"]
    Response --> |"engagement: float"|EngagementTime["Engagement Duration"]
    Response --> |"create_observation()"|ObsDict["`{'click': int, 'engagement': array}`"]
    Response --> |"response_space()"|SpaceDict["`Dict({'click': Discrete(2), 'engagement': Box(...)})`"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:504-528]()

### AbstractUserModel Implementation

The user model orchestrates user behavior by implementing:

| Method | Purpose | Parameters |
|--------|---------|-----------|
| `simulate_response(slate_documents)` | Generate user responses to slate | List[AbstractDocument] |
| `update_state(slate_documents, responses)` | Update user state after interaction | List[AbstractDocument], List[AbstractResponse] |
| `is_terminal()` | Check if episode should end | None |

```mermaid
graph TB
    UserModel["LTSUserModel"]
    ChoiceModel["MultinomialLogitChoiceModel"]
    
    UserModel --> |"self.choice_model"|ChoiceModel
    UserModel --> |"simulate_response()"|ResponseGen["Generate slate responses"]
    UserModel --> |"update_state()"|StateTransition["Update satisfaction based on choice"]
    UserModel --> |"is_terminal()"|TerminalCheck["Check time_budget <= 0"]
    
    ResponseGen --> |"choice_model.choose_item()"|ItemSelection["Select document from slate"]
    StateTransition --> |"net_kaleness_exposure update"|KaleUpdate["satisfaction = σ(τ * nke)"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:599-687]()

## Choice Models

Choice models determine how users select items from recommendation slates. RecSim provides several pre-implemented choice models.

### Available Choice Models

| Class | Description | Key Parameters |
|-------|-------------|---------------|
| `MultinomialLogitChoiceModel` | Multinomial logit selection | scoring function |
| `MultinomialProportionalChoiceModel` | Proportional probability selection | scoring function |
| `ExponentialCascadeChoiceModel` | Cascade model with exponential utilities | examination parameters |
| `ProportionalCascadeChoiceModel` | Cascade model with proportional utilities | examination parameters |

Choice models use the user state's `score_document()` method to compute utilities for each document in the slate.

```mermaid
graph TB
    ChoiceModel["MultinomialLogitChoiceModel"]
    UserState["UserState"]
    Documents["Slate Documents"]
    
    Documents --> |"doc.create_observation()"|DocFeatures["Document Features"]
    UserState --> |"score_document(doc_obs)"|Scores["Document Scores"]
    ChoiceModel --> |"score_documents()"|ScoringStep["Compute utilities"]
    ChoiceModel --> |"choose_item()"|Selection["Selected document index"]
    
    ScoringStep --> |"softmax(scores)"|Probabilities["Selection probabilities"]
```

Sources: [recsim/choice_model.py:1-50](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:576]()

## Environment Assembly

The final step combines all components into a complete environment using the `Environment` class.

### Environment Constructor

```mermaid
graph TB
    EnvClass["environment.Environment"]
    
    UserModel["User Model Instance"]
    DocSampler["Document Sampler Instance"]
    NumCandidates["num_candidates: int"]
    SlateSize["slate_size: int"]
    ResampleDocs["resample_documents: bool"]
    
    UserModel --> EnvClass
    DocSampler --> EnvClass
    NumCandidates --> EnvClass
    SlateSize --> EnvClass
    ResampleDocs --> EnvClass
    
    EnvClass --> |"reset()"|InitialObs["Initial Observation"]
    EnvClass --> |"step(slate)"|StepResult["observation, documents, responses, done"]
```

### Gym Wrapper Integration

The `RecSimGymEnv` wrapper provides OpenAI Gym compatibility:

```mermaid
graph TB
    Environment["environment.Environment"]
    RewardFn["Reward Function"]
    GymEnv["recsim_gym.RecSimGymEnv"]
    
    Environment --> GymEnv
    RewardFn --> GymEnv
    
    GymEnv --> |"reset()"|GymObs["Gym-formatted observation"]
    GymEnv --> |"step(action)"|GymStep["obs, reward, done, info"]
    
    RewardFn --> |"clicked_engagement_reward()"|Reward["Sum of clicked engagement"]
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:737-811]()

## Implementation Example

The complete environment assembly follows this pattern:

```mermaid
graph TB
    Assembly["Environment Assembly"]
    
    UserModelImpl["LTSUserModel(slate_size)"]
    DocSamplerImpl["LTSDocumentSampler()"]
    EnvInstance["environment.Environment"]
    GymWrapper["recsim_gym.RecSimGymEnv"]
    
    UserModelImpl --> EnvInstance
    DocSamplerImpl --> EnvInstance
    EnvInstance --> GymWrapper
    
    GymWrapper --> |"agent interaction"|SimulationLoop["Training/Evaluation Loop"]
```

Key implementation steps:

1. **Define Document Classes**: Implement `AbstractDocument` and `AbstractDocumentSampler`
2. **Define User Classes**: Implement `AbstractUserState`, `AbstractUserSampler`, `AbstractResponse`, and `AbstractUserModel`
3. **Choose Choice Model**: Select appropriate choice model from RecSim library
4. **Assemble Environment**: Instantiate `Environment` with user model and document sampler
5. **Add Gym Wrapper**: Wrap with `RecSimGymEnv` for agent compatibility

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:709-811]()

## Testing Patterns

Environment testing follows standard patterns using the test framework:

```mermaid
graph TB
    TestClass["EnvironmentTest"]
    SetUp["setUp()"]
    TestMethod["test_environment()"]
    
    SetUp --> |"user_model = ie.IEUserModel()"|UserModelSetup["User Model Setup"]
    SetUp --> |"document_sampler = ie.IETopicDocumentSampler()"|DocSamplerSetup["Document Sampler Setup"]
    SetUp --> |"environment.Environment()"|EnvSetup["Environment Assembly"]
    
    TestMethod --> |"environment.reset()"|ResetTest["Test Initial State"]
    TestMethod --> |"environment.step(slate)"|StepTest["Test State Transition"]
    TestMethod --> |"assertions on observations"|ValidationTest["Validate Outputs"]
```

Common test patterns include:
- Verifying observation space compliance
- Testing state transitions
- Validating response generation
- Checking episode termination

Sources: [recsim/simulator/environment_test.py:24-61]()

---

# Page: Choice Models

# Choice Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/choice_model_test.py](recsim/choice_model_test.py)
- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)

</details>



Choice models in RecSim determine how simulated users select items from recommendation slates. They implement various probabilistic selection mechanisms including multinomial logit, proportional selection, and cascade models. Choice models are pluggable components that can be configured with different parameters to simulate diverse user behaviors.

For information about user models that integrate choice models, see [Custom Environment Development](#5.3). For details about agent development, see [Agents](#4).

## Overview

Choice models provide the probabilistic foundation for user item selection in RecSim simulations. They take user state and document features as inputs and produce selection probabilities, enabling realistic modeling of user choice behavior.

```mermaid
graph TB
    UserState["User State"] --> ChoiceModel["Choice Model"]
    DocFeatures["Document Features"] --> ChoiceModel
    ChoiceModel --> Scores["Item Scores"]
    ChoiceModel --> Selection["Item Selection"]
    
    subgraph "Choice Model Types"
        MultinomialLogit["MultinomialLogitChoiceModel"]
        MultinomialProp["MultinomialProportionalChoiceModel"]  
        ExpCascade["ExponentialCascadeChoiceModel"]
        PropCascade["ProportionalCascadeChoiceModel"]
    end
```

**Choice Model Architecture**

Sources: [recsim/choice_model_test.py:19-171](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:111-131]()

## Core Choice Model Interface

All choice models inherit from `AbstractChoiceModel` and implement two primary methods: `score_documents()` for computing selection probabilities and `choose_item()` for sampling selections.

```mermaid
graph LR
    AbstractChoiceModel["AbstractChoiceModel"]
    AbstractChoiceModel --> score_documents["score_documents(user_state, doc_obs)"]
    AbstractChoiceModel --> choose_item["choose_item()"]
    score_documents --> _scores["_scores attribute"]
    score_documents --> _score_no_click["_score_no_click attribute"]
    choose_item --> selected_index["selected item index or None"]
```

**Core Choice Model Methods**

The `score_documents()` method processes user state and document observations to compute selection scores, while `choose_item()` samples from these scores to return the selected item index.

Sources: [recsim/choice_model_test.py:51-61](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:603-610]()

## Multinomial Choice Models

### MultinomialLogitChoiceModel

The `MultinomialLogitChoiceModel` implements multinomial logit selection using softmax normalization. It computes logits as dot products between user features and document features, then applies softmax transformation.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `no_click_mass` | float | Probability mass for no-click option | 0.0 |

```python
# Example from test
mnl_model = MultinomialLogitChoiceModel(choice_features={})
mnl_model.score_documents(user_state, doc_features)
# Scores computed as softmax of dot products
```

The model subtracts the maximum logit value before computing softmax for numerical stability. With `no_click_mass > 0`, users can choose not to click any document.

Sources: [recsim/choice_model_test.py:51-74]()

### MultinomialProportionalChoiceModel

The `MultinomialProportionalChoiceModel` uses proportional selection based on document scores with optional normalization.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `min_normalizer` | float | Minimum score normalization value | - |
| `no_click_mass` | float | Probability mass for no-click option | 0.0 |

```python
# Example configuration
choice_features = dict(min_normalizer=0.5, no_click_mass=0.5)
mnp_model = MultinomialProportionalChoiceModel(choice_features)
```

Scores are computed as dot products minus the `min_normalizer` value, ensuring non-negative probabilities.

Sources: [recsim/choice_model_test.py:76-98]()

## Cascade Choice Models

Cascade models simulate sequential examination behavior where users examine items in order and may stop before reaching the end of the slate.

### ExponentialCascadeChoiceModel

The `ExponentialCascadeChoiceModel` implements exponential cascade selection with configurable attention probability and score scaling.

| Parameter | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `attention_prob` | float | Probability of examining each position | [0, 1] |
| `score_scaling` | float | Scaling factor for document scores | ≥ 0 |

```mermaid
graph TB
    Start["Start Examination"] --> Examine["Examine Current Item"]
    Examine --> Score["Compute Item Score"]
    Score --> Click{"Click Item?"}
    Click -->|"Yes"| Select["Select Item"]
    Click -->|"No"| Continue{"Continue?"}
    Continue -->|"attention_prob"| NextItem["Next Item"]
    Continue -->|"1-attention_prob"| NoClick["No Click"]
    NextItem --> Examine
```

**Exponential Cascade Flow**

Sources: [recsim/choice_model_test.py:117-127]()

### ProportionalCascadeChoiceModel

The `ProportionalCascadeChoiceModel` combines cascade examination with proportional selection probabilities.

| Parameter | Type | Description | Constraints |
|-----------|------|-------------|-------------|
| `attention_prob` | float | Probability of examining each position | [0, 1] |
| `min_normalizer` | float | Minimum score normalization | - |
| `score_scaling` | float | Scaling factor for document scores | ≥ 0 |

The model examines items sequentially, computing proportional click probabilities based on normalized document scores.

Sources: [recsim/choice_model_test.py:147-166]()

## Integration with User Models

Choice models integrate into user models through the `simulate_response()` method, where they determine which documents users select from recommendation slates.

```mermaid
graph LR
    UserModel["User Model"] --> simulate_response["simulate_response()"]
    simulate_response --> score_documents["choice_model.score_documents()"]
    score_documents --> choose_item["choice_model.choose_item()"]
    choose_item --> Response["User Response"]
    
    subgraph "Choice Model Integration"
        ChoiceModel["self.choice_model"]
        Scores["self.choice_model.scores"]
        Selected["selected_index"]
    end
```

**Choice Model Integration in User Models**

```python
# Example from tutorial
def simulate_response(self, slate_documents):
    responses = [self._response_model_ctor() for _ in slate_documents]
    self.choice_model.score_documents(
        self._user_state, [doc.create_observation() for doc in slate_documents])
    selected_index = self.choice_model.choose_item()
    # Generate response for selected document
    return responses
```

The choice model's `scores` attribute contains the computed selection probabilities, while `choose_item()` returns the index of the selected document or `None` for no selection.

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:599-610](), [recsim/choice_model_test.py:51-61]()

## Configuration Parameters

Choice models are configured through `choice_features` dictionaries passed to their constructors. These parameters control selection behavior and can be tuned to simulate different user types.

```mermaid
graph TB
    ChoiceFeatures["choice_features dict"] --> MultinomialLogit["MultinomialLogitChoiceModel"]
    ChoiceFeatures --> MultinomialProp["MultinomialProportionalChoiceModel"]
    ChoiceFeatures --> ExpCascade["ExponentialCascadeChoiceModel"]
    ChoiceFeatures --> PropCascade["ProportionalCascadeChoiceModel"]
    
    MultinomialLogit --> NoClickMass1["no_click_mass"]
    MultinomialProp --> NoClickMass2["no_click_mass"]
    MultinomialProp --> MinNorm1["min_normalizer"]
    ExpCascade --> AttentionProb1["attention_prob"]
    ExpCascade --> ScoreScaling1["score_scaling"]
    PropCascade --> AttentionProb2["attention_prob"]
    PropCascade --> MinNorm2["min_normalizer"]
    PropCascade --> ScoreScaling2["score_scaling"]
```

**Choice Model Configuration Parameters**

### Common Patterns

- **No-click behavior**: Use `no_click_mass > 0` to allow users to not select any document
- **Score normalization**: Use `min_normalizer` to ensure non-negative selection probabilities  
- **Attention modeling**: Use `attention_prob < 1` in cascade models to simulate limited user attention
- **Score sensitivity**: Use `score_scaling` to control how strongly scores influence selection

Sources: [recsim/choice_model_test.py:62-166](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:576-577]()

---

# Page: Experiment Infrastructure

# Experiment Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [recsim/simulator/runner_lib.py](recsim/simulator/runner_lib.py)
- [setup.py](setup.py)

</details>



This document covers RecSim's experiment infrastructure that orchestrates training and evaluation of recommendation agents. The infrastructure provides a configurable framework for running experiments, managing checkpoints, logging metrics, and coordinating the interaction between agents and environments.

For information about specific runner configurations and parameters, see [Runner Library](#7.1). For details on configuration file management, see [Configuration Management](#7.2).

## Core Runner System

The experiment infrastructure centers around the `Runner` class hierarchy in `runner_lib.py`. This system provides a standardized way to execute, monitor, and manage recommender system experiments.

### Runner Class Architecture

```mermaid
graph TD
    Runner["Runner<br/>(Base Class)"]
    TrainRunner["TrainRunner<br/>(Training Orchestration)"]
    EvalRunner["EvalRunner<br/>(Evaluation Orchestration)"]
    
    Runner --> TrainRunner
    Runner --> EvalRunner
    
    subgraph "Core Components"
        CreateAgentFn["create_agent_fn<br/>(Agent Factory)"]
        Environment["env<br/>(Gym Environment)"]
        Checkpointer["checkpointer.Checkpointer<br/>(State Persistence)"]
        SummaryWriter["tf.summary.FileWriter<br/>(TensorBoard Logging)"]
        EpisodeWriter["tf.io.TFRecordWriter<br/>(Episode Logging)"]
    end
    
    Runner --> CreateAgentFn
    Runner --> Environment
    Runner --> Checkpointer
    Runner --> SummaryWriter
    Runner --> EpisodeWriter
    
    subgraph "Configuration"
        GinConfig["gin.configurable<br/>(Parameter Binding)"]
        BaseDir["base_dir<br/>(Output Directory)"]
        MaxSteps["max_steps_per_episode<br/>(Episode Termination)"]
    end
    
    TrainRunner --> GinConfig
    EvalRunner --> GinConfig
    Runner --> BaseDir
    Runner --> MaxSteps
```

Sources: [recsim/simulator/runner_lib.py:75-95](), [recsim/simulator/runner_lib.py:354-377](), [recsim/simulator/runner_lib.py:410-436]()

### Experiment Execution Flow

The infrastructure follows a standardized execution pattern that manages the complete lifecycle of experiments:

```mermaid
flowchart TD
    Start["Experiment Start"]
    LoadConfig["load_gin_configs()<br/>(Parse Configuration)"]
    SetupRunner["Runner._set_up()<br/>(Initialize Components)"]
    InitCheckpoint["_initialize_checkpointer_and_maybe_resume()<br/>(Load Previous State)"]
    
    subgraph "Training Loop"
        RunEpisode["_run_one_episode()<br/>(Agent-Environment Interaction)"]
        LogMetrics["_write_metrics()<br/>(TensorBoard Summaries)"]
        Checkpoint["_checkpoint_experiment()<br/>(Save State)"]
    end
    
    subgraph "Episode Execution"
        EnvReset["env.reset()<br/>(Initialize Environment)"]
        AgentBegin["agent.begin_episode()<br/>(Agent Setup)"]
        StepLoop["env.step() / agent.step()<br/>(Interaction Loop)"]
        AgentEnd["agent.end_episode()<br/>(Episode Cleanup)"]
        EpisodeLog["_log_one_step()<br/>(TFRecord Logging)"]
    end
    
    Start --> LoadConfig
    LoadConfig --> SetupRunner
    SetupRunner --> InitCheckpoint
    InitCheckpoint --> RunEpisode
    RunEpisode --> EnvReset
    EnvReset --> AgentBegin
    AgentBegin --> StepLoop
    StepLoop --> AgentEnd
    AgentEnd --> EpisodeLog
    EpisodeLog --> LogMetrics
    LogMetrics --> Checkpoint
    Checkpoint --> RunEpisode
```

Sources: [recsim/simulator/runner_lib.py:61-72](), [recsim/simulator/runner_lib.py:121-147](), [recsim/simulator/runner_lib.py:252-299](), [recsim/simulator/runner_lib.py:378-407]()

## Configuration and Parameterization

The infrastructure leverages Gin configuration for flexible experiment parameterization. This allows researchers to modify experiment parameters without code changes.

### Configuration Binding System

| Configuration Component | Purpose | Example Usage |
|------------------------|---------|---------------|
| `gin_files` | Configuration file paths | `--gin_files=agents/dqn/dqn.gin` |
| `gin_bindings` | Parameter overrides | `--gin_bindings=Runner.max_steps_per_episode=100` |
| `@gin.configurable` | Class parameterization | Applied to `Runner`, `TrainRunner`, `EvalRunner` |

The configuration system enables runtime parameter binding:

```mermaid
graph LR
    subgraph "Configuration Sources"
        GinFiles["gin_files<br/>(Configuration Files)"]
        GinBindings["gin_bindings<br/>(Command Line Overrides)"]
        Defaults["Default Values<br/>(Code Definitions)"]
    end
    
    subgraph "Gin Parser"
        ParseConfig["gin.parse_config_files_and_bindings()"]
    end
    
    subgraph "Configured Classes"
        RunnerConfig["@gin.configurable Runner"]
        TrainRunnerConfig["@gin.configurable TrainRunner"] 
        EvalRunnerConfig["@gin.configurable EvalRunner"]
    end
    
    GinFiles --> ParseConfig
    GinBindings --> ParseConfig
    Defaults --> ParseConfig
    
    ParseConfig --> RunnerConfig
    ParseConfig --> TrainRunnerConfig
    ParseConfig --> EvalRunnerConfig
```

Sources: [recsim/simulator/runner_lib.py:61-72](), [recsim/simulator/runner_lib.py:74](), [recsim/simulator/runner_lib.py:354](), [recsim/simulator/runner_lib.py:410]()

## Training Infrastructure

The `TrainRunner` class manages the training phase of experiments, including episode execution, metric collection, and checkpoint management.

### Training Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_training_steps` | 250000 | Total steps per iteration |
| `num_iterations` | 100 | Number of training iterations |
| `checkpoint_frequency` | 1 | Checkpoint save frequency |
| `max_steps_per_episode` | 27000 | Episode termination limit |

The training process follows this pattern:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant TR as "TrainRunner"
    participant Agent as "Agent"
    participant Env as "Environment"
    participant CP as "Checkpointer"
    
    Main->>TR: run_experiment()
    TR->>CP: _initialize_checkpointer_and_maybe_resume()
    CP->>TR: start_iteration, total_steps
    
    loop for each iteration
        TR->>TR: _run_train_phase()
        loop until max_training_steps
            TR->>TR: _run_one_episode()
            TR->>Env: reset()
            TR->>Agent: begin_episode()
            loop episode steps
                TR->>Env: step(action)
                TR->>Agent: step(reward, observation)
            end
            TR->>Agent: end_episode()
        end
        TR->>TR: _write_metrics()
        TR->>CP: _checkpoint_experiment()
    end
```

Sources: [recsim/simulator/runner_lib.py:354-407](), [recsim/simulator/runner_lib.py:252-299](), [recsim/simulator/runner_lib.py:378-393]()

## Evaluation Infrastructure

The `EvalRunner` class handles evaluation of trained models, supporting both continuous evaluation during training and standalone evaluation modes.

### Evaluation Features

- **Checkpoint Monitoring**: Continuously checks for new training checkpoints
- **Model Loading**: Automatically loads the latest trained model state
- **Metric Collection**: Gathers evaluation metrics separate from training
- **Test Mode**: Single evaluation run for final model assessment

```mermaid
stateDiagram-v2
    [*] --> CheckpointWait
    CheckpointWait --> CheckpointFound: "New checkpoint detected"
    CheckpointFound --> LoadModel: "checkpointer.load_checkpoint()"
    LoadModel --> RunEvaluation: "agent.unbundle()"
    RunEvaluation --> WriteMetrics: "_run_eval_phase()"
    WriteMetrics --> TestModeCheck: "_write_metrics()"
    TestModeCheck --> [*]: "test_mode=True"
    TestModeCheck --> CheckpointWait: "test_mode=False"
```

Sources: [recsim/simulator/runner_lib.py:410-486](), [recsim/simulator/runner_lib.py:438-465](), [recsim/simulator/runner_lib.py:466-486]()

## Logging and Data Management

The infrastructure provides comprehensive logging capabilities for experiment monitoring and analysis.

### Logging Components

| Component | Output Format | Purpose |
|-----------|---------------|---------|
| TensorBoard Summaries | Scalar metrics | Real-time training monitoring |
| TFRecord Episodes | SequenceExample protos | Detailed episode replay |
| Checkpoint Files | Pickled state | Model persistence |
| Evaluation Returns | Text files | Performance tracking |

### Episode Logging Structure

The `_log_one_step` method captures detailed interaction data:

```mermaid
graph TD
    subgraph "Episode Data"
        UserObs["user_obs<br/>(User State)"]
        DocObs["doc_obs<br/>(Document Features)"]
        Slate["slate<br/>(Recommendation Slate)"]
        Responses["responses<br/>(User Interactions)"]
        Reward["reward<br/>(Immediate Reward)"]
        Terminal["is_terminal<br/>(Episode End)"]
    end
    
    subgraph "Logging Pipeline"
        SequenceExample["tf.train.SequenceExample"]
        FeatureList["feature_lists.feature_list"]
        TFRecordWriter["tf.io.TFRecordWriter"]
    end
    
    UserObs --> SequenceExample
    DocObs --> SequenceExample
    Slate --> SequenceExample
    Responses --> SequenceExample
    Reward --> SequenceExample
    Terminal --> SequenceExample
    
    SequenceExample --> FeatureList
    FeatureList --> TFRecordWriter
    
    subgraph "Feature Types"
        FloatFeature["FloatList<br/>(Continuous Values)"]
        Int64Feature["Int64List<br/>(Discrete Values)"]
    end
    
    FeatureList --> FloatFeature
    FeatureList --> Int64Feature
```

Sources: [recsim/simulator/runner_lib.py:191-251](), [recsim/simulator/runner_lib.py:127-129](), [recsim/simulator/runner_lib.py:289-291]()

## Integration with RecSim Components

The experiment infrastructure serves as the orchestration layer that connects all RecSim components:

### Component Integration Map

```mermaid
graph TB
    subgraph "Experiment Infrastructure"
        RunnerLib["runner_lib.py<br/>(Orchestration Layer)"]
        MainScript["main.py<br/>(Entry Point)"]
    end
    
    subgraph "Agent Layer"
        CreateAgentFn["create_agent_fn<br/>(Agent Factory)"]
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        DQNAgent["DQNAgentRecSim"]
        BanditAgent["ClusterBanditAgent"]
    end
    
    subgraph "Environment Layer"
        GymWrapper["RecSimGymEnv"]
        IEEnvironment["InterestExplorationEnvironment"]
        IEvEnvironment["InterestEvolutionEnvironment"]
    end
    
    subgraph "External Dependencies"
        DopamineCheckpointer["dopamine.checkpointer"]
        TensorFlow["tensorflow.compat.v1"]
        GinConfig["gin.tf"]
    end
    
    MainScript --> RunnerLib
    RunnerLib --> CreateAgentFn
    CreateAgentFn --> AbstractAgent
    AbstractAgent --> DQNAgent
    AbstractAgent --> BanditAgent
    
    RunnerLib --> GymWrapper
    GymWrapper --> IEEnvironment
    GymWrapper --> IEvEnvironment
    
    RunnerLib --> DopamineCheckpointer
    RunnerLib --> TensorFlow
    RunnerLib --> GinConfig
```

Sources: [recsim/simulator/runner_lib.py:26-31](), [recsim/simulator/runner_lib.py:88-107](), [recsim/simulator/runner_lib.py:132-136](), [README.md:63-72]()

The experiment infrastructure provides the foundation for reproducible, configurable, and scalable recommender system research within the RecSim platform.

---

# Page: Runner Library

# Runner Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/simulator/runner_lib.py](recsim/simulator/runner_lib.py)

</details>



The Runner Library provides the core experiment orchestration infrastructure for RecSim simulations. It handles the complete lifecycle of running recommendation agents in simulated environments, including training, evaluation, checkpointing, and metrics collection. The library abstracts the complexities of agent-environment interaction loops, state management, and experiment monitoring into a configurable framework.

For information about configuring experiments with Gin, see [Configuration Management](#7.2). For details about the agents and environments that runners orchestrate, see [Agents](#4) and [Environments](#5).

## Core Architecture

The Runner Library is built around a class hierarchy with `Runner` as the base class and specialized subclasses for different experiment types. The system is designed to work with any RecSim agent and environment combination.

### Runner Class Hierarchy

```mermaid
classDiagram
    class Runner {
        -_base_dir: str
        -_create_agent_fn: function
        -_env: gym.Env
        -_agent: Agent
        -_sess: tf.Session
        -_checkpointer: Checkpointer
        +__init__(base_dir, create_agent_fn, env)
        +_set_up(eval_mode: bool)
        +_run_one_episode()
        +_checkpoint_experiment(iteration, total_steps)
        +_write_metrics(step, suffix)
    }
    
    class TrainRunner {
        -_max_training_steps: int
        -_num_iterations: int
        -_checkpoint_frequency: int
        +run_experiment()
        +_run_train_phase(total_steps)
    }
    
    class EvalRunner {
        -_max_eval_episodes: int
        -_test_mode: bool
        -_min_interval_secs: int
        +run_experiment()
        +_run_eval_phase(total_steps)
    }
    
    Runner <|-- TrainRunner
    Runner <|-- EvalRunner
    
    Runner --> "1" Agent
    Runner --> "1" Environment
    Runner --> "1" Checkpointer
```

Sources: [recsim/simulator/runner_lib.py:75-352]()

### Key Components Integration

```mermaid
graph TB
    subgraph "Runner Library Core"
        Runner["Runner"]
        TrainRunner["TrainRunner"] 
        EvalRunner["EvalRunner"]
    end
    
    subgraph "External Dependencies"
        Agent["Agent Instance"]
        Env["Gym Environment"]
        Checkpointer["dopamine.Checkpointer"]
        TFSession["tf.Session"]
    end
    
    subgraph "Output Systems"
        TensorBoard["TensorBoard Summaries"]
        TFRecord["TFRecord Episode Logs"]
        CheckpointFiles["Checkpoint Files"]
    end
    
    subgraph "Configuration"
        GinConfig["@gin.configurable"]
        FLAGS["absl.flags"]
    end
    
    Runner --> Agent
    Runner --> Env
    Runner --> Checkpointer
    Runner --> TFSession
    
    TrainRunner --> Runner
    EvalRunner --> Runner
    
    Runner --> TensorBoard
    Runner --> TFRecord
    Runner --> CheckpointFiles
    
    GinConfig --> Runner
    GinConfig --> TrainRunner  
    GinConfig --> EvalRunner
    FLAGS --> Runner
```

Sources: [recsim/simulator/runner_lib.py:25-58](), [recsim/simulator/runner_lib.py:74](), [recsim/simulator/runner_lib.py:354](), [recsim/simulator/runner_lib.py:410]()

## Runner Base Class

The `Runner` class provides the foundational experiment infrastructure used by both training and evaluation workflows.

### Initialization and Setup

The `Runner.__init__` method accepts several key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `base_dir` | str | Base directory for all experiment outputs |
| `create_agent_fn` | function | Factory function that creates agent instances |
| `env` | gym.Env | RecSim environment wrapped as Gym environment |
| `episode_log_file` | str | Optional TFRecord file for episode logging |
| `checkpoint_file_prefix` | str | Prefix for checkpoint files (default: 'ckpt') |
| `max_steps_per_episode` | int | Maximum steps before episode termination |

The `_set_up` method handles TensorFlow session creation, agent initialization, and compatibility validation between single-user and multi-user agents and environments.

Sources: [recsim/simulator/runner_lib.py:88-119](), [recsim/simulator/runner_lib.py:121-147]()

### Episode Execution

The core agent-environment interaction is handled by `_run_one_episode`, which implements the standard RL loop:

```mermaid
sequenceDiagram
    participant R as "Runner"
    participant E as "Environment" 
    participant A as "Agent"
    participant L as "Logger"
    
    R->>E: reset()
    E-->>R: initial_observation
    R->>A: begin_episode(observation)
    A-->>R: initial_action
    
    loop "Until Done or Max Steps"
        R->>E: step(action)
        E-->>R: observation, reward, done, info
        R->>L: _log_one_step(...)
        R->>E: update_metrics(response, info)
        alt "not done and not max_steps"
            R->>A: step(reward, observation)
            A-->>R: next_action
        end
    end
    
    R->>A: end_episode(reward, observation)
    R->>L: write episode to TFRecord
```

Sources: [recsim/simulator/runner_lib.py:252-298]()

### Metrics and Logging

The Runner tracks episode-level metrics and provides logging to both TensorBoard and TFRecord formats:

- **Episode Metrics**: Length, time, and reward per episode
- **TensorBoard Summaries**: Aggregated statistics and environment-specific metrics
- **TFRecord Logging**: Detailed step-by-step episode data for analysis

The `_log_one_step` method handles serialization of observations, actions, and rewards into TensorFlow `SequenceExample` format, with special handling for multi-user environments.

Sources: [recsim/simulator/runner_lib.py:191-251](), [recsim/simulator/runner_lib.py:300-338]()

## TrainRunner

The `TrainRunner` class extends `Runner` to provide training-specific functionality with checkpointing and iterative learning.

### Training Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_training_steps` | 250000 | Steps per training iteration |
| `num_iterations` | 100 | Total training iterations |
| `checkpoint_frequency` | 1 | Iterations between checkpoints |

### Training Workflow

```mermaid
flowchart TD
    Start["TrainRunner.run_experiment()"] --> InitCheck["_initialize_checkpointer_and_maybe_resume()"]
    InitCheck --> CheckResume{"Resume from\ncheckpoint?"}
    CheckResume -->|Yes| LoadState["Load agent state\nfrom checkpoint"]
    CheckResume -->|No| StartFresh["Start from iteration 0"]
    LoadState --> TrainLoop
    StartFresh --> TrainLoop["Training Loop\n(start_iter to num_iterations)"]
    
    TrainLoop --> TrainPhase["_run_train_phase()"]
    TrainPhase --> InitMetrics["_initialize_metrics()"]
    InitMetrics --> EpisodeLoop["Episode Loop\n(until max_training_steps)"]
    EpisodeLoop --> RunEpisode["_run_one_episode()"]
    RunEpisode --> CheckSteps{"Steps <\nmax_training_steps?"}
    CheckSteps -->|Yes| EpisodeLoop
    CheckSteps -->|No| WriteMetrics["_write_metrics()"]
    
    WriteMetrics --> CheckCheckpoint{"iteration %\ncheckpoint_frequency == 0?"}
    CheckCheckpoint -->|Yes| Checkpoint["_checkpoint_experiment()"]
    CheckCheckpoint -->|No| NextIter
    Checkpoint --> NextIter["Next iteration"]
    NextIter --> TrainLoop
    TrainLoop --> End["Training Complete"]
```

Sources: [recsim/simulator/runner_lib.py:378-407]()

### Checkpointing System

The checkpointing system uses Dopamine's `Checkpointer` class to save and restore experiment state:

- **Checkpoint Data**: Agent parameters, iteration number, total steps
- **Resume Logic**: Automatically detects and loads latest checkpoint
- **State Bundling**: Agent-specific state serialization via `bundle_and_checkpoint`

Sources: [recsim/simulator/runner_lib.py:148-189](), [recsim/simulator/runner_lib.py:339-352]()

## EvalRunner

The `EvalRunner` class provides evaluation-specific functionality that monitors training checkpoints and evaluates agent performance.

### Evaluation Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_eval_episodes` | 125000 | Episodes to run per evaluation |
| `test_mode` | False | If True, evaluate once and exit |
| `min_interval_secs` | 30 | Seconds between checkpoint checks |
| `train_base_dir` | None | Directory containing training checkpoints |

### Evaluation Workflow

```mermaid
flowchart TD
    Start["EvalRunner.run_experiment()"] --> InitCheck["Initialize checkpointer"]
    InitCheck --> CheckLoop["Checkpoint monitoring loop"]
    CheckLoop --> PollCheck["Poll for new checkpoint"]
    PollCheck --> NewCheck{"New checkpoint\navailable?"}
    NewCheck -->|No| Wait["Sleep min_interval_secs"]
    Wait --> PollCheck
    NewCheck -->|Yes| LoadCheck["Load checkpoint data"]
    LoadCheck --> UnbundleAgent["Agent.unbundle(checkpoint_data)"]
    UnbundleAgent --> EvalPhase["_run_eval_phase()"]
    
    EvalPhase --> ResetSampler["env.reset_sampler()"]
    ResetSampler --> InitMetrics["_initialize_metrics()"]
    InitMetrics --> EpisodeLoop["Episode Loop\n(max_eval_episodes)"]
    EpisodeLoop --> RunEpisode["_run_one_episode()"]
    RunEpisode --> CollectReward["Collect episode reward"]
    CollectReward --> CheckEpisodes{"Episodes <\nmax_eval_episodes?"}
    CheckEpisodes -->|Yes| EpisodeLoop
    CheckEpisodes -->|No| WriteMetrics["_write_metrics()"]
    WriteMetrics --> SaveReturns["Save episode returns to file"]
    SaveReturns --> TestMode{"test_mode?"}
    TestMode -->|Yes| End["Evaluation Complete"]
    TestMode -->|No| CheckLoop
```

Sources: [recsim/simulator/runner_lib.py:438-485]()

### Continuous Evaluation

The `EvalRunner` operates in a continuous monitoring mode, automatically evaluating new training checkpoints as they become available. This enables real-time performance tracking during long training runs.

Sources: [recsim/simulator/runner_lib.py:446-464]()

## Configuration Integration

The Runner Library integrates deeply with the Gin configuration system and command-line flags:

### Gin Configuration

All Runner classes are decorated with `@gin.configurable`, enabling flexible parameter configuration:

```python
# Example gin configuration
TrainRunner.max_training_steps = 500000
TrainRunner.num_iterations = 200
EvalRunner.max_eval_episodes = 50000
```

### Command-Line Flags

Key flags control experiment behavior:

| Flag | Purpose |
|------|---------|
| `--base_dir` | Root directory for experiment outputs |
| `--agent_name` | Agent identifier for logging |
| `--environment_name` | Environment type (interest_evolution, interest_exploration) |
| `--episode_log_file` | TFRecord episode logging filename |
| `--gin_files` | Gin configuration files |
| `--gin_bindings` | Override gin parameters |

Sources: [recsim/simulator/runner_lib.py:34-56](), [recsim/simulator/runner_lib.py:61-72]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [recsim/simulator/runner_lib.py](recsim/simulator/runner_lib.py)
- [setup.py](setup.py)

</details>



This document covers RecSim's configuration management system, which provides flexible parameter configuration for experiments without code modification. The system is built on Google's Gin configuration framework and enables declarative configuration through `.gin` files and command-line parameter overrides.

For information about the experiment execution framework that uses these configurations, see [Runner Library](#7.1). For details about specific configurable components like agents and environments, see [Agents](#4) and [Environments](#5).

## Configuration System Overview

RecSim's configuration management is centered around the Gin configuration framework, which allows separation of experimental parameters from code implementation. The system supports hierarchical configuration through files and runtime parameter binding through command-line arguments.

```mermaid
graph TB
    subgraph "Configuration Sources"
        GinFiles["Gin Configuration Files<br/>(.gin files)"]
        GinBindings["Command Line Bindings<br/>(--gin_bindings)"]
        DefaultValues["Default Parameter Values<br/>(in code)"]
    end
    
    subgraph "Configuration Loading"
        LoadFunction["load_gin_configs()<br/>(runner_lib.py)"]
        ParseConfig["gin.parse_config_files_and_bindings()"]
    end
    
    subgraph "Configurable Components"
        RunnerClass["@gin.configurable<br/>Runner"]
        TrainRunnerClass["@gin.configurable<br/>TrainRunner"] 
        EvalRunnerClass["@gin.configurable<br/>EvalRunner"]
        AgentClasses["@gin.configurable<br/>Agent Classes"]
        EnvironmentClasses["@gin.configurable<br/>Environment Classes"]
    end
    
    subgraph "Runtime Configuration"
        ConfiguredInstances["Configured Class Instances"]
        ExperimentExecution["Experiment Execution"]
    end
    
    GinFiles --> LoadFunction
    GinBindings --> LoadFunction  
    DefaultValues --> ConfiguredInstances
    
    LoadFunction --> ParseConfig
    ParseConfig --> RunnerClass
    ParseConfig --> TrainRunnerClass
    ParseConfig --> EvalRunnerClass
    ParseConfig --> AgentClasses
    ParseConfig --> EnvironmentClasses
    
    RunnerClass --> ConfiguredInstances
    TrainRunnerClass --> ConfiguredInstances
    EvalRunnerClass --> ConfiguredInstances
    AgentClasses --> ConfiguredInstances
    EnvironmentClasses --> ConfiguredInstances
    
    ConfiguredInstances --> ExperimentExecution
```

**Configuration Flow in RecSim**

Sources: [recsim/simulator/runner_lib.py:61-72](), [setup.py:32]()

## Gin Configuration Framework

The Gin configuration system provides the foundation for RecSim's parameter management. Classes and functions marked with the `@gin.configurable` decorator can have their parameters set through configuration files or command-line bindings.

### Configuration Loading Mechanism

The configuration loading process is handled by the `load_gin_configs` function, which processes both configuration files and parameter bindings:

```mermaid
flowchart TD
    MainScript["main.py execution"]
    FlagParsing["Command line flag parsing"]
    GinFilesFlag["--gin_files flag<br/>(list of .gin file paths)"]
    GinBindingsFlag["--gin_bindings flag<br/>(parameter overrides)"]
    
    LoadGinConfigs["load_gin_configs(gin_files, gin_bindings)"]
    ParseFunction["gin.parse_config_files_and_bindings()"]
    
    ConfigRegistry["Gin Configuration Registry"]
    ConfigurableClasses["@gin.configurable classes<br/>receive parameters"]
    
    MainScript --> FlagParsing
    FlagParsing --> GinFilesFlag
    FlagParsing --> GinBindingsFlag
    
    GinFilesFlag --> LoadGinConfigs
    GinBindingsFlag --> LoadGinConfigs
    
    LoadGinConfigs --> ParseFunction
    ParseFunction --> ConfigRegistry
    ConfigRegistry --> ConfigurableClasses
```

**Configuration Loading Flow**

The `load_gin_configs` function serves as the entry point for configuration processing, accepting lists of gin files and parameter bindings.

Sources: [recsim/simulator/runner_lib.py:61-72](), [recsim/simulator/runner_lib.py:49-55]()

## Command-Line Configuration Interface

RecSim provides several command-line flags for configuration management:

| Flag | Type | Purpose | Example |
|------|------|---------|---------|
| `--gin_files` | multi_string | Paths to .gin configuration files | `--gin_files="config1.gin,config2.gin"` |
| `--gin_bindings` | multi_string | Parameter override bindings | `--gin_bindings="Runner.max_steps_per_episode=100"` |
| `--base_dir` | string | Base directory for experiment outputs | `--base_dir="/tmp/recsim/experiment"` |
| `--agent_name` | string | Name of the agent to use | `--agent_name=full_slate_q` |
| `--environment_name` | string | Name of the environment | `--environment_name=interest_exploration` |

### Configuration Binding Syntax

Gin bindings use a hierarchical dot notation to specify parameter values for configurable classes:

```
# Format: ClassName.parameter_name=value
simulator.runner_lib.Runner.max_steps_per_episode=100
simulator.runner_lib.TrainRunner.num_iterations=10
simulator.runner_lib.TrainRunner.max_training_steps=100
```

Sources: [recsim/simulator/runner_lib.py:49-55](), [README.md:68-71]()

## Configurable Components Architecture

RecSim's core classes are made configurable through the `@gin.configurable` decorator, enabling parameter injection without code modification:

```mermaid
classDiagram
    class Runner {
        +@gin.configurable
        +max_steps_per_episode: int
        +checkpoint_file_prefix: str
        +__init__(base_dir, create_agent_fn, env, ...)
    }
    
    class TrainRunner {
        +@gin.configurable
        +max_training_steps: int
        +num_iterations: int
        +checkpoint_frequency: int
        +run_experiment()
    }
    
    class EvalRunner {
        +@gin.configurable
        +max_eval_episodes: int
        +test_mode: bool
        +min_interval_secs: int
        +run_experiment()
    }
    
    Runner <|-- TrainRunner
    Runner <|-- EvalRunner
    
    note for Runner "Base configurable runner class\nDefines common experiment parameters"
    note for TrainRunner "Training-specific configuration\nInherits base parameters"
    note for EvalRunner "Evaluation-specific configuration\nSupports continuous evaluation"
```

**Configurable Runner Class Hierarchy**

### Core Configurable Parameters

The main configurable components and their key parameters include:

**Runner Class Parameters:**
- `max_steps_per_episode`: Maximum steps before episode termination
- `checkpoint_file_prefix`: Prefix for checkpoint files
- `episode_log_file`: Path for episode logging

**TrainRunner Parameters:**
- `max_training_steps`: Maximum training steps per iteration
- `num_iterations`: Number of training iterations
- `checkpoint_frequency`: Frequency of checkpointing

**EvalRunner Parameters:**
- `max_eval_episodes`: Maximum episodes for evaluation
- `test_mode`: Whether to run in test mode
- `min_interval_secs`: Minimum interval between checkpoint checks

Sources: [recsim/simulator/runner_lib.py:74-95](), [recsim/simulator/runner_lib.py:354-371](), [recsim/simulator/runner_lib.py:410-427]()

## Configuration Integration Patterns

### Experiment Configuration Workflow

The typical configuration workflow follows this pattern:

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant Main as "main.py"
    participant Loader as "load_gin_configs"
    participant Gin as "Gin Framework"
    participant Runner as "Runner Classes"
    participant Components as "Agent/Environment"
    
    CLI ->> Main: Execute with flags
    Main ->> Loader: Call load_gin_configs(files, bindings)
    Loader ->> Gin: gin.parse_config_files_and_bindings()
    Gin ->> Gin: Register configurations
    
    Main ->> Runner: Instantiate configured Runner
    Runner ->> Gin: Request parameter values
    Gin -->> Runner: Return configured parameters
    
    Runner ->> Components: Create agent/environment
    Components ->> Gin: Request parameter values
    Gin -->> Components: Return configured parameters
    
    Runner ->> Runner: Execute experiment with configurations
```

**Configuration Application Sequence**

### Parameter Override Hierarchy

Configuration parameters follow a specific precedence order:

1. **Command-line gin_bindings** (highest priority)
2. **Gin configuration files** (specified order matters)
3. **Default parameter values** (in code, lowest priority)

This hierarchy allows for flexible configuration management where base configurations can be defined in files and specific experiments can override parameters via command-line bindings.

Sources: [recsim/simulator/runner_lib.py:61-72](), [README.md:63-72]()

## Configuration Examples

### Basic Training Configuration

A typical training experiment uses gin bindings to configure key parameters:

```bash
python main.py --logtostderr \
  --base_dir="/tmp/recsim/interest_exploration_full_slate_q" \
  --agent_name=full_slate_q \
  --environment_name=interest_exploration \
  --gin_bindings=simulator.runner_lib.Runner.max_steps_per_episode=100 \
  --gin_bindings=simulator.runner_lib.TrainRunner.num_iterations=10 \
  --gin_bindings=simulator.runner_lib.TrainRunner.max_training_steps=100
```

### Multi-Parameter Configuration

Complex experiments often require multiple parameter configurations:

```bash
--gin_bindings=simulator.runner_lib.Runner.max_steps_per_episode=27000
--gin_bindings=simulator.runner_lib.TrainRunner.num_iterations=100
--gin_bindings=simulator.runner_lib.TrainRunner.max_training_steps=250000
--gin_bindings=simulator.runner_lib.EvalRunner.max_eval_episodes=5
```

This approach enables reproducible experiments with version-controlled configuration parameters separate from the codebase.

Sources: [README.md:63-72]()

## Configuration System Dependencies

The configuration management system relies on several key dependencies:

| Dependency | Purpose | Integration Point |
|------------|---------|-------------------|
| `gin-config` | Core configuration framework | Parameter binding and injection |
| `absl-py` | Command-line flag processing | Flag definitions and parsing |
| `tensorflow` | Configuration persistence | Integration with TF logging and checkpointing |

The system integrates seamlessly with RecSim's experiment infrastructure, providing consistent parameter management across all components while maintaining separation of concerns between configuration and implementation.

Sources: [setup.py:29-37](), [recsim/simulator/runner_lib.py:25-26]()

---

# Page: Utilities and Helpers

# Utilities and Helpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/utils_test.py](recsim/utils_test.py)

</details>



This document covers the utility functions and helper classes used throughout RecSim to support common operations across agents, environments, and experiments. These utilities provide reusable functionality for data processing, metric aggregation, and system integration tasks.

For information about experiment orchestration and configuration, see [Configuration Management](#7.2). For details about the main experiment runner infrastructure, see [Runner Library](#7.1).

## Purpose and Scope

RecSim's utility module provides foundational helper functions that support the core simulation platform. These utilities handle common tasks such as:

- Metric aggregation and processing
- Data structure transformations  
- Mathematical operations for recommendation algorithms
- Integration helpers for external frameworks
- Common patterns used across multiple components

The utilities are designed to be lightweight, reusable, and compatible with RecSim's tensor-based architecture.

## Utility Categories

### Metric Aggregation Utilities

RecSim provides specialized functions for aggregating metrics from user interactions and system responses. These utilities are particularly important for tracking performance across different user clusters and content categories.

#### Video Cluster Metrics

The `aggregate_video_cluster_metrics` function processes user response data to maintain running totals of key metrics organized by content clusters.

**Function Signature and Behavior:**
- Processes response tuples containing click indicators, quality scores, and cluster identifiers
- Updates existing metric dictionaries with new interaction data
- Maintains separate counters for different cluster types
- Handles both clicked and non-clicked interactions

The function operates on response structures containing:
- `click`: Binary indicator of user engagement
- `quality`: Numerical quality score for content
- `cluster_id`: Identifier for content cluster assignment

**Metric Categories Tracked:**
- `impression`: Total number of content impressions
- `cluster_watch_count_cluster_X`: Click counts per specific cluster
- `cluster_watch_count_no_click`: Count of non-engagement interactions
- `quality`: Aggregate quality scores
- `click`: Total click count

Sources: [recsim/utils_test.py:26-51]()

## Utility Integration Architecture

### RecSim Component Integration

```mermaid
graph TB
    subgraph "RecSim Core Components"
        Agents["Recommendation Agents"]
        Environments["Simulation Environments"] 
        ChoiceModels["Choice Models"]
        Runners["Experiment Runners"]
    end
    
    subgraph "Utilities Module"
        MetricUtils["Metric Aggregation<br/>aggregate_video_cluster_metrics"]
        DataUtils["Data Processing Utilities"]
        MathUtils["Mathematical Helpers"]
        IntegrationUtils["Integration Helpers"]
    end
    
    subgraph "External Systems"
        TensorFlow["TensorFlow Operations"]
        Logging["Logging Systems"]
        Metrics["Metric Collection"]
    end
    
    Environments --> MetricUtils
    Agents --> DataUtils
    Runners --> MetricUtils
    ChoiceModels --> MathUtils
    
    MetricUtils --> Metrics
    DataUtils --> TensorFlow
    IntegrationUtils --> Logging
    
    MetricUtils --> Environments
    DataUtils --> Agents
```

This diagram shows how utility functions integrate with RecSim's core components. Metric aggregation utilities are primarily used by environments and runners to process user interaction data, while data processing utilities support agent operations.

Sources: [recsim/utils_test.py:20](), [recsim/utils_test.py:42]()

### Metric Processing Flow

```mermaid
graph LR
    subgraph "User Interaction Data"
        Responses["Response Tuples<br/>{click, quality, cluster_id}"]
        ExistingMetrics["Current Metrics Dictionary"]
    end
    
    subgraph "Utility Processing"
        AggregateFunction["aggregate_video_cluster_metrics()"]
        ProcessResponses["Process Response List"]
        UpdateCounters["Update Metric Counters"]
    end
    
    subgraph "Output Metrics"
        UpdatedMetrics["Updated Metrics Dictionary"]
        ClusterCounts["Cluster-specific Counts"]
        QualityScores["Aggregated Quality Scores"]
    end
    
    Responses --> AggregateFunction
    ExistingMetrics --> AggregateFunction
    
    AggregateFunction --> ProcessResponses
    ProcessResponses --> UpdateCounters
    
    UpdateCounters --> UpdatedMetrics
    UpdatedMetrics --> ClusterCounts
    UpdatedMetrics --> QualityScores
```

This diagram illustrates the data flow through the metric aggregation utility, showing how user response data is processed to maintain running statistics organized by content clusters.

Sources: [recsim/utils_test.py:33-41](), [recsim/utils_test.py:43-50]()

## Usage Patterns

### Metric Aggregation in Environments

The metric aggregation utilities are typically used within environment classes to track user interaction statistics over the course of a simulation. Environments collect response data from user choice models and use utilities to maintain running totals.

**Typical Integration Pattern:**
1. Environment executes recommendation step
2. User choice model generates response data
3. Utility function aggregates new responses with existing metrics
4. Updated metrics are logged or used for analysis

### Testing and Validation

The utility functions include comprehensive test coverage to ensure correct metric aggregation behavior. Test cases validate:
- Proper accumulation of different metric types
- Correct handling of cluster-specific counters
- Accurate processing of quality scores and engagement indicators

The test framework uses `collections.defaultdict` for metric storage and validates exact numerical results to ensure aggregation accuracy.

Sources: [recsim/utils_test.py:24-55]()

## Implementation Details

### Data Structures

Utility functions work with standard Python data structures optimized for RecSim's needs:

- **Metrics Dictionary**: Uses `collections.defaultdict(float)` for automatic initialization
- **Response Tuples**: Structured data containing user interaction details
- **NumPy Arrays**: Used for numerical data like quality scores and cluster identifiers

### TensorFlow Compatibility

The utilities are designed to work within RecSim's TensorFlow-based architecture, handling both eager execution and graph-based operations where appropriate.

Sources: [recsim/utils_test.py:18-21](), [recsim/utils_test.py:35-40]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)

</details>



This document provides guidance for contributors to the RecSim codebase, covering code structure, extension patterns, testing practices, and development workflows. It focuses on the technical architecture and concrete extension points that developers need to understand when contributing to or extending RecSim.

For legal framework and contribution process, see [Contributing Guidelines](#8.1). For comprehensive testing documentation, see [Testing Framework](#8.2). For hands-on learning resources, see [Tutorials and Examples](#8.3).

## Code Architecture Overview

RecSim follows a modular architecture with clear separation of concerns between simulation components. The codebase is organized around four main subsystems that can be extended independently.

### Core Simulation Components

```mermaid
graph TB
    subgraph "recsim/agent/"
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        DQNAgent["DQNAgentRecSim"]
        BanditAgent["AbstractClickBanditLayer"]
        GreedyAgent["GreedyPCTRAgent"]
    end
    
    subgraph "recsim/environments/"
        IEEnv["interest_exploration.py"]
        IEvEnv["interest_evolution.py"]
        Environment["environment.Environment"]
    end
    
    subgraph "recsim/simulator/"
        RunnerLib["runner_lib.py"]
        RecSimGym["recsim_gym.RecSimGymEnv"]
        EnvModule["environment.py"]
    end
    
    subgraph "recsim/choice_model/"
        AbstractChoice["AbstractChoiceModel"]
        MultinomialLogit["MultinomialLogitChoiceModel"]
        CascadeModel["CascadeChoiceModel"]
    end
    
    AbstractAgent --> DQNAgent
    AbstractAgent --> BanditAgent
    AbstractAgent --> GreedyAgent
    
    Environment --> IEEnv
    Environment --> IEvEnv
    
    RunnerLib --> RecSimGym
    RecSimGym --> Environment
    
    AbstractChoice --> MultinomialLogit
    AbstractChoice --> CascadeModel
```

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:1-920](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:1-923]()

### Extension Point Architecture

The RecSim platform provides several well-defined extension points where developers can add new functionality:

```mermaid
graph LR
    subgraph "Agent Extensions"
        AgentBase["AbstractEpisodicRecommenderAgent"]
        AgentLayers["Agent Layers"]
        CustomAgent["Custom Agents"]
    end
    
    subgraph "Environment Extensions"
        UserModel["AbstractUserModel"]
        DocSampler["AbstractDocumentSampler"]
        UserState["AbstractUserState"]
        Response["AbstractResponse"]
    end
    
    subgraph "Infrastructure Extensions"
        ChoiceModels["Choice Models"]
        RewardFunctions["Reward Functions"]
        Runners["Custom Runners"]
    end
    
    AgentBase --> AgentLayers
    AgentLayers --> CustomAgent
    
    UserModel --> UserState
    UserModel --> Response
    DocSampler --> UserModel
    
    ChoiceModels --> UserModel
    RewardFunctions --> Runners
```

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:28-33](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:28-35]()

## Agent Development Patterns

### Hierarchical Agent Architecture

RecSim implements a hierarchical agent layer system that enables modular composition of agent functionality. The base pattern follows this structure:

| Component | Base Class | Purpose |
|-----------|------------|---------|
| Core Agent | `AbstractEpisodicRecommenderAgent` | Main agent interface |
| Enhancement Layer | `AbstractHierarchicalLayer` | Feature injection and preprocessing |
| Statistics Layer | `ClusterClickStatsLayer` | Click/impression tracking |
| Bandit Layer | `AbstractClickBanditLayer` | Multi-armed bandit policies |

The hierarchical pattern allows agents to be composed like this:

```mermaid
graph TD
    Environment["Environment"] --> Layer1["ClusterClickStatsLayer"]
    Layer1 --> Layer2["AbstractClickBanditLayer"] 
    Layer2 --> BaseAgent1["GreedyClusterAgent[cluster_0]"]
    Layer2 --> BaseAgent2["GreedyClusterAgent[cluster_1]"]
    Layer2 --> BaseAgentN["GreedyClusterAgent[cluster_n]"]
    
    Layer1 --> ProcessedObs["Processed Observation"]
    ProcessedObs --> Layer2
    Layer2 --> Action["Selected Action"]
    Action --> Environment
```

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:564-594](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:750-776]()

### Agent Implementation Template

When developing new agents, follow this implementation pattern:

1. **Inherit from base class**: All agents must inherit from `AbstractEpisodicRecommenderAgent`
2. **Implement required methods**: The `step(reward, observation)` method is mandatory
3. **Handle observation spaces**: Validate observation and action spaces in `__init__`
4. **Return valid actions**: Actions must be lists of document indices

Example structure from the codebase:

```python
class CustomAgent(AbstractEpisodicRecommenderAgent):
  def __init__(self, observation_space, action_space):
    # Validation and setup
    super(CustomAgent, self).__init__(action_space)
    
  def step(self, reward, observation):
    # Agent logic
    return slate_of_document_indices
```

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:506-516](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:788-808]()

## Environment Development Patterns

### Environment Component Structure

Environment development requires implementing four core components with specific interfaces:

```mermaid
graph TB
    subgraph "Document Model"
        AbstractDoc["AbstractDocument"]
        DocSampler["AbstractDocumentSampler"]
        CustomDoc["LTSDocument"]
        CustomSampler["LTSDocumentSampler"]
    end
    
    subgraph "User Model"
        AbstractUser["AbstractUserModel"] 
        UserState["AbstractUserState"]
        UserSampler["AbstractUserSampler"]
        Response["AbstractResponse"]
    end
    
    subgraph "Environment Assembly"
        EnvClass["environment.Environment"]
        GymWrapper["recsim_gym.RecSimGymEnv"]
        RewardFunc["reward_function"]
    end
    
    AbstractDoc --> CustomDoc
    DocSampler --> CustomSampler
    CustomDoc --> CustomSampler
    
    AbstractUser --> UserState
    AbstractUser --> UserSampler
    AbstractUser --> Response
    
    CustomSampler --> EnvClass
    AbstractUser --> EnvClass
    EnvClass --> GymWrapper
    RewardFunc --> GymWrapper
```

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:140-205](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:537-715]()

### Required Implementation Methods

Each environment component must implement specific methods:

| Component | Required Methods | Purpose |
|-----------|------------------|---------|
| `AbstractDocument` | `create_observation()`, `observation_space()` | Document feature representation |
| `AbstractDocumentSampler` | `sample_document()` | Document generation |
| `AbstractUserState` | `create_observation()`, `observation_space()`, `score_document()` | User state and scoring |
| `AbstractUserModel` | `simulate_response()`, `update_state()`, `is_terminal()` | User behavior simulation |
| `AbstractResponse` | `create_observation()`, `response_space()` | User response format |

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:157-172](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:328-371]()

## Experiment Infrastructure

### Runner System Architecture

The experiment infrastructure centers around the `runner_lib` module which provides standardized experiment execution:

```mermaid
graph LR
    subgraph "Experiment Setup"
        Config["env_config dict"]
        CreateAgent["create_agent_fn"]
        CreateEnv["create_environment_fn"]
    end
    
    subgraph "Runner Types"
        TrainRunner["runner_lib.TrainRunner"]
        EvalRunner["runner_lib.EvalRunner"]
    end
    
    subgraph "Execution Loop"
        Episode["Episode Execution"]
        Logging["TensorBoard Logging"]
        Checkpoints["Model Checkpointing"]
    end
    
    Config --> TrainRunner
    CreateAgent --> TrainRunner
    CreateEnv --> TrainRunner
    
    Config --> EvalRunner
    CreateAgent --> EvalRunner
    CreateEnv --> EvalRunner
    
    TrainRunner --> Episode
    EvalRunner --> Episode
    Episode --> Logging
    Episode --> Checkpoints
```

Sources: [recsim/colab/RecSim_Overview.ipynb:129-157](), [recsim/colab/RecSim_Overview.ipynb:212-251]()

### Configuration Management

Experiments are configured through dictionary-based configuration with standard parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `slate_size` | int | Number of documents in recommendation slate |
| `num_candidates` | int | Size of candidate document corpus |
| `resample_documents` | bool | Whether to resample documents between steps |
| `seed` | int | Random seed for reproducibility |

Sources: [recsim/colab/RecSim_Overview.ipynb:166-191]()

## Testing and Validation Patterns

### Environment Validation

When developing custom environments, validate implementations using the provided patterns:

1. **Document sampling validation**: Test that `sample_document()` returns valid documents
2. **Observation space compliance**: Verify observations match declared spaces
3. **State transition consistency**: Ensure `update_state()` maintains valid states
4. **Terminal condition testing**: Validate `is_terminal()` behavior

### Agent Testing Patterns

Agent implementations should be tested for:

1. **Action validity**: Returned slates must contain valid document indices
2. **Observation handling**: Agents must handle all observation formats
3. **State management**: Proper handling of episode boundaries
4. **Performance metrics**: Baseline performance comparisons

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:254-260](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:677-731]()

## Tutorial Development System

The tutorial system uses Jupyter notebooks in the `recsim/colab/` directory to provide hands-on learning:

### Tutorial Architecture

```mermaid
graph TB
    subgraph "Tutorial Progression"
        Overview["RecSim_Overview.ipynb"]
        Environment["RecSim_Developing_an_Environment.ipynb"] 
        Agent["RecSim_Developing_an_Agent.ipynb"]
    end
    
    subgraph "Tutorial Content"
        SetupCells["Installation & Imports"]
        ConceptCells["Concept Explanations"]
        CodeCells["Implementation Examples"]
        InteractiveCells["Interactive Demonstrations"]
    end
    
    Overview --> Environment
    Environment --> Agent
    
    Overview --> SetupCells
    Environment --> ConceptCells
    Agent --> CodeCells
    Agent --> InteractiveCells
```

Sources: [recsim/colab/RecSim_Overview.ipynb:1-317](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:1-923](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:1-920]()

### Tutorial Standards

Each tutorial follows consistent patterns:

1. **Installation section**: Standardized pip install commands
2. **Import organization**: Separated generic and RecSim-specific imports  
3. **Concept progression**: Building from simple to complex examples
4. **Interactive validation**: Code cells that demonstrate functionality
5. **Visual outputs**: Plots and printed outputs showing results

The tutorial system serves both as documentation and as integration tests for the core functionality.

Sources: [recsim/colab/RecSim_Overview.ipynb:64-94](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:76-131]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document covers the legal framework, contribution process, and community guidelines for RecSim development. It establishes the requirements and procedures for submitting code, documentation, and other contributions to the RecSim project.

For information about testing practices and code quality standards, see [Testing Framework](#8.2). For hands-on development examples, see [Tutorials and Examples](#8.3).

## Legal Framework

### Apache License 2.0

RecSim is distributed under the Apache License 2.0, which governs how the software can be used, modified, and redistributed. The license provides broad permissions while maintaining copyright attribution requirements.

| License Component | Description |
|------------------|-------------|
| **Copyright Holder** | The RecSim Authors |
| **License Type** | Apache License Version 2.0 |
| **Permissions** | Use, reproduction, distribution, modification, private use |
| **Conditions** | Include copyright notice, include license text, state changes |
| **Limitations** | No warranty, no liability, no trademark use |

### Contributor License Agreement (CLA)

All contributions must be accompanied by a signed Contributor License Agreement. The CLA ensures that:

- Contributors retain copyright to their contributions
- Google receives permission to use and redistribute contributions
- The project maintains clear legal standing for all included code

Contributors must visit https://cla.developers.google.com/ to sign the CLA before their first contribution. The CLA typically only needs to be signed once across all Google projects.

**CLA Requirements Flow**

```mermaid
flowchart TD
    Contributor["Contributor"] --> CheckCLA["Check CLA Status"]
    CheckCLA --> HasCLA{"CLA Signed?"}
    HasCLA -->|Yes| SubmitPR["Submit Pull Request"]
    HasCLA -->|No| SignCLA["Sign CLA at cla.developers.google.com"]
    SignCLA --> SubmitPR
    SubmitPR --> Review["Code Review Process"]
    Review --> Merge["Merge to Repository"]
```

Sources: [CONTRIBUTING.md:6-16](), [LICENSE:1-1]()

## Contribution Process

### Code Review Requirements

All submissions require review through GitHub pull requests, including contributions from project members. This ensures code quality and maintains project consistency.

**Pull Request Workflow**

```mermaid
flowchart LR
    Fork["Fork Repository"] --> Clone["Clone Fork"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Code["Write Code"]
    Code --> Test["Run Tests"]
    Test --> Commit["Commit Changes"]
    Commit --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    PR --> Review["Code Review"]
    Review --> Changes{"Changes Requested?"}
    Changes -->|Yes| Code
    Changes -->|No| Approve["Approve PR"]
    Approve --> Merge["Merge to Main"]
```

### Submission Guidelines

| Requirement | Description |
|-------------|-------------|
| **CLA Signature** | Must be completed before first contribution |
| **Code Review** | All changes require review via GitHub pull requests |
| **Testing** | Contributions should include appropriate tests |
| **Documentation** | Code changes should update relevant documentation |
| **Commit Messages** | Clear, descriptive commit messages following project conventions |

Sources: [CONTRIBUTING.md:18-23]()

## Community Guidelines

RecSim follows Google's Open Source Community Guidelines, which establish standards for respectful and productive collaboration.

### Core Principles

The community guidelines emphasize:

- **Respectful Communication** - Professional, constructive interactions
- **Inclusive Environment** - Welcoming to contributors of all backgrounds
- **Collaborative Development** - Open discussion and shared decision-making
- **Quality Focus** - Commitment to maintaining high code and documentation standards

### Enforcement

Community guideline violations are handled according to Google's established procedures for open source projects. The guidelines provide a framework for addressing issues while maintaining a positive development environment.

**Contribution Integration Points**

```mermaid
graph TB
    subgraph "RecSim Repository Structure"
        Main["main branch"]
        CONTRIBUTING["CONTRIBUTING.md"]
        LICENSE["LICENSE"]
        README["README.md"]
    end
    
    subgraph "Development Infrastructure"
        Tests["Test Suite"]
        CI["Continuous Integration"]
        Docs["Documentation"]
        Tutorials["Colab Tutorials"]
    end
    
    subgraph "Core Components"
        Agents["recsim/agents/"]
        Environments["recsim/environments/"]
        Simulators["recsim/simulators/"]
        Utils["recsim/utils/"]
    end
    
    subgraph "External Systems"
        GitHub["GitHub Pull Requests"]
        CLA["Google CLA System"]
        Guidelines["Google Community Guidelines"]
    end
    
    CONTRIBUTING --> GitHub
    LICENSE --> CLA
    Main --> Tests
    Main --> CI
    Tests --> Agents
    Tests --> Environments
    Tests --> Simulators
    Tests --> Utils
    
    GitHub --> Main
    CLA --> GitHub
    Guidelines --> GitHub
```

Sources: [CONTRIBUTING.md:25-28]()

## Development Workflow Integration

### Repository Structure Considerations

When contributing to RecSim, developers work within the established codebase structure:

- **Agent Implementations** - Located in `recsim/agents/` with specific subdirectories for different agent types
- **Environment Definitions** - Found in `recsim/environments/` including IE and IEv environments  
- **Choice Models** - Implemented in `recsim/choice_model.py` and related files
- **Utility Functions** - Organized in `recsim/utils/` for shared functionality

### Testing Requirements

Contributions should include appropriate tests that integrate with the existing test framework. The testing infrastructure ensures that new code maintains compatibility with the simulation platform's core functionality.

### Documentation Standards

Code contributions should update relevant documentation, including:

- **Docstrings** - Following established patterns for classes and functions
- **README Updates** - When adding new functionality or dependencies
- **Tutorial Integration** - Ensuring examples remain current with code changes

**Code Contribution Flow**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Forked Repository"
    participant PR as "Pull Request"
    participant Review as "Code Reviewer"
    participant Main as "Main Repository"
    participant CI as "CI System"
    
    Dev->>Fork: "Push feature branch"
    Fork->>PR: "Create pull request"
    PR->>Review: "Request review"
    Review->>PR: "Provide feedback"
    PR->>CI: "Run automated tests"
    CI->>PR: "Report test results"
    Review->>PR: "Approve changes"
    PR->>Main: "Merge approved code"
    Main->>CI: "Trigger full test suite"
```

This workflow ensures that all contributions maintain the quality and compatibility standards required for the RecSim simulation platform while providing clear paths for community participation.

Sources: [CONTRIBUTING.md:1-29](), [LICENSE:1-204]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/agent_test.py](recsim/agent_test.py)
- [recsim/agents/bandits/algorithms_test.py](recsim/agents/bandits/algorithms_test.py)
- [recsim/agents/bandits/glm_algorithms_test.py](recsim/agents/bandits/glm_algorithms_test.py)

</details>



This document covers RecSim's testing framework and practices for ensuring code quality and reliability. The testing system provides comprehensive coverage of agents, environments, choice models, and infrastructure components through unit tests, integration tests, and parameterized test suites.

For information about contributing code and development guidelines, see [Contributing Guidelines](#8.1). For hands-on examples and tutorials, see [Tutorials and Examples](#8.3).

## Testing Architecture Overview

RecSim's testing framework is built on TensorFlow's testing infrastructure, which extends Python's unittest framework with ML-specific utilities and assertions.

### Testing Framework Structure

```mermaid
graph TB
    subgraph "Testing Infrastructure"
        TFTest["tf.test.TestCase"]
        Parameterized["@parameterized.named_parameters"]
        TestMain["tf.test.main()"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        ParameterizedTests["Parameterized Tests"]
        CompatibilityTests["Compatibility Tests"]
    end
    
    subgraph "Test Utilities"
        MockClasses["Mock/Dummy Classes"]
        TestHelpers["Test Helper Functions"]
        Assertions["Custom Assertions"]
    end
    
    subgraph "Component Tests"
        AgentTests["Agent Tests"]
        BanditTests["Bandit Algorithm Tests"]
        EnvironmentTests["Environment Tests"]
        ChoiceModelTests["Choice Model Tests"]
    end
    
    TFTest --> UnitTests
    TFTest --> IntegrationTests
    Parameterized --> ParameterizedTests
    TFTest --> CompatibilityTests
    
    MockClasses --> AgentTests
    MockClasses --> EnvironmentTests
    TestHelpers --> BanditTests
    Assertions --> AgentTests
    
    UnitTests --> AgentTests
    UnitTests --> BanditTests
    IntegrationTests --> CompatibilityTests
    ParameterizedTests --> CompatibilityTests
```

**Sources:** [recsim/agent_test.py:1-133](), [recsim/agents/bandits/algorithms_test.py:1-96](), [recsim/agents/bandits/glm_algorithms_test.py:1-95]()

## Test Organization Patterns

### Test Class Structure

RecSim follows a consistent pattern for organizing test classes, with each test class inheriting from `tf.test.TestCase` and implementing standard setup/teardown methods.

```mermaid
graph TB
    subgraph "Base Test Classes"
        TFTestCase["tf.test.TestCase"]
    end
    
    subgraph "Algorithm Test Classes"
        UCB1Test["UCB1Test"]
        KLUCBTest["KLUCBTest"]
        ThompsonSamplingTest["ThompsonSamplingTest"]
        UCBGLMTest["UCB_GLMTest"]
        GLMTSTest["GLM_TSTest"]
    end
    
    subgraph "Integration Test Classes"
        AgentTest["AgentTest"]
    end
    
    subgraph "Test Methods"
        SetUpMethod["setUp()"]
        TestMethods["test_*()"]
        HelperMethods["Helper Methods"]
    end
    
    TFTestCase --> UCB1Test
    TFTestCase --> KLUCBTest
    TFTestCase --> ThompsonSamplingTest
    TFTestCase --> UCBGLMTest
    TFTestCase --> GLMTSTest
    TFTestCase --> AgentTest
    
    UCB1Test --> SetUpMethod
    UCB1Test --> TestMethods
    AgentTest --> HelperMethods
```

**Sources:** [recsim/agents/bandits/algorithms_test.py:23-95](), [recsim/agents/bandits/glm_algorithms_test.py:24-94](), [recsim/agent_test.py:81-132]()

### Test File Naming Convention

| Component Type | Test File Pattern | Example |
|---------------|------------------|---------|
| Algorithm Tests | `*_test.py` | `algorithms_test.py` |
| Module Tests | `module_name_test.py` | `agent_test.py` |
| GLM Tests | `glm_*_test.py` | `glm_algorithms_test.py` |

## Common Testing Patterns

### Setup and Initialization

Test classes implement consistent setup patterns for initializing test subjects and dependencies:

```python
def setUp(self):
    super(UCB1Test, self).setUp()
    self._alg = algorithms.UCB1(2, {})
    self._alg.set_state(np.array([10, 10]), np.array([10, 0]))
```

**Sources:** [recsim/agents/bandits/algorithms_test.py:25-28]()

### Mock and Dummy Classes

RecSim uses dummy implementations for testing component interactions without full system complexity:

```mermaid
graph LR
    subgraph "Production Classes"
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        AbstractMultiUser["AbstractMultiUserEpisodicRecommenderAgent"]
        SingleUserEnv["SingleUserEnvironment"]
        MultiUserEnv["MultiUserEnvironment"]
    end
    
    subgraph "Test Dummy Classes"
        DummySingleAgent["DummySingleUserAgent"]
        DummyMultiAgent["DummyMultiUserAgent"]
        DummySingleEnv["DummySingleUserEnvironment"]
        DummyMultiEnv["DummyMultiUserEnvironment"]
    end
    
    AbstractAgent --> DummySingleAgent
    AbstractMultiUser --> DummyMultiAgent
    SingleUserEnv --> DummySingleEnv
    MultiUserEnv --> DummyMultiEnv
```

**Sources:** [recsim/agent_test.py:36-70]()

### Parameterized Testing

RecSim uses parameterized tests to verify behavior across multiple configurations:

| Test Parameter | Values | Purpose |
|---------------|--------|---------|
| `multiuser_env` | `True`, `False` | Test environment types |
| `multiuser_agent` | `True`, `False` | Test agent types |
| `should_succeed` | `True`, `False` | Expected compatibility |

**Sources:** [recsim/agent_test.py:86-91]()

## Assertion Patterns

### Numerical Assertions

RecSim tests use TensorFlow's enhanced assertion methods for robust numerical comparisons:

| Assertion Method | Purpose | Example Usage |
|-----------------|---------|---------------|
| `assertAlmostEqual` | Float comparison with tolerance | Comparing algorithm scores |
| `assertAllEqual` | Array equality | Verifying state updates |
| `assertLen` | Collection size verification | Checking arm counts |
| `assertLess` | Ordering verification | Bounds checking |

**Sources:** [recsim/agents/bandits/algorithms_test.py:32-33](), [recsim/agents/bandits/algorithms_test.py:81-82](), [recsim/agents/bandits/glm_algorithms_test.py:41](), [recsim/agents/bandits/glm_algorithms_test.py:65-66]()

### Error Testing

Tests verify error conditions using context managers:

```python
with self.assertRaises(ValueError):
    # Code that should raise ValueError
```

**Sources:** [recsim/agent_test.py:121-128]()

## Test Types and Coverage

### Unit Tests

Unit tests focus on individual algorithm components and methods:

```mermaid
graph TB
    subgraph "Bandit Algorithm Tests"
        UCB1Tests["UCB1 Algorithm Tests"]
        KLUCBTests["KLUCB Algorithm Tests"]
        TSTests["Thompson Sampling Tests"]
    end
    
    subgraph "GLM Algorithm Tests"
        UCBGLMTests["UCB_GLM Tests"]
        GLMTSTests["GLM_TS Tests"]
    end
    
    subgraph "Test Methods"
        ScoreTests["get_score() tests"]
        ArmTests["get_arm() tests"]
        UpdateTests["update() tests"]
        StateTests["State management tests"]
    end
    
    UCB1Tests --> ScoreTests
    UCB1Tests --> ArmTests
    KLUCBTests --> ScoreTests
    KLUCBTests --> ArmTests
    TSTests --> UpdateTests
    TSTests --> ScoreTests
    
    UCBGLMTests --> UpdateTests
    UCBGLMTests --> StateTests
    GLMTSTests --> ScoreTests
```

**Sources:** [recsim/agents/bandits/algorithms_test.py:30-91](), [recsim/agents/bandits/glm_algorithms_test.py:38-90]()

### Integration Tests

Integration tests verify component compatibility and system-level behavior:

- **Agent-Environment Compatibility**: Tests verify that single-user and multi-user agents work correctly with corresponding environment types
- **Configuration Integration**: Tests ensure proper integration with configuration systems
- **Runner Integration**: Tests verify compatibility with the training/evaluation runner system

**Sources:** [recsim/agent_test.py:92-128]()

### Algorithm Validation Tests

Algorithm tests verify mathematical correctness and learning behavior:

- **Score Calculation**: Verify confidence bounds and selection scores
- **Arm Selection**: Test optimal arm selection logic
- **Learning Dynamics**: Validate parameter updates and convergence
- **Initial Conditions**: Test behavior with minimal training data

**Sources:** [recsim/agents/bandits/algorithms_test.py:30-91](), [recsim/agents/bandits/glm_algorithms_test.py:56-90]()

## Test Execution Framework

### Test Discovery and Execution

RecSim uses TensorFlow's test runner for consistent test execution:

```python
if __name__ == '__main__':
    tf.test.main()
```

This pattern enables:
- Automatic test discovery
- Parallel test execution
- Integration with continuous integration systems
- Consistent reporting and logging

**Sources:** [recsim/agents/bandits/algorithms_test.py:94-95](), [recsim/agents/bandits/glm_algorithms_test.py:93-94](), [recsim/agent_test.py:131-132]()

### Test Environment Setup

Tests create isolated environments using temporary directories and mock configurations to ensure reproducible results without side effects.

**Sources:** [recsim/agent_test.py:107-119]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recsim/colab/RecSim_Developing_an_Agent.ipynb](recsim/colab/RecSim_Developing_an_Agent.ipynb)
- [recsim/colab/RecSim_Developing_an_Environment.ipynb](recsim/colab/RecSim_Developing_an_Environment.ipynb)
- [recsim/colab/RecSim_Overview.ipynb](recsim/colab/RecSim_Overview.ipynb)

</details>



This section provides comprehensive hands-on tutorials for learning RecSim development through interactive Colab notebooks. The tutorials cover the complete spectrum from basic usage to advanced customization, guiding users through environment development, agent implementation, and experimental workflows.

For information about the theoretical foundations and core concepts, see [Core Concepts](#3). For details about the agent architecture patterns demonstrated in these tutorials, see [Agents](#4). For environment implementation patterns, see [Environments](#5).

## Tutorial Overview

RecSim provides three main Colab notebooks that form a progressive learning path for platform mastery. These tutorials are designed to take users from basic simulation execution to advanced custom development.

```mermaid
graph TD
    Overview["RecSim_Overview.ipynb<br/>Basic Platform Usage"]
    Environment["RecSim_Developing_an_Environment.ipynb<br/>Custom Environment Creation"]
    Agent["RecSim_Developing_an_Agent.ipynb<br/>Agent Development Patterns"]
    
    Overview --> Environment
    Overview --> Agent
    Environment --> Agent
    
    Overview -.-> Training["Training & Evaluation"]
    Environment -.-> CustomEnv["Custom Simulations"]
    Agent -.-> HierarchicalAgents["Hierarchical Agents"]
```

**Tutorial Learning Progression**

| Tutorial | Prerequisites | Key Skills Gained | Target Audience |
|----------|---------------|-------------------|-----------------|
| Overview | Basic Python, ML concepts | Platform usage, experiment execution | All users |
| Environment Development | Overview completion | Custom simulation design | Researchers, domain experts |
| Agent Development | Overview completion | Algorithm implementation | ML engineers, researchers |

Sources: [recsim/colab/RecSim_Overview.ipynb:28-30](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:28-34](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:28-33]()

## RecSim Overview Tutorial

The overview tutorial introduces platform fundamentals through practical simulation execution using pre-built components.

### Core Components Demonstrated

```mermaid
graph LR
    subgraph "Tutorial Components"
        CreateAgent["create_agent()"]
        Environment["interest_evolution.create_environment()"]
        Agent["full_slate_q_agent.FullSlateQAgent"]
        TrainRunner["runner_lib.TrainRunner"]
        EvalRunner["runner_lib.EvalRunner"]
    end
    
    subgraph "Workflow"
        EnvConfig["env_config dict"]
        Training["Training Loop"]
        Evaluation["Evaluation Loop"]
        TensorBoard["TensorBoard Logging"]
    end
    
    CreateAgent --> Agent
    Environment --> Training
    Agent --> Training
    TrainRunner --> Training
    EvalRunner --> Evaluation
    Training --> TensorBoard
    Evaluation --> TensorBoard
```

**Key Learning Objectives:**
- Platform installation and setup
- Environment configuration patterns
- Agent instantiation through factory functions
- Training and evaluation workflows
- TensorBoard integration for metrics visualization

**Core Code Patterns:**

The tutorial demonstrates the standard RecSim experiment pattern:

1. **Environment Configuration**: [recsim/colab/RecSim_Overview.ipynb:174-190]()
2. **Agent Factory Function**: [recsim/colab/RecSim_Overview.ipynb:148-156]()
3. **Training Execution**: [recsim/colab/RecSim_Overview.ipynb:214-221]()
4. **Evaluation Execution**: [recsim/colab/RecSim_Overview.ipynb:244-250]()

Sources: [recsim/colab/RecSim_Overview.ipynb:40-61](), [recsim/colab/RecSim_Overview.ipynb:103-119](), [recsim/colab/RecSim_Overview.ipynb:129-221]()

## Environment Development Tutorial

The environment development tutorial teaches custom simulation creation through a complete "Long Term Satisfaction" (LTS) example modeling the tension between engaging but regretful content ("chocolate") versus beneficial but less engaging content ("kale").

### Environment Architecture Implementation

```mermaid
graph TD
    subgraph "Document Layer"
        LTSDocument["LTSDocument"]
        LTSDocumentSampler["LTSDocumentSampler"]
        AbstractDocument["document.AbstractDocument"]
        AbstractDocumentSampler["document.AbstractDocumentSampler"]
    end
    
    subgraph "User Layer"
        LTSUserState["LTSUserState"]
        LTSUserSampler["LTSStaticUserSampler"]
        LTSUserModel["LTSUserModel"]
        LTSResponse["LTSResponse"]
        AbstractUserState["user.AbstractUserState"]
        AbstractUserSampler["user.AbstractUserSampler"]
        AbstractUserModel["user.AbstractUserModel"]
        AbstractResponse["user.AbstractResponse"]
    end
    
    subgraph "Choice & Environment"
        ChoiceModel["MultinomialLogitChoiceModel"]
        Environment["environment.Environment"]
        RecSimGym["recsim_gym.RecSimGymEnv"]
    end
    
    LTSDocument --> AbstractDocument
    LTSDocumentSampler --> AbstractDocumentSampler
    LTSUserState --> AbstractUserState
    LTSUserSampler --> AbstractUserSampler
    LTSUserModel --> AbstractUserModel
    LTSResponse --> AbstractResponse
    
    LTSUserModel --> ChoiceModel
    LTSUserModel --> Environment
    LTSDocumentSampler --> Environment
    Environment --> RecSimGym
```

**Implementation Pattern Progression:**

1. **Document Model**: [recsim/colab/RecSim_Developing_an_Environment.ipynb:157-171]()
   - `LTSDocument` with kaleness feature
   - `observation_space()` and `create_observation()` methods

2. **Document Sampling**: [recsim/colab/RecSim_Developing_an_Environment.ipynb:194-204]()
   - `LTSDocumentSampler.sample_document()` implementation
   - Uniform kaleness distribution

3. **User State**: [recsim/colab/RecSim_Developing_an_Environment.ipynb:328-370]()
   - State variables: satisfaction, memory discount, sensitivity
   - `score_document()` for choice modeling

4. **User Sampling**: [recsim/colab/RecSim_Developing_an_Environment.ipynb:395-424]()
   - Static parameter sampling strategy
   - Bounded initial state generation

5. **Response Model**: [recsim/colab/RecSim_Developing_an_Environment.ipynb:504-527]()
   - Click and engagement observations
   - `response_space()` specification

6. **User Behavior**: [recsim/colab/RecSim_Developing_an_Environment.ipynb:599-623](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:646-661]()
   - `simulate_response()` with choice model integration
   - `update_state()` with satisfaction dynamics

Sources: [recsim/colab/RecSim_Developing_an_Environment.ipynb:140-205](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:279-424](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:537-715]()

## Agent Development Tutorial

The agent development tutorial covers recommendation algorithm implementation, from simple baseline agents to sophisticated hierarchical architectures using the interest exploration environment.

### Agent Architecture Patterns

```mermaid
graph TD
    subgraph "Base Agent Interface"
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        ObservationSpace["observation_space"]
        ActionSpace["action_space"]
        Step["step(reward, observation)"]
    end
    
    subgraph "Simple Agents"
        StaticAgent["StaticAgent"]
        GreedyCluster["GreedyClusterAgent"]
    end
    
    subgraph "Hierarchical Layers"
        ClusterStats["ClusterClickStatsLayer"]
        BanditLayer["AbstractClickBanditLayer"]
        BaseAgents["Base Agent List"]
    end
    
    subgraph "Data Flow"
        IEEnv["interest_exploration.create_environment()"]
        Observation["{'user': [], 'doc': {...}, 'response': {...}}"]
        Slate["[doc_index_0, doc_index_1, ...]"]
    end
    
    AbstractAgent --> StaticAgent
    AbstractAgent --> GreedyCluster
    
    ClusterStats --> BanditLayer
    BanditLayer --> BaseAgents
    BaseAgents --> GreedyCluster
    
    IEEnv --> Observation
    Observation --> Step
    Step --> Slate
```

**Key Implementation Patterns:**

1. **Basic Agent Structure**: [recsim/colab/RecSim_Developing_an_Agent.ipynb:506-515]()
   - Inheritance from `AbstractEpisodicRecommenderAgent`
   - Observation/action space validation
   - `step()` method returning slate indices

2. **Hierarchical Layer Composition**: [recsim/colab/RecSim_Developing_an_Agent.ipynb:727-730](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:858-862]()
   - `ClusterClickStatsLayer` for statistics tracking
   - `AbstractClickBanditLayer` for exploration policies
   - Functional composition of agent layers

3. **Cluster-Based Agents**: [recsim/colab/RecSim_Developing_an_Agent.ipynb:788-807]()
   - Document filtering by cluster ID
   - Quality-based ranking within clusters
   - Abstract action to concrete slate mapping

### Agent Data Flow

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Layer as "ClusterClickStatsLayer"
    participant Bandit as "AbstractClickBanditLayer"
    participant Base as "GreedyClusterAgent"
    
    Env->>Layer: "observation, reward"
    Layer->>Layer: "Update click statistics"
    Layer->>Bandit: "Enhanced observation"
    Bandit->>Base: "Select arm (cluster)"
    Base->>Base: "Filter docs by cluster"
    Base->>Base: "Rank by quality"
    Base->>Bandit: "Document indices"
    Bandit->>Layer: "Final slate"
    Layer->>Env: "Recommendation slate"
```

**Learning Progression:**

1. **Observation Structure Understanding**: [recsim/colab/RecSim_Developing_an_Agent.ipynb:187-255]()
   - User, document, and response observation formats
   - Gym space specifications

2. **Action Space Mechanics**: [recsim/colab/RecSim_Developing_an_Agent.ipynb:336-376]()
   - Slate as document index lists
   - Action space constraints

3. **Enhancement Layer Usage**: [recsim/colab/RecSim_Developing_an_Agent.ipynb:603-741]()
   - Statistics injection patterns
   - Observation space modification

4. **Multi-Armed Bandit Integration**: [recsim/colab/RecSim_Developing_an_Agent.ipynb:750-873]()
   - Base agent as arms
   - Policy mixing for exploration

Sources: [recsim/colab/RecSim_Developing_an_Agent.ipynb:42-51](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:187-376](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:564-873]()

## Tutorial Integration and Usage Patterns

### Development Workflow Integration

```mermaid
graph LR
    subgraph "Tutorial Concepts"
        T1["Overview Tutorial<br/>Basic Usage"]
        T2["Environment Tutorial<br/>Custom Simulations"]
        T3["Agent Tutorial<br/>Algorithm Development"]
    end
    
    subgraph "Real Development"
        CustomEnv["Custom Environment"]
        CustomAgent["Custom Agent"]
        Experiment["Full Experiment"]
    end
    
    subgraph "Supporting Infrastructure"
        RunnerLib["runner_lib patterns"]
        GinConfig["Configuration management"]
        TensorBoard["Metrics & Logging"]
    end
    
    T1 --> RunnerLib
    T2 --> CustomEnv
    T3 --> CustomAgent
    
    CustomEnv --> Experiment
    CustomAgent --> Experiment
    RunnerLib --> Experiment
    GinConfig --> Experiment
    TensorBoard --> Experiment
```

**Common Development Patterns:**

1. **Environment Factory Functions**: Following the pattern established in [recsim/colab/RecSim_Overview.ipynb:217]()
2. **Agent Factory Functions**: Using the signature from [recsim/colab/RecSim_Overview.ipynb:148]()
3. **Hierarchical Agent Composition**: Building complex agents through layer stacking as shown in [recsim/colab/RecSim_Developing_an_Agent.ipynb:858-862]()
4. **Gym Environment Wrapping**: Creating gym-compatible environments via [recsim/colab/RecSim_Developing_an_Environment.ipynb:810]()

### Prerequisites and Dependencies

**Tutorial Prerequisites:**
- Python 3.x with NumPy, SciPy, Matplotlib
- Basic understanding of reinforcement learning concepts
- Familiarity with OpenAI Gym interface patterns

**Code Dependencies Introduced:**
- `recsim.environments.interest_evolution` and `recsim.environments.interest_exploration`
- `recsim.agents.full_slate_q_agent.FullSlateQAgent`
- `recsim.agents.layers.cluster_click_statistics.ClusterClickStatsLayer`
- `recsim.agents.layers.abstract_click_bandit.AbstractClickBanditLayer`
- `recsim.simulator.runner_lib.TrainRunner` and `recsim.simulator.runner_lib.EvalRunner`

Sources: [recsim/colab/RecSim_Overview.ipynb:91-114](), [recsim/colab/RecSim_Developing_an_Environment.ipynb:125-130](), [recsim/colab/RecSim_Developing_an_Agent.ipynb:100-114]()