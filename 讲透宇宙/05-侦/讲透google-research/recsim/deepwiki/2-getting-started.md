<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 2 Getting Started · fetched 2026-11-24 -->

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

