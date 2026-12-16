<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 7 Example Applications · fetched 2026-11-13 -->

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cartpole/train_ppo.py](examples/cartpole/train_ppo.py)
- [examples/mpe/train_ppo.py](examples/mpe/train_ppo.py)
- [examples/nlp/README.md](examples/nlp/README.md)
- [examples/nlp/ds_config.json](examples/nlp/ds_config.json)
- [examples/nlp/eval_ds_config.json](examples/nlp/eval_ds_config.json)
- [examples/nlp/nlp_ppo.yaml](examples/nlp/nlp_ppo.yaml)
- [examples/nlp/nlp_ppo_ds.yaml](examples/nlp/nlp_ppo_ds.yaml)
- [examples/nlp/train_ppo.py](examples/nlp/train_ppo.py)
- [openrl/envs/vec_env/__init__.py](openrl/envs/vec_env/__init__.py)
- [openrl/runners/common/base_agent.py](openrl/runners/common/base_agent.py)
- [openrl/utils/type_aliases.py](openrl/utils/type_aliases.py)

</details>



This document showcases practical examples of using the OpenRL framework for various reinforcement learning tasks. It demonstrates how to set up, train, and evaluate agents across different environments, including classic control problems, natural language processing tasks, and multi-agent scenarios.

For information about environment registration and configuration, see [Environment System](#2). For details on specific algorithms, see [Agents and Algorithms](#3).

## Common Application Structure

All OpenRL applications follow a similar high-level structure, regardless of the specific domain:

```mermaid
flowchart TD
    A["Environment Creation"] --> B["Neural Network Setup"]
    B --> C["Agent Initialization"]
    C --> D["Training Phase"]
    D --> E["Model Saving"]
    E --> F["Evaluation Phase"]
```

Let's explore this structure through concrete examples.

## Classic Control Example: CartPole

The CartPole example demonstrates training an agent for a simple classic control task using the Proximal Policy Optimization (PPO) algorithm.

```mermaid
flowchart TD
    subgraph "CartPole Training Process"
        A["make('CartPole-v1', env_num=9)"] --> B["Net(env, cfg)"]
        B --> C["Agent(net, use_wandb=True)"]
        C --> D["agent.train(total_time_steps=20000)"]
        D --> E["Environment Close"]
    end
    
    subgraph "CartPole Evaluation"
        F["make('CartPole-v1', render_mode)"] --> G["agent.set_env(env)"]
        G --> H["env.reset()"]
        H --> I["Evaluation Loop"]
        I -->|"agent.act(obs)"| J["env.step(action)"]
        J -->|"New Observation"| I
    end
    
    E -.-> G
```

### Implementation Details

The training process for CartPole includes:

1. Creating multiple parallel environments (9 instances)
2. Setting up a neural network with default architecture for the environment
3. Training for 20,000 timesteps with WandB logging

```python
# Create environment with 9 parallel instances
env = make("CartPole-v1", env_num=9)

# Create neural network and agent
net = Net(env, cfg=cfg)
agent = Agent(net, use_wandb=True, project_name="CartPole-v1")

# Train and save
agent.train(total_time_steps=20000)
```

The evaluation process demonstrates how to load the trained agent and test it in the environment:

```python
# Create environment for evaluation (with optional rendering)
env = make("CartPole-v1", render_mode=render_mode, env_num=9, asynchronous=True)
agent.set_env(env)

# Run evaluation loop
obs, info = env.reset()
while not np.any(done):
    action, _ = agent.act(obs, deterministic=True)
    obs, r, done, info = env.step(action)
```

Sources: [examples/cartpole/train_ppo.py:11-29](), [examples/cartpole/train_ppo.py:32-51]()

## NLP Training Example: Dialog Generation

OpenRL supports training language models using reinforcement learning. This example demonstrates how to train a GPT-2 model on a dialog task using PPO.

```mermaid
flowchart TD
    subgraph "NLP Training Pipeline"
        A["Configuration Setup"] --> B{"DeepSpeed?"}
        B -->|"Yes"| C1["Add DeepSpeed Config"]
        B -->|"No"| C2["Standard Config"]
        
        C1 --> D["make('daily_dialog', env_num=5)"]
        C2 --> D
        
        D --> E["Create Policy & Value Networks"]
        E --> F["Agent Initialization"]
        F --> G["agent.train(total_time_steps=100000)"]
        G --> H["agent.save('./ppo_agent')"]
    end
    
    H --> I["chat.py: Interactive Dialog"]
```

### Training Configuration

The NLP example uses specialized components:

1. Dialog environment (`daily_dialog`)
2. Custom policy and value networks for language models:
   - `PolicyNetworkGPT` for generating responses
   - `ValueNetworkGPT` for evaluating state value

3. Configuration via YAML files:
   - Standard configuration (`nlp_ppo.yaml`)
   - DeepSpeed-enabled configuration (`nlp_ppo_ds.yaml`)

The training code sets up these components:

```python
# Create environment
env = make("daily_dialog", env_num=env_num, asynchronous=True, cfg=cfg)

# Create specialized networks for NLP
model_dict = {"policy": PolicyNetwork, "critic": ValueNetwork}
net = Net(env, device="cuda", cfg=cfg, model_dict=model_dict)

# Initialize and train agent
agent = Agent(net, use_wandb=True)
agent.train(total_time_steps=100000)
agent.save("./ppo_agent")
```

### DeepSpeed Integration

For better performance on large language models, OpenRL integrates with DeepSpeed, which provides:

- Model parallelism
- Optimizer state partitioning
- Gradient accumulation
- Mixed precision training

The configuration in `nlp_ppo_ds.yaml` includes:

```yaml
use_deepspeed: true
use_fp16: false
use_offload: false
deepspeed_config: ds_config.json
```

To run with DeepSpeed:

```bash
deepspeed train_ppo.py --config nlp_ppo_ds.yaml
```

### Reward Configuration for NLP

The NLP training uses a specialized reward system defined in the configuration:

```yaml
reward_class: 
  id: "NLPReward"
  args: {
    "ref_model": "rajkumarrrk/gpt2-fine-tuned-on-daily-dialog",
    "intent_model": "rajkumarrrk/roberta-daily-dialog-intent-classifier",
  }
```

This reward module evaluates the quality of generated responses based on reference models.

Sources: [examples/nlp/train_ppo.py:11-42](), [examples/nlp/nlp_ppo.yaml:1-28](), [examples/nlp/nlp_ppo_ds.yaml:1-36](), [examples/nlp/README.md:1-25]()

## Multi-Agent Training Example: MPE

OpenRL supports multi-agent reinforcement learning through environments like Multi-agent Particle Environment (MPE).

```mermaid
flowchart TD
    subgraph "Multi-Agent Training"
        A["make('simple_spread', env_num=100)"] --> B["Net(env, cfg, device='cuda')"]
        B --> C["Agent(net, use_wandb=True)"]
        C --> D["agent.train(total_time_steps=5000000)"]
        D --> E["agent.save('./ppo_agent/')"]
    end
    
    subgraph "Multi-Agent Evaluation"
        F["make('simple_spread', render_mode)"] --> G["agent.load('./ppo_agent/')"]
        G --> H["agent.set_env(env)"]
        H --> I["env.reset(seed=0)"]
        I --> J["Evaluation Loop"]
        J -->|"agent.act(obs)"| K["env.step(action)"]
        K -->|"New Observations"| J
    end
    
    E -.-> G
```

### Implementation Details

The multi-agent training process uses a larger number of parallel environments (100) and trains for more steps (5 million) due to the complexity of multi-agent coordination:

```python
# Create multi-agent environment
env_num = 100
env = make("simple_spread", env_num=env_num, asynchronous=True)

# Set up network and agent
net = Net(env, cfg=cfg, device="cuda")
agent = Agent(net, use_wandb=True)

# Train for longer due to complexity
agent.train(total_time_steps=5000000)
agent.save("./ppo_agent/")
```

For evaluation, the agent is tested in a rendering environment to visualize the learned coordination behavior:

```python
# Create rendering environment
render_model = "group_human"
env = make("simple_spread", render_mode=render_model, env_num=env_num)

# Load and setup agent
agent.load("./ppo_agent/")
agent.set_env(env)

# Evaluate
obs, info = env.reset(seed=0)
while not np.any(done):
    action, _ = agent.act(obs, deterministic=True)
    obs, r, done, info = env.step(action)
```

Sources: [examples/mpe/train_ppo.py:11-29](), [examples/mpe/train_ppo.py:32-52]()

## Common Patterns Across Examples

All example applications in OpenRL follow these common patterns:

| Stage | Common Pattern | Customization Options |
|-------|----------------|------------------------|
| Environment Creation | `make(env_id, env_num, asynchronous)` | Environment-specific args, rendering options |
| Network Setup | `Net(env, cfg, device)` | Custom network architectures via `model_dict` |
| Agent Creation | `Agent(net, use_wandb)` | Project naming, algorithm-specific options |
| Training | `agent.train(total_time_steps)` | Learning rates, batch sizes via config |
| Evaluation | `agent.act(obs, deterministic=True)` | Rendering modes, evaluation metrics |

The OpenRL framework provides a consistent API across different domains, making it easy to adapt solutions from one domain to another.

---

