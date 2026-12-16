<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 3 Core Concepts · fetched 2026-11-24 -->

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

