<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 3 Main Training Loop · fetched 2026-12-07 -->

# Main Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



The main training loop in [main.py]() serves as the orchestration layer for the entire SAC training process. This module coordinates environment interaction, agent action selection, experience storage, parameter updates, and performance logging. It implements the outer control flow that drives the learning process from initialization through termination.

For detailed information about specific argument configurations and SAC variants, see [Configuration and Variants](#8). For implementation details of the SAC agent's internal update mechanisms, see [SAC Agent](#4).

## Overview

The [main.py]() file implements a standard off-policy reinforcement learning training loop with the following responsibilities:

- **Initialization**: Parse command-line arguments, create the Gym environment, instantiate the SAC agent and replay memory, set up TensorBoard logging
- **Experience Collection**: Interact with the environment to collect state transitions and store them in replay memory
- **Learning**: Sample batches from replay memory and trigger agent parameter updates
- **Evaluation**: Periodically evaluate the current policy's performance without exploration
- **Logging**: Track training metrics and evaluation results via TensorBoard

The training loop continues until `total_numsteps` exceeds `args.num_steps` (default: 1,000,000 steps).

Sources: [main.py:1-143]()

## System Architecture

### Component Instantiation and Dependencies

```mermaid
graph TB
    subgraph "Command-Line Interface"
        Parser["argparse.ArgumentParser<br/>(main.py:11)"]
        Args["args<br/>(main.py:47)"]
    end
    
    subgraph "External Systems"
        GymEnv["gym.make(args.env_name)<br/>env variable<br/>(main.py:51)"]
        TBWriter["SummaryWriter<br/>writer variable<br/>(main.py:62-63)"]
    end
    
    subgraph "Core RL Components"
        SACAgent["SAC(obs_dim, action_space, args)<br/>agent variable<br/>(main.py:59)"]
        Memory["ReplayMemory(replay_size, seed)<br/>memory variable<br/>(main.py:66)"]
    end
    
    subgraph "Random Seeds"
        Seeds["torch.manual_seed<br/>np.random.seed<br/>env.seed<br/>(main.py:52-56)"]
    end
    
    Parser -->|"parse_args()"| Args
    Args -->|"env_name, seed"| GymEnv
    Args -->|"all hyperparameters"| SACAgent
    Args -->|"replay_size, seed"| Memory
    Args -->|"seed"| Seeds
    Args -->|"env_name, policy, etc."| TBWriter
    
    Seeds -.->|"initialize"| GymEnv
    Seeds -.->|"initialize"| Memory
```

**Diagram: Component Creation Flow in main.py**

This diagram maps the initialization sequence in [main.py]() to specific code entities. The `parser` object ([main.py:11]()) processes command-line arguments into an `args` namespace ([main.py:47]()), which then configures all major components: the `env` Gym environment ([main.py:51]()), the `agent` SAC instance ([main.py:59]()), the `memory` replay buffer ([main.py:66]()), and the `writer` TensorBoard logger ([main.py:62-63]()).

Sources: [main.py:11-66]()

### Training Loop Structure

```mermaid
graph TB
    Start["Program Start"] --> Init["Initialization Phase<br/>(main.py:11-66)"]
    
    Init --> LoopVars["total_numsteps = 0<br/>updates = 0<br/>(main.py:69-70)"]
    
    LoopVars --> EpisodeLoop["for i_episode in itertools.count(1):<br/>(main.py:72)"]
    
    EpisodeLoop --> ResetEnv["state = env.reset()<br/>episode_reward = 0<br/>episode_steps = 0<br/>(main.py:73-76)"]
    
    ResetEnv --> StepLoop["while not done:<br/>(main.py:78)"]
    
    StepLoop --> ActionSelect{"total_numsteps < start_steps?<br/>(main.py:79)"}
    
    ActionSelect -->|"Yes"| RandomAction["action = env.action_space.sample()<br/>(main.py:80)"]
    ActionSelect -->|"No"| PolicyAction["action = agent.select_action(state)<br/>(main.py:82)"]
    
    RandomAction --> CheckMemory{"len(memory) > batch_size?<br/>(main.py:84)"}
    PolicyAction --> CheckMemory
    
    CheckMemory -->|"Yes"| UpdateLoop["for i in range(updates_per_step):<br/>(main.py:86)"]
    CheckMemory -->|"No"| EnvStep
    
    UpdateLoop --> AgentUpdate["agent.update_parameters<br/>(memory, batch_size, updates)<br/>(main.py:88)"]
    AgentUpdate --> LogLosses["writer.add_scalar(...)<br/>(main.py:90-94)"]
    LogLosses --> IncrementUpdates["updates += 1<br/>(main.py:95)"]
    IncrementUpdates --> EnvStep
    
    EnvStep["next_state, reward, done, _ = env.step(action)<br/>(main.py:97)"]
    EnvStep --> MemoryPush["memory.push(state, action, reward, next_state, mask)<br/>(main.py:106)"]
    
    MemoryPush --> UpdateCounters["episode_steps += 1<br/>total_numsteps += 1<br/>episode_reward += reward<br/>(main.py:98-100)"]
    
    UpdateCounters --> UpdateState["state = next_state<br/>(main.py:108)"]
    UpdateState --> StepLoop
    
    StepLoop --> CheckTermination{"total_numsteps > num_steps?<br/>(main.py:110)"}
    
    CheckTermination -->|"Yes"| End["break<br/>(main.py:111)"]
    CheckTermination -->|"No"| LogEpisode["writer.add_scalar('reward/train', ...)<br/>(main.py:113)"]
    
    LogEpisode --> CheckEval{"i_episode % 10 == 0 and args.eval?<br/>(main.py:116)"}
    
    CheckEval -->|"Yes"| EvalLoop["Evaluation Loop<br/>(main.py:119-135)"]
    CheckEval -->|"No"| EpisodeLoop
    
    EvalLoop --> EpisodeLoop
    
    End --> CloseEnv["env.close()<br/>(main.py:141)"]
```

**Diagram: Complete Training Loop Control Flow**

This flowchart illustrates the nested loop structure in [main.py](), showing the episode loop ([main.py:72]()), step loop ([main.py:78]()), and update loop ([main.py:86]()). Key decision points include the random exploration phase ([main.py:79]()), memory size check ([main.py:84]()), termination condition ([main.py:110]()), and evaluation trigger ([main.py:116]()).

Sources: [main.py:68-141]()

## Training Phases

The training loop operates in two distinct phases based on `total_numsteps`:

### Phase 1: Random Exploration (Steps 0 to `start_steps`)

During the first `args.start_steps` steps (default: 10,000), actions are sampled uniformly from the environment's action space to provide diverse initial experiences:

```python
if args.start_steps > total_numsteps:
    action = env.action_space.sample()  # Sample random action
```

This phase populates the replay buffer with exploratory data before policy-guided learning begins. The agent's parameters are still updated during this phase if `len(memory) > args.batch_size`.

Sources: [main.py:79-80]()

### Phase 2: Policy-Guided Exploration (Steps `start_steps` to `num_steps`)

After the initial exploration phase, actions are selected by the SAC agent's policy:

```python
else:
    action = agent.select_action(state)  # Sample action from policy
```

The `select_action()` method uses the current policy network to produce actions with exploration noise (for Gaussian policies) or deterministically (for evaluation).

Sources: [main.py:81-82]()

## Core Training Loop Components

### Episode Loop

The outer loop iterates over episodes using `itertools.count(1)`, which generates an infinite sequence starting from 1. Each episode begins with `env.reset()` and continues until the environment signals `done` or `total_numsteps` exceeds `args.num_steps`:

| Variable | Purpose | Initialization |
|----------|---------|----------------|
| `i_episode` | Episode counter | `itertools.count(1)` |
| `episode_reward` | Cumulative reward for current episode | 0.0 |
| `episode_steps` | Steps taken in current episode | 0 |
| `state` | Current environment state | `env.reset()` |

Sources: [main.py:72-76]()

### Step Loop

Within each episode, a `while not done` loop executes environment steps:

1. **Action Selection**: Choose action via random sampling or policy
2. **Parameter Updates**: If memory contains enough samples, update agent parameters `updates_per_step` times
3. **Environment Step**: Execute action and receive next state, reward, and done signal
4. **Memory Storage**: Store transition in replay buffer
5. **State Update**: Set `state = next_state` for next iteration

Sources: [main.py:78-108]()

### Update Loop

The parameter update loop executes `args.updates_per_step` times (default: 1) per environment step, but only when `len(memory) > args.batch_size`:

```mermaid
sequenceDiagram
    participant Main as "main.py:86-95"
    participant Agent as "agent.update_parameters()"
    participant Memory as "memory variable"
    participant Writer as "writer variable"
    
    Main->>Memory: "Sample batch_size experiences"
    Memory-->>Agent: "Batch of transitions"
    Agent->>Agent: "Compute losses and update networks"
    Agent-->>Main: "critic_1_loss, critic_2_loss, policy_loss, ent_loss, alpha"
    Main->>Writer: "add_scalar('loss/critic_1', critic_1_loss, updates)"
    Main->>Writer: "add_scalar('loss/critic_2', critic_2_loss, updates)"
    Main->>Writer: "add_scalar('loss/policy', policy_loss, updates)"
    Main->>Writer: "add_scalar('loss/entropy_loss', ent_loss, updates)"
    Main->>Writer: "add_scalar('entropy_temprature/alpha', alpha, updates)"
    Main->>Main: "updates += 1"
```

**Diagram: Parameter Update and Logging Sequence**

The update loop in [main.py:86-95]() samples a batch from `memory`, calls `agent.update_parameters()`, receives loss values, logs them to `writer`, and increments the `updates` counter. This sequence repeats `updates_per_step` times per environment step.

Sources: [main.py:84-95]()

## Experience Storage

After each environment step, a transition tuple is stored in the replay buffer:

```python
memory.push(state, action, reward, next_state, mask)
```

The `mask` variable implements a special handling for time limit terminations:

```python
mask = 1 if episode_steps == env._max_episode_steps else float(not done)
```

This follows the Spinning Up implementation to distinguish between "true" terminal states and artificial terminations due to time limits. When an episode ends due to time limits (`episode_steps == env._max_episode_steps`), `mask=1` signals to the agent that this is not a terminal state for value function updates.

Sources: [main.py:102-106]()

## Global Counters

The training loop maintains several global counters:

| Counter | Scope | Purpose | Incremented At |
|---------|-------|---------|----------------|
| `total_numsteps` | Entire training run | Total environment steps across all episodes | After each `env.step()` ([main.py:99]()) |
| `updates` | Entire training run | Number of gradient updates performed | After each `update_parameters()` call ([main.py:95]()) |
| `episode_steps` | Single episode | Steps in current episode | After each `env.step()` ([main.py:98]()) |
| `episode_reward` | Single episode | Cumulative reward in current episode | After each `env.step()` ([main.py:100]()) |
| `i_episode` | Entire training run | Episode number | Automatically by `itertools.count()` |

The training terminates when `total_numsteps > args.num_steps`, checked at [main.py:110]().

Sources: [main.py:69-70, 72, 73-74, 98-100, 110]()

## Logging Strategy

The training loop logs metrics to TensorBoard through the `writer` variable:

### Training Metrics (Logged Every Episode)

- `reward/train`: Episode reward, logged after each episode completes ([main.py:113]())
- Printed to console: Episode number, total steps, episode steps, and reward ([main.py:114]())

### Loss Metrics (Logged Every Update)

When `len(memory) > args.batch_size`, losses are logged after each `update_parameters()` call:

- `loss/critic_1`: Critic network 1 loss ([main.py:90]())
- `loss/critic_2`: Critic network 2 loss ([main.py:91]())
- `loss/policy`: Policy network loss ([main.py:92]())
- `loss/entropy_loss`: Entropy tuning loss (if `automatic_entropy_tuning=True`) ([main.py:93]())
- `entropy_temprature/alpha`: Current alpha value ([main.py:94]())

### Evaluation Metrics (Logged Every 10 Episodes)

When `i_episode % 10 == 0` and `args.eval=True`, the agent is evaluated for 10 episodes without exploration, and the average reward is logged as `avg_reward/test` ([main.py:116-135]()).

Sources: [main.py:90-94, 113, 135]()

## Evaluation Protocol

The evaluation procedure at [main.py:116-139]() differs from training in several key ways:

| Aspect | Training | Evaluation |
|--------|----------|------------|
| Action Selection | `agent.select_action(state)` | `agent.select_action(state, evaluate=True)` |
| Exploration | Stochastic (for Gaussian policy) | Deterministic (mean action) |
| Memory Storage | Yes (`memory.push()`) | No |
| Parameter Updates | Yes (if conditions met) | No |
| Number of Episodes | Until `total_numsteps > num_steps` | Fixed 10 episodes |
| Metric Logged | `reward/train` per episode | `avg_reward/test` (average over 10) |

The `evaluate=True` parameter passed to `select_action()` at [main.py:124]() signals the agent to use deterministic action selection (mean of Gaussian policy or direct deterministic output).

Sources: [main.py:116-139]()

## TensorBoard Writer Initialization

The TensorBoard `SummaryWriter` is initialized with a timestamped directory name that includes key configuration information:

```python
writer = SummaryWriter('runs/{}_SAC_{}_{}_{}'.format(
    datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S"), 
    args.env_name,
    args.policy, 
    "autotune" if args.automatic_entropy_tuning else ""))
```

This creates a log directory path like: `runs/2024-01-15_14-30-45_SAC_HalfCheetah-v2_Gaussian_autotune/`

The directory name encodes:
- Timestamp for run identification
- Environment name
- Policy type (Gaussian or Deterministic)
- Whether automatic entropy tuning is enabled

Sources: [main.py:61-63]()

## Relationship to Other Components

```mermaid
graph LR
    MainLoop["main.py<br/>Training Loop"]
    
    subgraph "Instantiated Objects"
        EnvObj["env<br/>(Gym environment)"]
        AgentObj["agent<br/>(SAC instance)"]
        MemoryObj["memory<br/>(ReplayMemory instance)"]
        WriterObj["writer<br/>(SummaryWriter instance)"]
    end
    
    subgraph "Calls to Other Modules"
        SelectAction["agent.select_action(state)<br/>(main.py:82, 124)"]
        UpdateParams["agent.update_parameters(memory, batch_size, updates)<br/>(main.py:88)"]
        MemPush["memory.push(state, action, reward, next_state, mask)<br/>(main.py:106)"]
        TBLog["writer.add_scalar(...)<br/>(main.py:90-94, 113, 135)"]
    end
    
    MainLoop -->|"creates"| EnvObj
    MainLoop -->|"creates"| AgentObj
    MainLoop -->|"creates"| MemoryObj
    MainLoop -->|"creates"| WriterObj
    
    MainLoop -->|"invokes"| SelectAction
    MainLoop -->|"invokes"| UpdateParams
    MainLoop -->|"invokes"| MemPush
    MainLoop -->|"invokes"| TBLog
    
    SelectAction -.->|"defined in"| AgentObj
    UpdateParams -.->|"defined in"| AgentObj
    MemPush -.->|"defined in"| MemoryObj
    TBLog -.->|"defined in"| WriterObj
```

**Diagram: main.py's Role as Orchestrator**

The [main.py]() module serves as a thin orchestration layer. It creates instances of external components (Gym environment, SAC agent, ReplayMemory, TensorBoard writer) and coordinates their interaction through method calls. The actual implementation logic resides in the instantiated objects.

For detailed information about:
- Initialization logic and argument parsing: See [Initialization and Setup](#3.1)
- Step-by-step training loop mechanics: See [Training Loop Flow](#3.2)
- Evaluation and logging implementation: See [Evaluation and Logging](#3.3)
- SAC agent's internal methods: See [SAC Agent](#4)
- ReplayMemory implementation: See [Replay Memory](#6)

Sources: [main.py:1-143]()

---

