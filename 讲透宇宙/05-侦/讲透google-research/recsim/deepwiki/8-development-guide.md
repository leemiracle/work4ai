<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 8 Development Guide · fetched 2026-11-24 -->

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

