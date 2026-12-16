<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 5 Environments · fetched 2026-11-24 -->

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

