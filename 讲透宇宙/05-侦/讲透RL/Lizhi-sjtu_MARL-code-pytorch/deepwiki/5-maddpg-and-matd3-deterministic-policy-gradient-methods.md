<!-- source: DeepWiki mcp.deepwiki.com · repo Lizhi-sjtu/MARL-code-pytorch · page 5 MADDPG and MATD3: Deterministic Policy Gradient Methods · fetched 2026-12-07 -->

# MADDPG and MATD3: Deterministic Policy Gradient Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py](4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py)
- [4.MADDPG_MATD3_MPE/README.md](4.MADDPG_MATD3_MPE/README.md)

</details>



## Purpose and Scope

This page provides an overview of the deterministic policy gradient methods implemented in this repository: **MADDPG** (Multi-Agent Deep Deterministic Policy Gradient) and **MATD3** (Multi-Agent Twin Delayed Deep Deterministic Policy Gradient). These algorithms extend single-agent DDPG and TD3 to multi-agent settings and are designed for **continuous action spaces**.

This page covers:
- The theoretical foundations and key characteristics of both algorithms
- Their differences and similarities
- The Centralized Training with Decentralized Execution (CTDE) paradigm they employ
- The overall training workflow and system architecture
- Usage and configuration options

For implementation-specific details, see:
- [MADDPG Implementation](#5.1) - Details of the MADDPG agent class
- [MATD3 Implementation](#5.2) - Details of the MATD3 agent class with improvements
- [Network Architectures](#5.3) - Actor and critic network designs
- [Replay Buffer](#5.4) - Experience storage and sampling mechanism

**Sources:** [4.MADDPG_MATD3_MPE/README.md:1-28](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:1-144]()

---

## Algorithm Overview

### Theoretical Foundations

Both MADDPG and MATD3 are **off-policy**, **model-free** reinforcement learning algorithms that extend deterministic policy gradient methods to multi-agent environments. They operate on **continuous action spaces** and employ the **actor-critic** architecture.

| Characteristic | MADDPG | MATD3 |
|---|---|---|
| **Base Algorithm** | DDPG (single-agent) | TD3 (single-agent) |
| **Action Space** | Continuous | Continuous |
| **Learning Type** | Off-policy | Off-policy |
| **Critic Architecture** | Single centralized critic per agent | Double centralized critics per agent |
| **Policy Updates** | Every training step | Delayed (less frequent) |
| **Target Policy Smoothing** | No | Yes (adds noise to target actions) |
| **Primary Advantage** | Simpler, faster training | Reduces overestimation bias |

**Key Innovation:** Both algorithms adapt the single-agent deterministic policy gradient framework to multi-agent settings by using **centralized critics** during training that have access to observations and actions of all agents, while maintaining **decentralized actors** for execution.

**Sources:** [4.MADDPG_MATD3_MPE/README.md:25-27](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-41]()

---

## MADDPG vs MATD3: Key Differences

```mermaid
graph TB
    subgraph MADDPG["MADDPG Architecture"]
        M_Actor["Actor Network<br/>(per agent)<br/>π(o_i)"]
        M_Critic["Single Centralized Critic<br/>Q(o_1,...,o_N, a_1,...,a_N)"]
        M_Update["Policy Update<br/>Every Step"]
    end
    
    subgraph MATD3["MATD3 Architecture"]
        T_Actor["Actor Network<br/>(per agent)<br/>π(o_i)"]
        T_Critic1["Centralized Critic 1<br/>Q_1(o_1,...,o_N, a_1,...,a_N)"]
        T_Critic2["Centralized Critic 2<br/>Q_2(o_1,...,o_N, a_1,...,a_N)"]
        T_Update["Delayed Policy Update<br/>Every K Steps"]
        T_Smooth["Target Policy Smoothing<br/>Adds clipped noise"]
    end
    
    M_Actor --> M_Update
    M_Critic --> M_Update
    
    T_Actor --> T_Update
    T_Critic1 --> T_Update
    T_Critic2 --> T_Update
    T_Smooth --> T_Critic1
    T_Smooth --> T_Critic2
    
    subgraph Improvements["TD3 Improvements over DDPG"]
        Imp1["1. Double Q-Learning<br/>Reduces overestimation"]
        Imp2["2. Delayed Policy Updates<br/>Stabilizes learning"]
        Imp3["3. Target Policy Smoothing<br/>Reduces value variance"]
    end
    
    T_Critic1 -.->|implements| Imp1
    T_Critic2 -.->|implements| Imp1
    T_Update -.->|implements| Imp2
    T_Smooth -.->|implements| Imp3
```

### MATD3 Improvements

MATD3 extends MADDPG with three critical improvements from TD3:

1. **Double Centralized Critics**: Each agent maintains two critic networks and uses the minimum Q-value for updates, reducing overestimation bias
2. **Delayed Policy Updates**: Actor networks are updated less frequently than critics (controlled by `policy_update_freq` parameter)
3. **Target Policy Smoothing**: Noise is added to target actions and clipped to prevent exploitation of errors in the critic

**Configuration Parameters:**

| Parameter | Default | Purpose |
|---|---|---|
| `policy_noise` | 0.2 | Standard deviation of noise added to target policy |
| `noise_clip` | 0.5 | Range to clip target policy noise |
| `policy_update_freq` | 2 | Update policy every N critic updates |

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:133-135](), [4.MADDPG_MATD3_MPE/README.md:25-27]()

---

## Centralized Training with Decentralized Execution (CTDE)

### Architecture Diagram

```mermaid
graph TB
    subgraph Training["Training Phase (Centralized)"]
        direction TB
        AllObs["All Observations<br/>{o_1, o_2, ..., o_N}"]
        AllActions["All Actions<br/>{a_1, a_2, ..., a_N}"]
        
        subgraph Agent1["Agent 1"]
            A1_Actor["Actor_1<br/>π_1(o_1)"]
            A1_Critic["Critic_1<br/>Q_1(o_1...o_N, a_1...a_N)"]
        end
        
        subgraph Agent2["Agent 2"]
            A2_Actor["Actor_2<br/>π_2(o_2)"]
            A2_Critic["Critic_2<br/>Q_2(o_1...o_N, a_1...a_N)"]
        end
        
        subgraph AgentN["Agent N"]
            AN_Actor["Actor_N<br/>π_N(o_N)"]
            AN_Critic["Critic_N<br/>Q_N(o_1...o_N, a_1...a_N)"]
        end
        
        AllObs --> A1_Critic
        AllObs --> A2_Critic
        AllObs --> AN_Critic
        AllActions --> A1_Critic
        AllActions --> A2_Critic
        AllActions --> AN_Critic
    end
    
    subgraph Execution["Execution Phase (Decentralized)"]
        direction TB
        Obs1["Local Observation<br/>o_1"] --> Actor1["Actor_1<br/>π_1(o_1)"] --> Action1["Action a_1"]
        Obs2["Local Observation<br/>o_2"] --> Actor2["Actor_2<br/>π_2(o_2)"] --> Action2["Action a_2"]
        ObsN["Local Observation<br/>o_N"] --> ActorN["Actor_N<br/>π_N(o_N)"] --> ActionN["Action a_N"]
    end
    
    A1_Actor -.->|deployed as| Actor1
    A2_Actor -.->|deployed as| Actor2
    AN_Actor -.->|deployed as| ActorN
```

### CTDE Implementation Details

**During Training:**
- Each agent's critic receives **global information**: all observations and all actions from all agents
- Critics evaluate the joint action quality considering the full multi-agent context
- This centralized information enables agents to learn coordinated behaviors

**During Execution:**
- Only actor networks are deployed
- Each actor makes decisions based solely on its **local observation**
- No communication between agents is required
- This enables decentralized, scalable execution

**Code Mapping:**
- Centralized critic inputs are constructed in the agent's `train` method (see [MADDPG Implementation](#5.1) and [MATD3 Implementation](#5.2))
- Decentralized actors are used in `choose_action` method: [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:60](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:92]()

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-41]()

---

## Continuous Action Space Handling

### Environment Configuration

Both MADDPG and MATD3 require continuous action spaces. The MPE environment is configured with `discrete=False`:

```python
# From MADDPG_MATD3_main.py:19-20
self.env = make_env(env_name, discrete=False)  # Continuous action space
self.env_evaluate = make_env(env_name, discrete=False)
```

### Exploration via Gaussian Noise

Unlike discrete action algorithms that use ε-greedy or categorical sampling, continuous action methods add **Gaussian noise** to actions for exploration:

```mermaid
graph LR
    Obs["Observation<br/>o_i"] --> Actor["Actor Network<br/>π_θ(o_i)"]
    Actor --> DeterministicAction["Deterministic Action<br/>a_i = π_θ(o_i)"]
    
    NoiseStd["noise_std<br/>(decays over time)"] --> Noise["Gaussian Noise<br/>ε ~ N(0, noise_std²)"]
    
    DeterministicAction --> Add["a_i + ε"]
    Noise --> Add
    Add --> Clip["Clip to [-max_action, max_action]"]
    Clip --> FinalAction["Executed Action"]
    
    Eval["Evaluation Mode?"] -.->|Yes: noise_std=0| Add
```

**Noise Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `noise_std_init` | 0.2 | Initial exploration noise standard deviation |
| `noise_std_min` | 0.05 | Minimum noise after decay |
| `noise_decay_steps` | 3e5 | Steps to decay from init to min |
| `use_noise_decay` | True | Whether to gradually reduce exploration |

**Noise Decay Implementation:**
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:68-70]()

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:51-70](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:122-125]()

---

## Training Workflow

### Runner Class Architecture

```mermaid
graph TB
    Init["Runner.__init__()<br/>[MADDPG_MATD3_main.py:13-51]"] --> CreateEnv["Create Environment<br/>make_env(discrete=False)"]
    CreateEnv --> CreateAgents["Create N Agents<br/>MADDPG or MATD3 instances"]
    CreateAgents --> CreateBuffer["Create ReplayBuffer<br/>capacity=1e6"]
    CreateBuffer --> InitWriter["Initialize TensorBoard Writer"]
    
    InitWriter --> Run["Runner.run()<br/>[MADDPG_MATD3_main.py:53-84]"]
    
    Run --> ResetEnv["Reset Environment<br/>obs_n = env.reset()"]
    
    ResetEnv --> SelectActions["Select Actions with Noise<br/>agent.choose_action(obs, noise_std)"]
    SelectActions --> StepEnv["Execute Actions<br/>env.step(a_n)"]
    StepEnv --> StoreTransition["Store in ReplayBuffer<br/>replay_buffer.store_transition()"]
    
    StoreTransition --> DecayNoise["Decay noise_std<br/>(if use_noise_decay)"]
    DecayNoise --> CheckBuffer{"Buffer Size ><br/>batch_size?"}
    
    CheckBuffer -->|Yes| TrainAgents["Train Each Agent<br/>agent.train(replay_buffer, agent_n)"]
    CheckBuffer -->|No| CheckEval
    
    TrainAgents --> CheckEval{"Time to<br/>Evaluate?"}
    CheckEval -->|Yes| Evaluate["evaluate_policy()<br/>[MADDPG_MATD3_main.py:86-108]"]
    CheckEval -->|No| CheckDone
    
    Evaluate --> LogResults["Log to TensorBoard<br/>Save rewards & models"]
    LogResults --> CheckDone
    
    CheckDone{"Episode Done<br/>or Max Steps?"}
    CheckDone -->|No| SelectActions
    CheckDone -->|Yes| CheckTotal{"Total Steps <<br/>max_train_steps?"}
    
    CheckTotal -->|No| ResetEnv
    CheckTotal -->|Yes| End["Close Environments"]
```

### Training Loop Details

**Episode Execution:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:56-81]()

1. **Reset Environment:** Initialize observations for all agents
2. **Action Selection:** Each agent independently selects actions with exploration noise
3. **Environment Step:** Execute joint actions, receive next observations and rewards
4. **Store Transition:** Add experience to replay buffer
5. **Noise Decay:** Gradually reduce exploration noise
6. **Training:** Once buffer has enough samples, train each agent individually
7. **Evaluation:** Periodically evaluate policy without noise

**Key Implementation Note:**
```python
# IMPORTANT: deepcopy is required because MPE modifies action arrays in-place
obs_next_n, r_n, done_n, _ = self.env.step(copy.deepcopy(a_n))
```
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:61-62]()

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:53-108]()

---

## System Components and Code Mapping

### Core Classes and Their Roles

```mermaid
graph TB
    subgraph MainScript["MADDPG_MATD3_main.py"]
        Runner["Runner Class<br/>[lines 12-108]<br/>- Manages training loop<br/>- Coordinates agents<br/>- Handles evaluation"]
        MainFunc["main function<br/>[lines 110-143]<br/>- Parses arguments<br/>- Creates Runner<br/>- Starts training"]
    end
    
    subgraph AgentClasses["Agent Implementations"]
        MADDPG_Class["MADDPG Class<br/>[maddpg.py]<br/>- Single critic<br/>- choose_action()<br/>- train()"]
        MATD3_Class["MATD3 Class<br/>[matd3.py]<br/>- Double critics<br/>- Delayed updates<br/>- Target smoothing"]
    end
    
    subgraph Networks["Network Architectures"]
        Actor["Actor Network<br/>[networks.py]<br/>- Input: observation<br/>- Output: action"]
        Critic_MADDPG["Critic_MADDPG<br/>[networks.py]<br/>- Input: all obs + actions<br/>- Output: Q-value"]
        Critic_MATD3["Critic_MATD3<br/>[networks.py]<br/>- Two Q-networks<br/>- Minimum Q-value"]
    end
    
    subgraph Memory["Experience Storage"]
        ReplayBuffer["ReplayBuffer Class<br/>[replay_buffer.py]<br/>- store_transition()<br/>- sample()"]
    end
    
    subgraph Environment["MPE Environment"]
        MakeEnv["make_env()<br/>[make_env.py]<br/>- discrete=False<br/>- Continuous actions"]
    end
    
    MainFunc --> Runner
    Runner -->|creates N instances| MADDPG_Class
    Runner -->|creates N instances| MATD3_Class
    Runner -->|uses| ReplayBuffer
    Runner -->|interacts with| MakeEnv
    
    MADDPG_Class -->|contains| Actor
    MADDPG_Class -->|contains| Critic_MADDPG
    MATD3_Class -->|contains| Actor
    MATD3_Class -->|contains| Critic_MATD3
    
    MADDPG_Class -->|samples from| ReplayBuffer
    MATD3_Class -->|samples from| ReplayBuffer
```

### File Organization

| File | Purpose | Key Components |
|---|---|---|
| `MADDPG_MATD3_main.py` | Training orchestration | `Runner` class, hyperparameters, main loop |
| `maddpg.py` | MADDPG agent implementation | `MADDPG` class, training logic |
| `matd3.py` | MATD3 agent implementation | `MATD3` class, TD3 improvements |
| `networks.py` | Neural network architectures | `Actor`, `Critic_MADDPG`, `Critic_MATD3` |
| `replay_buffer.py` | Experience storage | `ReplayBuffer` class |
| `make_env.py` | Environment creation | `make_env()` function |

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:1-9](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:12-108]()

---

## Usage and Configuration

### Algorithm Selection

Select the algorithm via the `algorithm` parameter:

```python
parser.add_argument("--algorithm", type=str, default="MATD3", help="MADDPG or MATD3")
```
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:118]()

The `Runner` class instantiates the appropriate agent type:
[4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:34-41]()

### Supported Environments

Two MPE scenarios are supported:

| env_index | Environment | Description |
|---|---|---|
| 0 | `simple_speaker_listener` | Communication task |
| 1 | `simple_spread` | Cooperative navigation |

Configuration: [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:140-142]()

See [MPE Environment Modifications](#3.3) for details on the `discrete` parameter.

### Hyperparameter Configuration

**Training Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `max_train_steps` | 1e6 | Total training steps |
| `episode_limit` | 25 | Max steps per episode |
| `evaluate_freq` | 5000 | Evaluation interval |
| `evaluate_times` | 3 | Number of evaluation episodes |

**Network Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `hidden_dim` | 64 | Neurons in hidden layers |
| `lr_a` | 5e-4 | Actor learning rate |
| `lr_c` | 5e-4 | Critic learning rate |
| `gamma` | 0.95 | Discount factor |
| `tau` | 0.01 | Target network soft update rate |

**Buffer Parameters:**

| Parameter | Default | Description |
|---|---|---|
| `buffer_size` | 1e6 | Replay buffer capacity |
| `batch_size` | 1024 | Training batch size |

All hyperparameters: [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-138]()

### Running the Implementation

```bash
python MADDPG_MATD3_main.py
```

Modify the algorithm and environment by changing:
- `args.algorithm` = "MADDPG" or "MATD3"
- `env_index` = 0 or 1

Training results are logged to TensorBoard in `runs/{algorithm}/{algorithm}_env_{env_name}_number_{number}_seed_{seed}/`

Models and rewards are saved to `./data_train/` and `./model/` directories.

**Sources:** [4.MADDPG_MATD3_MPE/README.md:1-28](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:110-144]()

---

## Related Pages

- [MADDPG Implementation](#5.1) - Detailed MADDPG agent class documentation
- [MATD3 Implementation](#5.2) - Detailed MATD3 agent class documentation
- [Network Architectures](#5.3) - Actor and critic network designs
- [Replay Buffer](#5.4) - Experience storage and sampling mechanism
- [MPE Environment Modifications](#3.3) - How the continuous action space is enabled

---

## References

[1] Lowe R, Wu Y I, Tamar A, et al. Multi-agent actor-critic for mixed cooperative-competitive environments. *Advances in neural information processing systems*, 2017, 30.

[2] Ackermann J, Gabler V, Osa T, et al. Reducing overestimation bias in multi-agent domains using double centralized critics. *arXiv preprint arXiv:1910.01465*, 2019.

**Sources:** [4.MADDPG_MATD3_MPE/README.md:25-27]()

---

