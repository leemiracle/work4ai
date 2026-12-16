<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 10 Advanced Topics · fetched 2026-11-24 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py](batch_rl/fixed_replay/agents/multi_network_dqn_agent.py)
- [batch_rl/fixed_replay/run_experiment.py](batch_rl/fixed_replay/run_experiment.py)
- [batch_rl/multi_head/multi_network_dqn_agent.py](batch_rl/multi_head/multi_network_dqn_agent.py)

</details>



This page covers advanced techniques and considerations for extending and optimizing the batch_rl framework. Topics include deep exploration strategies, ROM compatibility, memory optimization, checkpoint initialization, and framework extension patterns.

For basic usage patterns, see [Getting Started](#2). For standard agent and buffer implementations, see [Agent Implementations](#6) and [Replay Buffer Infrastructure](#5).

---

## Deep Exploration with Multi-Network Agents

The `MultiNetworkDQNAgent` supports a deep exploration strategy inspired by Bootstrapped DQN, which improves exploration by maintaining diversity across ensemble members during data collection.

### Exploration Mechanism

When `use_deep_exploration=True`, the agent randomly selects one Q-function from the ensemble at the beginning of each episode and uses it consistently for action selection throughout that episode. This creates temporally-extended exploration behavior.

```mermaid
graph TB
    subgraph "Episode Start"
        BE["begin_episode()"]
        BE --> SELECT["Select Random Q-function"]
    end
    
    subgraph "STOCHASTIC Transform Strategy"
        SELECT --> GEN["Generate random stochastic matrix"]
        GEN --> ASSIGN["Assign to _q_episode_transform"]
        ASSIGN --> COMPUTE["Compute episode_q_function via tensordot"]
        COMPUTE --> ARGMAX1["argmax → _q_argmax_train"]
    end
    
    subgraph "IDENTITY Transform Strategy"
        SELECT --> RAND["Random index in [0, num_networks)"]
        RAND --> INDEX["Assign to _q_function_index"]
        INDEX --> SLICE["Slice unordered_q_networks"]
        SLICE --> ARGMAX2["argmax → _q_argmax_train"]
    end
    
    subgraph "Episode Execution"
        ARGMAX1 --> ACTION["_select_action()"]
        ARGMAX2 --> ACTION
        ACTION --> ENV["Environment Interaction"]
        ENV --> ACTION
    end
    
    subgraph "Evaluation Mode"
        EVAL["eval_mode=True"]
        EVAL --> AVGQ["Use averaged Q-values"]
        AVGQ --> EVALACT["_q_argmax_eval"]
    end
```

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:136-177]()

### Implementation Details

The agent maintains separate argmax operations for training and evaluation modes:

| Mode | Q-Function Selection | Variable |
|------|---------------------|----------|
| Training (IDENTITY) | Random network index per episode | `_q_function_index` |
| Training (STOCHASTIC) | Random convex combination per episode | `_q_episode_transform` |
| Evaluation | Averaged Q-values across all networks | `_q_argmax_eval` |

The selection logic is implemented in `_build_networks()`:

- **STOCHASTIC strategy**: [batch_rl/multi_head/multi_network_dqn_agent.py:148-161]() creates a random stochastic matrix and computes a convex combination of Q-networks.
- **IDENTITY strategy**: [batch_rl/multi_head/multi_network_dqn_agent.py:162-175]() randomly samples an integer index to select one complete network.

During episode execution, `_select_action()` [batch_rl/multi_head/multi_network_dqn_agent.py:179-184]() switches between `_q_argmax_train` and `_q_argmax_eval` based on `eval_mode`.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:127-184]()

---

## Atari ROM Version Compatibility

### Critical Compatibility Issue

The DQN Replay Dataset was generated using **legacy Atari ROMs from `atari-py<=0.2.5`**, which differ from ROMs in `atari-py>=0.2.6` and `ale-py`. Using mismatched ROM versions creates train/evaluation discrepancies that invalidate experimental results.

```mermaid
graph LR
    subgraph "Correct Setup (Recommended)"
        L1["atari-py==0.2.5"]
        L2["gym<=0.19.0"]
        L3["Legacy ROMs"]
        L1 --> L3
        L2 --> L3
        L3 --> MATCH["✓ Train/Eval Match"]
    end
    
    subgraph "Incorrect Setup"
        N1["atari-py>=0.2.6 or ale-py"]
        N2["gym>=0.20.0"]
        N3["New ROMs"]
        N1 --> N3
        N2 --> N3
        N3 --> MISMATCH["✗ Train/Eval Mismatch"]
    end
    
    subgraph "Alternative Setup (Advanced)"
        A1["ale-py (any version)"]
        A2["gym (any version)"]
        A3["Manually downloaded<br/>legacy ROMs"]
        A4["ale_py.roms.Breakout =<br/>atari_py_rom_breakout"]
        A1 --> A4
        A2 --> A4
        A3 --> A4
        A4 --> WORKAROUND["⚠ Workaround"]
    end
```

**Sources:** [README.md:23-34]()

### Required Dependencies

For reliable reproduction of published results:

```
atari-py<=0.2.5
gym<=0.19.0
```

These versions ensure access to the legacy ROM set used during dataset collection.

**Sources:** [README.md:24-25]()

### Advanced Workaround (Not Recommended)

If you must use modern `ale-py` and `gym` versions, you can manually override ROM paths:

1. Download legacy ROMs from [https://github.com/openai/atari-py/tree/0.2.5/atari_py/atari_roms](https://github.com/openai/atari-py/tree/0.2.5/atari_py/atari_roms)
2. Before creating the gym environment, override the ROM path:

```python
import ale_py.roms
ale_py.roms.Breakout = path_to_legacy_breakout_bin
```

This bypasses md5 checksum validation in `ale-py<=0.7.5` but may break in future versions. **This approach is fragile and only recommended for experts who understand the implications.**

**Sources:** [README.md:27-34]()

---

## Memory Management for Large Datasets

### The 50M Transition Challenge

Loading the full DQN Replay Dataset (~50 million transitions per game) into memory can cause RAM exhaustion on systems with limited memory.

### Buffer Reloading Strategy

The `FixedReplayRunner` implements a buffer reloading mechanism that loads subsets of the dataset during training:

```mermaid
graph TB
    START["Iteration Start"] --> CHECK{"replay_suffix<br/>specified?"}
    CHECK -->|Yes| SKIP["Use single buffer<br/>No reloading"]
    CHECK -->|No| RELOAD["reload_buffer(num_buffers=5)"]
    
    RELOAD --> LOAD["Load 5 checkpoint files<br/>from replay_data_dir"]
    LOAD --> MERGE["Merge into single buffer"]
    MERGE --> TRAIN["Training Phase"]
    
    SKIP --> TRAIN
    TRAIN --> NEXT["Next Iteration"]
    NEXT --> CHECK
```

**Sources:** [batch_rl/fixed_replay/run_experiment.py:76-81]()

### Implementation in FixedReplayRunner

The reload logic is executed at the start of each iteration:

```python
if not self._agent._replay_suffix:
    # Reload the replay buffer
    self._agent._replay.memory.reload_buffer(num_buffers=5)
```

This approach:
- Loads a subset of checkpoint files (default: 5) from `replay_data_dir`
- Keeps memory usage manageable
- Provides sufficient data diversity across iterations
- Only activates when `replay_suffix=None` (multi-buffer mode)

When `replay_suffix` is specified, the agent loads a single fixed buffer and reuses it throughout training, avoiding reload overhead.

**Sources:** [batch_rl/fixed_replay/run_experiment.py:78-80](), [README.md:36-37]()

### Memory Optimization Recommendations

| Approach | Memory Usage | Training Speed | Implementation |
|----------|--------------|----------------|----------------|
| Single buffer (`replay_suffix` set) | Low | Fast | Set `replay_suffix` to specific checkpoint index |
| Multi-buffer reload | Medium | Moderate | Use `reload_buffer(num_buffers=N)` with small N |
| Full dataset | High | Fastest | Not recommended without ample RAM |

For detailed discussion, see [GitHub issue #10](https://github.com/google-research/batch_rl/issues/10).

**Sources:** [batch_rl/fixed_replay/run_experiment.py:76-81](), [README.md:36-37]()

---

## Checkpoint Initialization and Transfer Learning

### Initialization from Pre-trained Checkpoints

All fixed replay agents support loading initial weights from a pre-trained checkpoint via the `init_checkpoint_dir` parameter. This enables transfer learning and warm-starting batch RL experiments.

```mermaid
graph TB
    subgraph "Checkpoint Initialization Flow"
        START["Agent Initialization"]
        START --> PARAM["init_checkpoint_dir<br/>parameter"]
        PARAM --> CHECK{"Checkpoint exists<br/>in current dir?"}
        
        CHECK -->|Yes| SKIP["Skip initialization<br/>Resume training"]
        CHECK -->|No| SEARCH["Search init_checkpoint_dir"]
        
        SEARCH --> FIND{"Latest checkpoint<br/>found?"}
        FIND -->|No| RANDOM["Random initialization"]
        FIND -->|Yes| LOAD["load_checkpoint()"]
        
        LOAD --> UNBUNDLE["agent.unbundle()"]
        UNBUNDLE --> RESTORE["Restore weights and logs"]
        RESTORE --> START_ITER["Set _start_iteration"]
        
        SKIP --> TRAIN["Begin Training"]
        RANDOM --> TRAIN
        START_ITER --> TRAIN
    end
```

**Sources:** [batch_rl/fixed_replay/run_experiment.py:40-61]()

### Implementation in FixedReplayRunner

The checkpoint initialization logic is in `_initialize_checkpointer_and_maybe_resume()`:

1. **Check current checkpoint directory**: [batch_rl/fixed_replay/run_experiment.py:43]()
2. **Evaluate init conditions**: Only initialize if `_start_iteration == 0` and `init_checkpoint_dir` is not None
3. **Load from init directory**: Create a separate `Checkpointer` for the init directory
4. **Unbundle experiment data**: Restore agent parameters, logger data, and iteration count
5. **Update starting iteration**: Continue from where the pre-trained agent left off

**Sources:** [batch_rl/fixed_replay/run_experiment.py:36-61]()

### Configuration Example

To initialize a REM agent from a pre-trained DQN checkpoint:

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl/rem_experiment \
  --replay_dir=$DATA_DIR/Pong/1 \
  --gin_files='batch_rl/fixed_replay/configs/rem.gin' \
  --gin_bindings='FixedReplayMultiNetworkDQNAgent.init_checkpoint_dir="/tmp/pretrained_dqn"'
```

The agent will load weights from `/tmp/pretrained_dqn/checkpoints/` if no checkpoint exists in `/tmp/batch_rl/rem_experiment/checkpoints/`.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:69-76](), [batch_rl/fixed_replay/run_experiment.py:40-61]()

---

## Multi-GPU Device Placement

### Automatic Device Distribution

The `MultiNetworkDQNAgent` distributes Q-networks across multiple GPUs to parallelize computation. Each network in the ensemble can be placed on a different device.

```mermaid
graph TB
    subgraph "Network Creation"
        CREATE["_create_network()"]
        CREATE --> DEVICE["device_fn = lambda i: '/gpu:{}'.format(i // 4)"]
    end
    
    subgraph "Device Assignment (num_networks=8)"
        DEVICE --> N0["Network 0-3<br/>/gpu:0"]
        DEVICE --> N1["Network 4-7<br/>/gpu:1"]
    end
    
    subgraph "Training Operations"
        N0 --> T0["Optimizer 0-3<br/>var_list: Online/subnet_0 - Online/subnet_3"]
        N1 --> T1["Optimizer 4-7<br/>var_list: Online/subnet_4 - Online/subnet_7"]
        
        T0 --> MERGE["tf.group(*train_ops)"]
        T1 --> MERGE
    end
```

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:86-110]()

### Device Function

The device placement strategy is defined at network creation:

```python
kwargs = {'device_fn': lambda i: '/gpu:{}'.format(i // 4)}
```

This places:
- Networks 0-3 on GPU 0
- Networks 4-7 on GPU 1
- Networks 8-11 on GPU 2
- And so on...

Each group of 4 networks shares a GPU device. This balancing strategy prevents memory overflow on individual GPUs while maximizing parallelism.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:97]()

### Per-Network Optimization

Training operations are parallelized by creating separate optimizers for each network:

```python
self.optimizers = [copy.deepcopy(self.optimizer) for _ in range(self.num_networks)]
train_ops = []
for i in range(self.num_networks):
    var_list = tf.trainable_variables(scope='Online/subnet_{}'.format(i))
    train_op = self.optimizers[i].minimize(final_loss, var_list=var_list)
    train_ops.append(train_op)
return tf.group(*train_ops, name='merged_train_op')
```

Each optimizer updates only the variables in its corresponding subnet scope, allowing true parallel gradient updates across devices.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:204-211]()

---

## Extending the Framework

### Adding Custom Agents

To implement a new agent type, follow the inheritance pattern:

```mermaid
graph TB
    subgraph "Base Agent Hierarchy"
        DQN["dopamine.agents.dqn.DQNAgent"]
        MHDQN["batch_rl.multi_head.MultiHeadDQNAgent"]
        MNDQN["batch_rl.multi_head.MultiNetworkDQNAgent"]
        
        DQN --> MHDQN
        DQN --> MNDQN
    end
    
    subgraph "Fixed Replay Variants"
        FRDQN["batch_rl.fixed_replay.agents.FixedReplayDQNAgent"]
        FRMHDQN["batch_rl.fixed_replay.agents.FixedReplayMultiHeadDQNAgent"]
        FRMNDQN["batch_rl.fixed_replay.agents.FixedReplayMultiNetworkDQNAgent"]
        
        DQN -.->|"+ _build_replay_buffer()<br/>+ step()<br/>+ end_episode()"| FRDQN
        MHDQN --> FRMHDQN
        MNDQN --> FRMNDQN
    end
    
    subgraph "Custom Agent Pattern"
        CUSTOM["YourCustomAgent"]
        FRCUSTOM["FixedReplayYourCustomAgent"]
        
        DQN -.->|"Override methods"| CUSTOM
        CUSTOM -.->|"+ _build_replay_buffer()<br/>+ step()<br/>+ end_episode()"| FRCUSTOM
    end
```

**Sources:** [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-83]()

### Required Method Overrides for Fixed Replay

A fixed replay variant must override three key methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__init__` | Accept `replay_data_dir` and `replay_suffix` parameters | Store as instance variables before calling super() |
| `_build_replay_buffer()` | Return `WrappedFixedReplayBuffer` instead of standard buffer | Create with data_dir and replay_suffix |
| `step()` | Remove experience storage logic | Only record observation and select action |
| `end_episode()` | Assert eval_mode | Ensure buffer isn't modified during episodes |

**Example implementation pattern:**

```python
@gin.configurable
class FixedReplayYourAgent(YourAgent):
    def __init__(self, sess, num_actions, replay_data_dir, replay_suffix=None, **kwargs):
        self._replay_data_dir = replay_data_dir
        self._replay_suffix = replay_suffix
        super(FixedReplayYourAgent, self).__init__(sess, num_actions, **kwargs)
    
    def _build_replay_buffer(self, use_staging):
        return fixed_replay_buffer.WrappedFixedReplayBuffer(
            data_dir=self._replay_data_dir,
            replay_suffix=self._replay_suffix,
            # ... other parameters
        )
    
    def step(self, reward, observation):
        self._record_observation(observation)
        self.action = self._select_action()
        return self.action
    
    def end_episode(self, reward):
        assert self.eval_mode
        super(FixedReplayYourAgent, self).end_episode(reward)
```

**Sources:** [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:25-83]()

### Gin Configuration for Custom Agents

Register your custom agent in a `.gin` file:

```gin
import batch_rl.fixed_replay.agents.your_custom_agent

fixed_replay.train.agent_name = 'your_custom'
FixedReplayRunner.create_agent_fn = @your_custom_agent.FixedReplayYourAgent
```

Then specify the config file during training:

```bash
python -um batch_rl.fixed_replay.train \
  --gin_files='your_configs/your_custom.gin'
```

**Sources:** [README.md:207-209]()

---

## Transform Strategy Selection

### Available Strategies

The multi-head and multi-network agents support two transformation strategies that determine how Q-values are combined:

| Strategy | Description | Use Case | Configuration |
|----------|-------------|----------|---------------|
| `IDENTITY` | No transformation; use Q-values directly | Ensemble-DQN | `transform_strategy='IDENTITY'` |
| `STOCHASTIC` | Random convex combinations of Q-networks | REM (Random Ensemble Mixture) | `transform_strategy='STOCHASTIC'` |

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:48-50]()

### IDENTITY Strategy

Returns Q-values from each network independently. During action selection, the agent uses the average across all heads (evaluation) or a randomly selected head (training with deep exploration).

No transformation matrix is created:
- `_q_networks_transform` remains `None`
- Q-networks maintain their individual identities
- Ensemble aggregation happens at action selection time

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:98-110]()

### STOCHASTIC Strategy (REM)

Creates random convex combinations by multiplying Q-networks with a left stochastic matrix:

```mermaid
graph LR
    Q["Q-networks<br/>[batch, actions, num_networks]"]
    T["Stochastic Matrix<br/>[num_networks, num_convex_combinations]"]
    R["Transformed Q-values<br/>[batch, actions, num_convex_combinations]"]
    
    Q --> DOT["tf.tensordot"]
    T --> DOT
    DOT --> R
```

The stochastic matrix is generated by `atari_helpers.random_stochastic_matrix()`:
- Each column sums to 1.0 (convexity constraint)
- Entries are sampled uniformly from [0, 1] and normalized
- Matrix is fixed during training (not a learned parameter)

The number of output combinations is controlled by `num_convex_combinations`:
- If `None`, defaults to `num_networks`
- Smaller values reduce computational cost
- Larger values increase diversity

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:99-104]()

### Configuration Examples

**Ensemble-DQN with 10 heads:**
```gin
MultiNetworkDQNAgent.num_networks = 10
MultiNetworkDQNAgent.transform_strategy = 'IDENTITY'
```

**REM with 10 networks, 5 random combinations:**
```gin
MultiNetworkDQNAgent.num_networks = 10
MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'
MultiNetworkDQNAgent.num_convex_combinations = 5
```

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:32-64]()

---

## Performance Tuning

### Training Speed Optimization

The `FixedReplayRunner` reports training steps per second at each iteration:

```python
time_delta = time.time() - start_time
tf.logging.info('Average training steps per second: %.2f',
                self._training_steps / time_delta)
```

This metric helps identify performance bottlenecks.

**Sources:** [batch_rl/fixed_replay/run_experiment.py:69-71]()

### Optimization Strategies

| Bottleneck | Solution | Configuration |
|-----------|----------|---------------|
| Disk I/O | Use local SSD for `replay_data_dir` | Mount dataset on fast storage |
| CPU sampling | Enable TF staging | `use_staging=True` in buffer creation |
| GPU memory | Reduce batch size | `Runner.training_steps` and agent batch_size |
| Multi-network overhead | Adjust device placement | Modify device_fn in network creation |
| Buffer reloading | Increase reload interval | Modify iteration structure in runner |

**Sources:** [batch_rl/fixed_replay/run_experiment.py:63-71]()

### Monitoring Guidelines

Monitor these metrics during training:
- Training steps per second (logged automatically)
- Eval/AverageReturns (TensorBoard)
- Eval/NumEpisodes (TensorBoard)
- HuberLoss per Q-head (TensorBoard, multi-head agents only)

Low training steps per second (<50 steps/sec on modern GPUs) suggests I/O or computational bottlenecks requiring optimization.

**Sources:** [batch_rl/fixed_replay/run_experiment.py:90-106]()