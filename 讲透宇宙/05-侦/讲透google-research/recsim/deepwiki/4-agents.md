<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 4 Agents · fetched 2026-11-24 -->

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

