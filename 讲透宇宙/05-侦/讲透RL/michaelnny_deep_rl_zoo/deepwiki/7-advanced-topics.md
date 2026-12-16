<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · page 7 Advanced Topics · fetched 2026-12-07 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/agent57/agent.py](deep_rl_zoo/agent57/agent.py)
- [deep_rl_zoo/main_loop.py](deep_rl_zoo/main_loop.py)
- [deep_rl_zoo/ngu/agent.py](deep_rl_zoo/ngu/agent.py)
- [deep_rl_zoo/nonlinear_bellman.py](deep_rl_zoo/nonlinear_bellman.py)
- [deep_rl_zoo/ppo_icm/agent.py](deep_rl_zoo/ppo_icm/agent.py)
- [deep_rl_zoo/r2d2/run_atari.py](deep_rl_zoo/r2d2/run_atari.py)
- [deep_rl_zoo/r2d2/run_classic.py](deep_rl_zoo/r2d2/run_classic.py)

</details>



This page provides in-depth technical documentation of advanced implementation details in Deep RL Zoo. Topics covered include distributed training architectures, experience replay mechanisms, intrinsic motivation systems, recurrent network handling, and advanced loss functions. These features enable the most sophisticated algorithms in the repository (R2D2, NGU, Agent57, IMPALA) to achieve state-of-the-art performance on challenging exploration and memory tasks.

For basic training workflows, see [Training and Evaluation](#6). For algorithm-specific implementations, see [Value-Based Algorithms](#3), [Policy-Based Algorithms](#4), and [Exploration-Enhanced Algorithms](#5).

---

## 7.1 Distributed Training Architecture

The repository implements a distributed actor-learner architecture that decouples environment interaction from network optimization. Multiple actor processes collect experience in parallel while a single learner process performs gradient updates. This design enables high-throughput data collection and stable learning.

### Actor-Learner Coordination Pattern

```mermaid
graph TB
    subgraph "Main Process"
        Main["run_parallel_training_iterations<br/>[main_loop.py:232-349]"]
        IterCount["multiprocessing.Value('i', 0)<br/>Shared iteration counter"]
        StartEvent["multiprocessing.Event()<br/>start_iteration_event"]
        StopEvent["multiprocessing.Event()<br/>stop_event"]
    end
    
    subgraph "Learner Thread"
        LearnerThread["threading.Thread<br/>target=run_learner"]
        RunLearner["run_learner()<br/>[main_loop.py:432-541]"]
        LearnerLoop["run_learner_loop()<br/>[main_loop.py:543-581]"]
        LearnerStep["learner.step()<br/>Network updates"]
    end
    
    subgraph "Actor Processes (N instances)"
        ActorProc["multiprocessing.Process<br/>target=run_actor"]
        RunActor["run_actor()<br/>[main_loop.py:351-430]"]
        ActorStep["actor.step(timestep)<br/>Collect transitions"]
        QueuePut["data_queue.put(transitions)"]
    end
    
    subgraph "Logger Thread"
        LoggerThread["threading.Thread<br/>target=run_logger"]
        RunLogger["run_logger()<br/>[main_loop.py:583-602]"]
        CsvWriter["CsvWriter(csv_file)"]
    end
    
    subgraph "Communication Channels"
        DataQueue["multiprocessing.Queue<br/>maxsize=num_actors*2"]
        LogQueue["multiprocessing.SimpleQueue<br/>Statistics logging"]
        SharedParams["manager.dict()<br/>{'network': state_dict}"]
    end
    
    Main --> IterCount
    Main --> StartEvent
    Main --> StopEvent
    Main --> DataQueue
    Main --> LogQueue
    Main --> SharedParams
    
    Main --> LearnerThread
    LearnerThread --> RunLearner
    RunLearner --> LearnerLoop
    LearnerLoop --> LearnerStep
    
    Main --> ActorProc
    ActorProc --> RunActor
    RunActor --> ActorStep
    ActorStep --> QueuePut
    QueuePut --> DataQueue
    
    Main --> LoggerThread
    LoggerThread --> RunLogger
    RunLogger --> CsvWriter
    
    StartEvent -.Signal start.-> RunActor
    RunActor -.Send stats.-> LogQueue
    RunLearner -.Send stats.-> LogQueue
    
    DataQueue --> LearnerLoop
    LearnerStep --> SharedParams
    SharedParams -.Sync weights.-> RunActor
    
    StopEvent -.Signal stop.-> RunActor
```

**Sources:** [deep_rl_zoo/main_loop.py:232-683]()

### Multiprocessing Coordination Mechanisms

The distributed training system uses three primary synchronization primitives:

| Primitive | Type | Purpose | Set By | Cleared By |
|-----------|------|---------|--------|------------|
| `iteration_count` | `multiprocessing.Value` | Track current iteration | Learner | N/A |
| `start_iteration_event` | `multiprocessing.Event` | Signal actors to begin iteration | Learner | First finished actor |
| `stop_event` | `multiprocessing.Event` | Signal end of training | Learner | N/A |

The `run_learner` function [main_loop.py:432-541]() orchestrates the training loop:
1. Sets `start_iteration_event` to signal actors
2. Calls `run_learner_loop` to consume data from queue
3. Creates checkpoint after each iteration
4. Optionally runs evaluation
5. Sets `stop_event` when all iterations complete

The `run_actor` function [main_loop.py:351-430]() runs in each actor process:
1. Waits for `start_iteration_event` 
2. Collects `num_train_steps` transitions
3. Puts collected unrolls onto `data_queue`
4. Marks completion with `'PROCESS_DONE'` sentinel
5. First actor to finish clears `start_iteration_event`

**Sources:** [deep_rl_zoo/main_loop.py:351-541]()

### Parameter Synchronization

```mermaid
graph LR
    subgraph "Learner Process"
        Network["Main Network<br/>Gradients enabled"]
        Optimizer["torch.optim.Adam"]
        GetStateDict["get_network_state_dict()<br/>{k: v.cpu()}"]
    end
    
    subgraph "Shared Memory"
        SharedParams["manager.dict()<br/>shared_params"]
        ParamKey["'network': state_dict<br/>'embedding_network': state_dict<br/>'rnd_predictor_network': state_dict"]
    end
    
    subgraph "Actor Process 1"
        Actor1Net["Local Network Copy<br/>Gradients disabled"]
        LoadState1["load_state_dict(state_dict)<br/>if device != 'cpu': to(device)"]
    end
    
    subgraph "Actor Process N"
        ActorNNet["Local Network Copy<br/>Gradients disabled"]
        LoadStateN["load_state_dict(state_dict)<br/>if device != 'cpu': to(device)"]
    end
    
    Network --> Optimizer
    Optimizer --> GetStateDict
    GetStateDict --> SharedParams
    SharedParams --> ParamKey
    
    ParamKey -.Periodic sync.-> LoadState1
    LoadState1 --> Actor1Net
    
    ParamKey -.Periodic sync.-> LoadStateN
    LoadStateN --> ActorNNet
```

Actors synchronize parameters at two points:
1. **Per-step sync** (periodic): Every `actor_update_interval` steps [r2d2/run_atari.py:90]()
2. **Episode start sync**: At `reset()` before each episode begins

The learner updates shared parameters after each learning step:
```python
self._shared_params['network'] = self.get_network_state_dict()
self._shared_params['embedding_network'] = self.get_embedding_network_state_dict()
self._shared_params['rnd_predictor_network'] = self.get_rnd_predictor_network_state_dict()
```

Actors load parameters and handle device placement:
```python
state_dict = self._shared_params['network']
if state_dict is not None:
    if self._device != 'cpu':
        state_dict = {k: v.to(device=self._device) for k, v in state_dict.items()}
    self._network.load_state_dict(state_dict)
```

**Sources:** [deep_rl_zoo/ngu/agent.py:370-391](), [deep_rl_zoo/agent57/agent.py:427-448]()

### Data Queue Communication

```mermaid
graph TB
    subgraph "Actor Process"
        EnvStep["env.step(action)<br/>Returns (s, r, done, info)"]
        ActorStep["actor.step(timestep)<br/>Collects transition"]
        Unroll["replay_lib.Unroll<br/>unroll_length + overlap"]
        UnrollAdd["unroll.add(transition, done)<br/>Returns when full"]
    end
    
    subgraph "Queue"
        DataQueue["multiprocessing.Queue<br/>maxsize = num_actors * 2"]
        QueuePut["queue.put(unrolled_transitions)"]
        QueueGet["queue.get()<br/>Blocks until available"]
    end
    
    subgraph "Learner Process"
        LearnerLoop["run_learner_loop()<br/>while not all actors done"]
        ReceivedItem["learner.received_item_from_queue(item)"]
        ReplayAdd["replay.add(item, priority)"]
        LearnerStep["learner.step()<br/>Sample batch and update"]
    end
    
    EnvStep --> ActorStep
    ActorStep --> Unroll
    Unroll --> UnrollAdd
    UnrollAdd --> QueuePut
    QueuePut --> DataQueue
    
    DataQueue --> QueueGet
    QueueGet --> LearnerLoop
    LearnerLoop --> ReceivedItem
    ReceivedItem --> ReplayAdd
    ReplayAdd --> LearnerStep
```

The queue uses a bounded capacity to prevent memory issues. When full, actors block until learner consumes items. The sentinel value `'PROCESS_DONE'` signals actor completion:

```python
# Actor marks completion
data_queue.put('PROCESS_DONE')

# Learner counts completions
if item == 'PROCESS_DONE':
    num_done_actors += 1
else:
    learner.received_item_from_queue(item)
    
# Break when all actors done
if num_done_actors == num_actors:
    break
```

**Sources:** [deep_rl_zoo/main_loop.py:543-581](), [deep_rl_zoo/main_loop.py:411]()

---

## 7.2 Experience Replay Systems

Experience replay stores and samples past transitions for off-policy learning. The repository implements both uniform and prioritized replay with support for recurrent sequences (unrolls), state compression, and time-major storage.

### Replay Buffer Types

```mermaid
graph TB
    subgraph "Uniform Replay"
        UniformReplay["replay_lib.UniformReplay<br/>capacity, structure, random_state"]
        UniformAdd["add(item, priority=None)<br/>Circular buffer"]
        UniformSample["sample(batch_size)<br/>Uniform random sampling"]
    end
    
    subgraph "Prioritized Replay"
        PrioritizedReplay["replay_lib.PrioritizedReplay<br/>capacity, priority_exponent, importance_sampling_exponent"]
        PrioAdd["add(item, priority)<br/>Store with priority"]
        PrioSample["sample(batch_size)<br/>Returns (transitions, indices, weights)"]
        UpdatePrio["update_priorities(indices, priorities)<br/>Update TD-error based priorities"]
        SumTree["Internal SumTree<br/>O(log n) sampling"]
    end
    
    subgraph "Encoding/Decoding"
        Encoder["encoder(transition)<br/>compress_array(state)"]
        Decoder["decoder(transition)<br/>uncompress_array(state)"]
    end
    
    UniformReplay --> UniformAdd
    UniformReplay --> UniformSample
    
    PrioritizedReplay --> PrioAdd
    PrioritizedReplay --> PrioSample
    PrioSample --> UpdatePrio
    PrioritizedReplay --> SumTree
    
    Encoder -.Optional.-> UniformAdd
    Encoder -.Optional.-> PrioAdd
    Decoder -.Optional.-> UniformSample
    Decoder -.Optional.-> PrioSample
```

**Prioritized Replay Configuration** [r2d2/run_atari.py:187-197]():
```python
replay = replay_lib.PrioritizedReplay(
    capacity=FLAGS.replay_capacity,
    structure=agent.TransitionStructure,
    priority_exponent=FLAGS.priority_exponent,  # α = 0.9
    importance_sampling_exponent=importance_sampling_exponent_schedule,  # β = 0.6
    normalize_weights=FLAGS.normalize_weights,
    random_state=random_state,
    time_major=True,  # For recurrent networks
    encoder=encoder,  # Optional compression
    decoder=decoder,  # Optional decompression
)
```

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:187-197]()

### State Compression for Memory Efficiency

State compression reduces memory usage by compressing image observations before storage:

```python
if FLAGS.compress_state:
    def encoder(transition):
        return transition._replace(
            s_t=replay_lib.compress_array(transition.s_t),
        )
    
    def decoder(transition):
        return transition._replace(
            s_t=replay_lib.uncompress_array(transition.s_t),
        )
else:
    encoder = None
    decoder = None
```

The `compress_array` function converts float32 arrays to uint8 PNG format, achieving ~4x compression for image states. Decompression occurs during sampling before feeding to neural networks.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:171-186]()

### Unroll Mechanism for Recurrent Agents

```mermaid
graph LR
    subgraph "Unroll Structure"
        UnrollObj["replay_lib.Unroll<br/>unroll_length=80<br/>overlap=41<br/>cross_episode=False"]
        UnrollAdd["add(transition, done)<br/>Accumulates transitions"]
        UnrollReturn["Returns unroll when:<br/>len == unroll_length<br/>OR done==True"]
    end
    
    subgraph "Overlap Visualization"
        Unroll1["Unroll 1: [0...79]<br/>burn_in=[0...39]<br/>learn=[40...79]"]
        Unroll2["Unroll 2: [39...118]<br/>burn_in=[39...78]<br/>learn=[79...118]"]
        Overlap["Overlap = burn_in + 1<br/>Provides continuity"]
    end
    
    subgraph "Storage Format"
        TimeAxis["Time-major: [T, B, ...]<br/>T = unroll_length + 1<br/>B = batch_size"]
        ShiftNext["Extra timestep for s_tp1<br/>Enables n-step returns"]
    end
    
    UnrollObj --> UnrollAdd
    UnrollAdd --> UnrollReturn
    UnrollReturn --> Unroll1
    Unroll1 --> Unroll2
    Unroll2 --> Overlap
    Overlap --> TimeAxis
    TimeAxis --> ShiftNext
```

The `Unroll` class [mentioned in ngu/agent.py:203-208]() manages sequence construction:
- **unroll_length**: Number of transitions to collect before returning
- **overlap**: Number of transitions shared between consecutive unrolls (typically `burn_in + 1`)
- **cross_episode**: If False, unroll ends at episode boundary

This ensures recurrent networks can warm up hidden states using burn-in before learning from subsequent steps.

**Sources:** [deep_rl_zoo/ngu/agent.py:203-208](), [deep_rl_zoo/agent57/agent.py:231-236]()

### Priority Calculation and Updates

```mermaid
graph TB
    subgraph "Learning Step"
        SampleBatch["replay.sample(batch_size)<br/>Returns (transitions, indices, weights)"]
        ComputeLoss["Compute TD errors<br/>td_error = target - prediction"]
        CalcPriority["calculate_priorities<br/>η * max + (1-η) * mean"]
        AbsPriority["priorities = abs(priorities)"]
    end
    
    subgraph "Priority Update"
        UpdateCall["replay.update_priorities<br/>(indices, priorities)"]
        MaxTrack["max_seen_priority = max(priorities)"]
        NewItems["New items use max_seen_priority"]
    end
    
    subgraph "Importance Sampling"
        ISWeights["weights = (N * p_i)^(-β)<br/>Normalize if normalize_weights=True"]
        WeightLoss["loss = mean(loss * weights)"]
    end
    
    SampleBatch --> ComputeLoss
    ComputeLoss --> CalcPriority
    CalcPriority --> AbsPriority
    AbsPriority --> UpdateCall
    UpdateCall --> MaxTrack
    MaxTrack --> NewItems
    
    SampleBatch --> ISWeights
    ISWeights --> WeightLoss
```

Priority calculation in NGU [ngu/agent.py:715]():
```python
priorities = distributed.calculate_dist_priorities_from_td_error(
    retrace_out.extra.td_error, 
    self._priority_eta  # Mix max and mean: η=0.9
)
```

The `priority_eta` parameter controls mixing between max and mean TD errors, with typical value 0.9 giving more weight to maximum error per sequence.

**Sources:** [deep_rl_zoo/ngu/agent.py:560-570](), [deep_rl_zoo/agent57/agent.py:612-632]()

---

## 7.3 Intrinsic Motivation Systems

Intrinsic motivation augments sparse extrinsic rewards with exploration bonuses derived from novelty. The repository implements three complementary approaches: ICM (forward/inverse dynamics models), RND (prediction error on random features), and episodic memory (K-NN novelty detection).

### ICM (Intrinsic Curiosity Module)

```mermaid
graph TB
    subgraph "ICM Module Architecture"
        States["s_t, s_tp1<br/>Current and next states"]
        Actions["a_t<br/>Action taken"]
        
        FeatureNet["Feature Network<br/>φ(s) → features"]
        Features_t["φ(s_t)"]
        Features_tp1["φ(s_tp1)"]
        
        InverseModel["Inverse Model<br/>π_inv(φ(s_t), φ(s_tp1)) → ŷ_a_t"]
        ForwardModel["Forward Model<br/>f(φ(s_t), a_t) → φ̂(s_tp1)"]
        
        InvLoss["Inverse Loss<br/>CrossEntropy(ŷ_a_t, a_t)"]
        FwdLoss["Forward Loss<br/>MSE(φ̂(s_tp1), φ(s_tp1))"]
        
        IntrinsicReward["Intrinsic Reward<br/>r_int = λ * ||φ̂(s_tp1) - φ(s_tp1)||²"]
    end
    
    subgraph "Loss Combination"
        ICMLoss["ICM Loss<br/>β * inverse_loss + (1-β) * forward_loss"]
        PolicyLoss["Policy Loss<br/>PPO clipped objective"]
        TotalLoss["Total Loss<br/>α * policy_loss + icm_loss"]
    end
    
    States --> FeatureNet
    FeatureNet --> Features_t
    FeatureNet --> Features_tp1
    
    Features_t --> InverseModel
    Features_tp1 --> InverseModel
    InverseModel --> InvLoss
    
    Features_t --> ForwardModel
    Actions --> ForwardModel
    ForwardModel --> FwdLoss
    
    FwdLoss --> IntrinsicReward
    
    InvLoss --> ICMLoss
    FwdLoss --> ICMLoss
    ICMLoss --> TotalLoss
    PolicyLoss --> TotalLoss
```

**ICM Loss Calculation** [ppo_icm/agent.py:372-426]():

```python
# Forward model prediction error (Equation 5 from ICM paper)
forward_losses = torch.mean(0.5 * torch.square(pred_features_t - features_t), dim=1)

# Intrinsic reward (Equation 6)
intrinsic_reward = self._intrinsic_lambda * forward_losses.clone().detach()

# Normalize and clip intrinsic reward
intrinsic_reward = self._int_reward_normalizer.normalize(intrinsic_reward)
intrinsic_reward = torch.clamp(intrinsic_reward, -10, 10)

# Combined ICM loss
icm_loss = inverse_loss + forward_loss

# Policy network loss includes ICM losses
loss = self._policy_loss_coef * policy_loss + (1.0 - self._icm_beta) * inverse_loss + self._icm_beta * forward_loss
```

The `_icm_beta` hyperparameter (typically 0.2) balances inverse and forward model losses. Higher beta emphasizes forward model accuracy, which directly determines intrinsic reward quality.

**Sources:** [deep_rl_zoo/ppo_icm/agent.py:342-497]()

### RND (Random Network Distillation)

```mermaid
graph TB
    subgraph "RND Module"
        State["s_t<br/>Observation"]
        Normalize["Normalize<br/>Running mean/std"]
        
        TargetNet["RND Target Network<br/>Fixed random weights<br/>No gradients"]
        PredictorNet["RND Predictor Network<br/>Trainable weights"]
        
        TargetFeatures["Target Features<br/>φ_target(s_t)"]
        PredictedFeatures["Predicted Features<br/>φ_pred(s_t)"]
        
        RNDLoss["RND Loss<br/>MSE(φ_pred, φ_target)"]
        LifelongBonus["Lifelong Bonus<br/>||φ_pred(s_t) - φ_target(s_t)||²"]
    end
    
    subgraph "Integration with Episodic Bonus"
        EpisodicBonus["Episodic Bonus<br/>K-NN novelty"]
        CombinedReward["Intrinsic Reward<br/>episodic * clip(lifelong, 1, 5)"]
    end
    
    State --> Normalize
    Normalize --> TargetNet
    Normalize --> PredictorNet
    
    TargetNet --> TargetFeatures
    PredictorNet --> PredictedFeatures
    
    TargetFeatures --> RNDLoss
    PredictedFeatures --> RNDLoss
    
    PredictedFeatures --> LifelongBonus
    LifelongBonus --> CombinedReward
    EpisodicBonus --> CombinedReward
```

**RND Bonus Computation** (used in NGU and Agent57):

The RND predictor network is trained to match a fixed random target network. Prediction error indicates novelty:

```python
# Normalize observations
normed_s_t = self._rnd_obs_normalizer.normalize(s_t)
normed_s_t = normed_s_t.clamp(-5, 5)

# Compute prediction error
pred_s_t = self._rnd_predictor_network(normed_s_t)
target_s_t = self._rnd_target_network(normed_s_t)  # No gradients
rnd_loss = torch.square(pred_s_t - target_s_t).mean(dim=1)
```

The loss is used both as a training objective and as a lifelong intrinsic bonus. The running normalization ensures the bonus adapts to the predictor's improving accuracy over training.

**Sources:** [deep_rl_zoo/ngu/agent.py:746-808](), [deep_rl_zoo/agent57/agent.py:823-885]()

### Episodic Memory and K-NN Novelty

```mermaid
graph TB
    subgraph "Episodic Memory Module"
        State["s_t<br/>Current state"]
        EmbedNet["Embedding Network<br/>e(s_t) → embedding"]
        Memory["Episodic Memory<br/>Circular buffer<br/>capacity=episodic_memory_capacity"]
        
        KNN["K-NN Search<br/>Find K nearest neighbors"]
        Distances["Compute distances<br/>d_i = ||e(s_t) - e_i||²"]
        
        Kernel["Inverse Kernel<br/>K(d) = ε / (d + ε)"]
        Similarity["Similarity<br/>s = √(∑K(d_i)) / K"]
        ClusterDist["Cluster Distance<br/>If d_i < δ, exclude from sum"]
        
        EpisodicBonus["Episodic Bonus<br/>max(similarity⁻¹ - K⁻¹, 0)"]
    end
    
    subgraph "Combination"
        LifelongBonus["Lifelong Bonus (RND)<br/>α_t"]
        Clip["clip(α_t, 1, 5)"]
        IntrinsicReward["r_int = episodic * clip(lifelong)"]
    end
    
    State --> EmbedNet
    EmbedNet --> Memory
    EmbedNet --> KNN
    Memory --> KNN
    KNN --> Distances
    Distances --> Kernel
    Kernel --> Similarity
    Distances --> ClusterDist
    ClusterDist --> Similarity
    Similarity --> EpisodicBonus
    
    LifelongBonus --> Clip
    EpisodicBonus --> IntrinsicReward
    Clip --> IntrinsicReward
```

**Episodic Bonus Calculation** (NGU Equation 1):

```python
@property
def intrinsic_reward(self) -> float:
    """Returns intrinsic reward for last state s_tm1."""
    # Equation 1 of the NGU paper
    return self._episodic_bonus_t * min(max(self._lifelong_bonus_t, 1.0), 5.0)
```

The episodic bonus measures novelty within an episode using K-NN distance in embedding space. Key hyperparameters:
- `num_neighbors` (K): Typically 10, number of nearest neighbors
- `kernel_epsilon` (ε): Typically 0.0001, controls kernel sensitivity
- `cluster_distance` (δ): Typically 0.008, ignores very similar states
- `max_similarity`: Caps similarity to prevent numerical issues

The lifelong bonus (RND) is clipped to [1, 5] to modulate but not dominate the episodic signal.

**Sources:** [deep_rl_zoo/ngu/agent.py:397-402](), [deep_rl_zoo/agent57/agent.py:449-454]()

### Intrinsic Reward Normalization

```mermaid
graph TB
    subgraph "Running Statistics"
        RewardStream["Intrinsic Rewards<br/>r_int,1, r_int,2, ..."]
        RunningMean["Running Mean<br/>μ_t = μ_t-1 + (r_t - μ_t-1)/n"]
        RunningVar["Running Variance<br/>σ²_t = σ²_t-1 + (r_t - μ_t-1)(r_t - μ_t)"]
    end
    
    subgraph "Normalization"
        Normalize["Normalized Reward<br/>(r_int - μ) / √(σ² + ε)"]
        Clip["Clip<br/>clip(r_norm, -10, 10)"]
        FinalReward["Final Intrinsic Reward"]
    end
    
    subgraph "Usage in Returns"
        AugmentedReward["Augmented Reward<br/>r_t = r_ext + β * r_int"]
        Returns["GAE Returns<br/>Used in policy gradient"]
    end
    
    RewardStream --> RunningMean
    RewardStream --> RunningVar
    RunningMean --> Normalize
    RunningVar --> Normalize
    Normalize --> Clip
    Clip --> FinalReward
    
    FinalReward --> AugmentedReward
    AugmentedReward --> Returns
```

Intrinsic rewards are normalized using running statistics to maintain stable scales:

```python
# Update normalization statistics
self._int_reward_normalizer.update(intrinsic_reward)

# Normalize intrinsic reward
intrinsic_reward = self._int_reward_normalizer.normalize(intrinsic_reward)

# Clip to prevent extreme values
intrinsic_reward = torch.clamp(intrinsic_reward, -10, 10)
```

This is critical because intrinsic reward magnitudes vary significantly across training (initially large, decreasing as states become familiar). Normalization ensures consistent contribution to policy learning.

**Sources:** [deep_rl_zoo/ppo_icm/agent.py:401-405]()

---

## 7.4 Recurrent Networks and Sequence Learning

Recurrent networks (LSTMs) enable agents to handle partial observability and temporal dependencies. The repository implements sophisticated hidden state management, burn-in mechanisms, and sequence learning for algorithms like DRQN, R2D2, NGU, and Agent57.

### LSTM Network Integration

```mermaid
graph TB
    subgraph "Network Architecture"
        Input["Input: s_t, a_tm1, r_t<br/>[T, B, features]"]
        ConvBackbone["CNN Backbone<br/>NatureCnnBackboneNet"]
        Features["Flattened Features<br/>[T*B, feature_dim]"]
        
        Reshape["Reshape<br/>[T, B, feature_dim]"]
        LSTM["nn.LSTM<br/>hidden_size=512<br/>num_layers=1"]
        HiddenState["Hidden State<br/>(h_t, c_t)"]
        
        Output["LSTM Output<br/>[T, B, hidden_size]"]
        QHead["Q-value Head<br/>Linear layer"]
        QValues["Q-values<br/>[T, B, action_dim]"]
    end
    
    subgraph "Hidden State Management"
        InitHidden["get_initial_hidden_state(B)<br/>Returns (h_0, c_0)"]
        StoreHidden["Store hidden state<br/>In transition structure"]
        LoadHidden["Load hidden state<br/>From replay buffer"]
    end
    
    Input --> ConvBackbone
    ConvBackbone --> Features
    Features --> Reshape
    Reshape --> LSTM
    HiddenState --> LSTM
    LSTM --> Output
    LSTM --> HiddenState
    Output --> QHead
    QHead --> QValues
    
    InitHidden --> LSTM
    HiddenState --> StoreHidden
    StoreHidden --> LoadHidden
    LoadHidden --> LSTM
```

**LSTM State Initialization** [ngu/agent.py:321]():
```python
self._lstm_state = self._network.get_initial_hidden_state(batch_size=1)
```

Each actor maintains its own LSTM hidden state throughout an episode. At episode boundaries (`reset()`), the state is reinitialized. For learning, the initial hidden state of each unroll is stored in the replay buffer.

**Sources:** [deep_rl_zoo/ngu/agent.py:298-322](), [deep_rl_zoo/agent57/agent.py:335-358]()

### Burn-in Mechanism

```mermaid
graph TB
    subgraph "Unroll Structure with Burn-in"
        FullUnroll["Full Unroll<br/>Length = burn_in + unroll_length + 1"]
        BurnInSeq["Burn-in Sequence<br/>[0:burn_in]<br/>Warm up LSTM"]
        LearnSeq["Learning Sequence<br/>[burn_in:burn_in+unroll_length+1]<br/>Compute loss"]
    end
    
    subgraph "Burn-in Processing"
        InitHidden["Initial Hidden State<br/>From first timestep<br/>(h_0, c_0)"]
        BurnInUnroll["Burn-in Unroll<br/>Forward pass only<br/>No gradients"]
        WarmedHidden["Warmed Hidden State<br/>(h_burn, c_burn)"]
    end
    
    subgraph "Learning Processing"
        LearnForward["Learning Forward Pass<br/>With gradients"]
        ComputeLoss["Compute Retrace Loss<br/>On learning sequence"]
        Backward["Backward Pass<br/>Update networks"]
    end
    
    FullUnroll --> BurnInSeq
    FullUnroll --> LearnSeq
    
    InitHidden --> BurnInUnroll
    BurnInSeq --> BurnInUnroll
    BurnInUnroll --> WarmedHidden
    
    WarmedHidden --> LearnForward
    LearnSeq --> LearnForward
    LearnForward --> ComputeLoss
    ComputeLoss --> Backward
```

**Burn-in Implementation** [ngu/agent.py:585-592]():

```python
# Get initial hidden state, handle possible burn in
init_hidden_s = self._extract_first_step_hidden_state(transitions)
burn_transitions, learn_transitions = replay_lib.split_structure(
    transitions, TransitionStructure, self._burn_in
)

if burn_transitions is not None:
    # Burn in to generate warmed hidden states
    hidden_s, target_hidden_s = self._burn_in_unroll_q_networks(burn_transitions, init_hidden_s)
else:
    hidden_s = tuple(s.clone().to(device=self._device) for s in init_hidden_s)
    target_hidden_s = tuple(s.clone().to(device=self._device) for s in init_hidden_s)
```

The burn-in sequence allows the LSTM to build up appropriate hidden state based on recent history before computing learning targets. This is critical for stable learning in POMDPs.

**Key Configuration**:
- R2D2 Atari: `burn_in=40`, `unroll_length=80` [r2d2/run_atari.py:60-66]()
- R2D2 Classic: `burn_in=0`, `unroll_length=15` [r2d2/run_classic.py:59-65]()

**Sources:** [deep_rl_zoo/ngu/agent.py:811-855](), [deep_rl_zoo/agent57/agent.py:887-940]()

### Sequence Storage and Retrieval

```mermaid
graph TB
    subgraph "Transition Structure"
        TransStruct["TransitionStructure<br/>NamedTuple definition"]
        Fields["s_t: state<br/>a_t: action<br/>r_t: reward<br/>done: terminal<br/>init_h: LSTM hidden h<br/>init_c: LSTM cell c"]
    end
    
    subgraph "Actor Storage"
        ActorCollect["Actor collects unroll<br/>Stores first-step hidden state"]
        UnrollSeq["Unroll: [(s_0,a_0,r_0,h_0,c_0),<br/>(s_1,a_1,r_1,None,None),<br/>...,<br/>(s_T,a_T,r_T,None,None)]"]
        QueuePut["queue.put(unroll)"]
    end
    
    subgraph "Learner Retrieval"
        ReplayAdd["replay.add(unroll, priority)"]
        ReplaySample["replay.sample(batch_size)<br/>Returns time-major"]
        BatchShape["Batch Shape<br/>[T, B, ...]"]
        ExtractHidden["Extract hidden state<br/>Only from t=0<br/>[B, num_layers, hidden_size]"]
    end
    
    TransStruct --> Fields
    Fields --> ActorCollect
    ActorCollect --> UnrollSeq
    UnrollSeq --> QueuePut
    QueuePut --> ReplayAdd
    ReplayAdd --> ReplaySample
    ReplaySample --> BatchShape
    BatchShape --> ExtractHidden
```

**Hidden State Extraction** [ngu/agent.py:857-874]():

```python
def _extract_first_step_hidden_state(self, transitions: NguTransition) -> HiddenState:
    # We only need the first step hidden states in replay
    # Shape: [batch_size, num_lstm_layers, lstm_hidden_size]
    init_h = torch.from_numpy(transitions.init_h[0:1]).squeeze(0).to(device=self._device, dtype=torch.float32)
    init_c = torch.from_numpy(transitions.init_c[0:1]).squeeze(0).to(device=self._device, dtype=torch.float32)
    
    # Swap batch and num_lstm_layers axis
    init_h = init_h.swapaxes(0, 1)  # [num_layers, batch_size, hidden_size]
    init_c = init_c.swapaxes(0, 1)
    
    return (init_h, init_c)
```

Only the initial hidden state of each unroll is stored and retrieved. Intermediate hidden states are recomputed during learning through forward passes.

**Sources:** [deep_rl_zoo/ngu/agent.py:857-874](), [deep_rl_zoo/agent57/agent.py:942-968]()

### Time-Major Data Format

```mermaid
graph LR
    subgraph "Batch-Major (Standard)"
        BatchMajor["Shape: [B, T, ...]<br/>Batch first"]
        BatchIter["Iterate over batch<br/>Process each sequence"]
    end
    
    subgraph "Time-Major (Recurrent)"
        TimeMajor["Shape: [T, B, ...]<br/>Time first"]
        TimeIter["Iterate over time<br/>Single LSTM forward pass"]
        Efficient["More efficient<br/>Better GPU utilization"]
    end
    
    subgraph "Conversion"
        Transpose["torch.transpose(0, 1)<br/>Swap dimensions"]
    end
    
    BatchMajor --> Transpose
    Transpose --> TimeMajor
    TimeMajor --> TimeIter
    TimeIter --> Efficient
```

Time-major format `[T, B, ...]` is required for efficient LSTM processing:

```python
# Replay configured for time-major storage
replay = replay_lib.PrioritizedReplay(
    capacity=FLAGS.replay_capacity,
    structure=agent.TransitionStructure,
    time_major=True,  # Store as [T, B, ...]
    ...
)
```

This allows processing entire sequences through LSTM in a single forward pass, rather than iterating over the batch dimension. PyTorch's LSTM expects time-major input by default.

**Sources:** [deep_rl_zoo/r2d2/run_atari.py:194](), [deep_rl_zoo/r2d2/run_classic.py:156]()

---

## 7.5 Advanced Loss Functions

The repository implements several sophisticated loss functions beyond standard temporal difference learning, including Retrace for off-policy learning, V-trace for distributed training, transformed Bellman operators for value function squashing, and distributional losses for modeling return distributions.

### Retrace: Off-Policy Sequence Learning

```mermaid
graph TB
    subgraph "Retrace Algorithm"
        Inputs["Inputs<br/>q_tm1: online Q-values [T,B,A]<br/>q_t: target Q-values [T,B,A]<br/>a_tm1, a_t: actions [T,B]<br/>r_t: rewards [T,B]<br/>π_t: target policy [T,B,A]<br/>μ_t: behavior policy [T,B]"]
        
        ImportanceRatio["Importance Ratio<br/>c_t = min(1, π(a_t)/μ(a_t)) * λ"]
        
        OffPolicyReturn["Off-Policy Return<br/>G_t = r_t + γ * (∑_a π(a)*Q(s',a) + c_t*(Q(s',a_t) - ∑_a π(a)*Q(s',a)))"]
        
        RecursiveBackup["Recursive Backup<br/>G_t = r_t + γ*c_t*G_t+1 + γ*(1-c_t)*V_t+1"]
        
        TDError["TD Error<br/>δ_t = G_t - Q(s_t, a_t)"]
        
        Loss["Loss<br/>L = 0.5 * δ_t²"]
    end
    
    Inputs --> ImportanceRatio
    Inputs --> OffPolicyReturn
    ImportanceRatio --> OffPolicyReturn
    OffPolicyReturn --> RecursiveBackup
    RecursiveBackup --> TDError
    TDError --> Loss
```

**Retrace Implementation** [nonlinear_bellman.py:77-128]():

```python
def transformed_retrace(
    q_tm1: torch.Tensor,  # [T, B, A]
    q_t: torch.Tensor,
    a_tm1: torch.Tensor,  # [T, B]
    a_t: torch.Tensor,
    r_t: torch.Tensor,  # [T, B]
    discount_t: torch.Tensor,
    pi_t: torch.Tensor,  # [T, B, A]
    mu_t: torch.Tensor,  # [T, B]
    lambda_: float,
    eps: float = 1e-8,
    tx_pair: TxPair = IDENTITY_PAIR,
) -> base.LossOutput:
    """Calculates transformed Retrace errors."""
    
    # Compute importance sampling ratio, clipped at 1.0
    pi_a_t = base.batched_index(pi_t, a_t)
    c_t = torch.minimum(torch.tensor(1.0), pi_a_t / (mu_t + eps)) * lambda_
    
    # Compute target using transformed bellman operator
    with torch.no_grad():
        target_tm1 = transformed_general_off_policy_returns_from_action_values(
            tx_pair, q_t, a_t, r_t, discount_t, c_t, pi_t
        )
    
    # Compute TD error and loss
    q_a_tm1 = base.batched_index(q_tm1, a_tm1)
    td_error = target_tm1 - q_a_tm1
    loss = 0.5 * td_error**2
    
    return base.LossOutput(loss, value_learning.QExtra(target=target_tm1, td_error=td_error))
```

Key properties of Retrace:
- **Safe off-policy learning**: Importance sampling ratio clipped at 1.0 prevents high variance
- **Multi-step returns**: Uses λ to control mixing of 1-step to n-step returns
- **Sequence-aware**: Handles correlations in sequential data from recurrent networks

**Sources:** [deep_rl_zoo/nonlinear_bellman.py:77-128]()

### Transformed Bellman Operators

```mermaid
graph TB
    subgraph "Transform Pairs"
        Identity["IDENTITY_PAIR<br/>h(x) = x<br/>h⁻¹(x) = x"]
        SignedHyperbolic["SIGNED_HYPERBOLIC_PAIR<br/>h(x) = sign(x)(√(|x|+1) - 1)<br/>h⁻¹(x) = sign(x)(x² + 2|x|)"]
        SignedLogp1["SIGNED_LOGP1_PAIR<br/>h(x) = sign(x)log(|x|+1)<br/>h⁻¹(x) = sign(x)(e^|x| - 1)"]
    end
    
    subgraph "Transformation Application"
        QValues["Q-values<br/>q(s,a)"]
        Transform["Transform<br/>h⁻¹(q)"]
        BellmanOp["Bellman Operator<br/>r + γ * h⁻¹(q')"]
        InverseTransform["Inverse Transform<br/>h(r + γ * h⁻¹(q'))"]
        Target["Target Value<br/>ŷ"]
    end
    
    subgraph "Benefits"
        Stability["Improved Stability<br/>Bounded gradients"]
        LargeRewards["Handle Large Rewards<br/>Squashing function"]
        Convergence["Faster Convergence<br/>Better scaling"]
    end
    
    Identity -.Example.-> Transform
    SignedHyperbolic -.Used in.-> Transform
    SignedLogp1 -.Alternative.-> Transform
    
    QValues --> Transform
    Transform --> BellmanOp
    BellmanOp --> InverseTransform
    InverseTransform --> Target
    
    Target --> Stability
    Target --> LargeRewards
    Target --> Convergence
```

**Transform Pair Definition** [nonlinear_bellman.py:43-54]():

```python
class TxPair(NamedTuple):
    apply: Callable[[Any], Any]      # h(x)
    apply_inv: Callable[[Any], Any]  # h⁻¹(x)

# Signed hyperbolic transform (most common)
SIGNED_HYPERBOLIC_PAIR = TxPair(
    transforms.signed_hyperbolic,   # h(x) = sign(x)(√(|x|+1) - 1)
    transforms.signed_parabolic      # h⁻¹(x) = sign(x)(x² + 2|x|)
)
```

**Usage in NGU** [ngu/agent.py:694-711]():

```python
if self._transformed_retrace:
    transform_tx_pair = nonlinear_bellman.SIGNED_HYPERBOLIC_PAIR
else:
    transform_tx_pair = nonlinear_bellman.IDENTITY_PAIR

# Compute retrace loss with transformation
retrace_out = nonlinear_bellman.transformed_retrace(
    q_tm1=q_t[:-1],
    q_t=target_q_t[1:],
    a_tm1=a_t[:-1],
    a_t=a_t[1:],
    r_t=r_t[1:],
    discount_t=discount_t[1:],
    pi_t=target_policy_probs[1:],
    mu_t=behavior_prob_a_t[1:],
    lambda_=self._retrace_lambda,
    tx_pair=transform_tx_pair,
)
```

The signed hyperbolic transform compresses large values while preserving sign, leading to more stable learning when rewards or values vary significantly.

**Sources:** [deep_rl_zoo/nonlinear_bellman.py:43-74](), [deep_rl_zoo/ngu/agent.py:664-718]()

### Agent57 Dual Q-Network Loss

```mermaid
graph TB
    subgraph "Agent57 Q-Network Architecture"
        Input["Network Input<br/>s_t, a_tm1, r_ext, r_int, policy_idx"]
        SharedLSTM["Shared LSTM Layers<br/>Process sequences"]
        
        ExtBranch["Extrinsic Branch<br/>Linear → ext_q_values"]
        IntBranch["Intrinsic Branch<br/>Linear → int_q_values"]
    end
    
    subgraph "Dual Loss Computation"
        ExtRetrace["Extrinsic Retrace Loss<br/>Uses r_ext, β=0"]
        IntRetrace["Intrinsic Retrace Loss<br/>Uses r_int, β=1"]
        
        CombinedLoss["Combined Loss<br/>0.8 * ext_loss + 0.2 * int_loss"]
    end
    
    subgraph "Action Selection"
        ExtQ["ext_q_t"]
        IntQ["int_q_t"]
        Transform["Transformed Q<br/>h(h⁻¹(ext_q) + β*h⁻¹(int_q))"]
        GreedyAction["Greedy Action<br/>argmax(transformed_q)"]
    end
    
    Input --> SharedLSTM
    SharedLSTM --> ExtBranch
    SharedLSTM --> IntBranch
    
    ExtBranch --> ExtRetrace
    IntBranch --> IntRetrace
    ExtRetrace --> CombinedLoss
    IntRetrace --> CombinedLoss
    
    ExtBranch --> ExtQ
    IntBranch --> IntQ
    ExtQ --> Transform
    IntQ --> Transform
    Transform --> GreedyAction
```

**Dual Q-Network Loss** [agent57/agent.py:633-686]():

```python
# Compute retrace loss for both extrinsic and intrinsic Q-networks
ext_retrace_loss, ext_priorities = self._calc_retrace_loss(
    learn_transitions, ext_q_t, target_ext_q_t.detach()
)
int_retrace_loss, int_priorities = self._calc_retrace_loss(
    learn_transitions, int_q_t, target_int_q_t.detach()
)

# Combine losses with importance sampling weights
loss = torch.mean((ext_retrace_loss + int_retrace_loss) * weights.detach())

# Combined priorities favor extrinsic learning
priorities = 0.8 * ext_priorities + 0.2 * int_priorities
```

**Transformed Q Combination** [agent57/agent.py:89-97]():

```python
def compute_transformed_q(ext_q: torch.Tensor, int_q: torch.Tensor, beta: torch.Tensor) -> torch.Tensor:
    """Returns transformed state-action values from ext_q and int_q."""
    return transforms.signed_hyperbolic(
        transforms.signed_parabolic(ext_q) + beta * transforms.signed_parabolic(int_q)
    )
```

The transformation ensures that:
1. Extrinsic and intrinsic Q-values are on comparable scales before mixing
2. The combined Q-value remains bounded
3. Different β values smoothly interpolate between exploitation (β=0) and exploration (β→∞)

**Sources:** [deep_rl_zoo/agent57/agent.py:89-97](), [deep_rl_zoo/agent57/agent.py:633-795]()

### Priority Calculation for Distributed Learning

```mermaid
graph TB
    subgraph "TD Error Computation"
        TDError["TD Errors<br/>δ_t = target - prediction<br/>[T, B]"]
        AbsError["Absolute Error<br/>|δ_t|"]
    end
    
    subgraph "Sequence-Level Aggregation"
        MaxError["Max over time<br/>max_t |δ_t|"]
        MeanError["Mean over time<br/>mean_t |δ_t|"]
        MixPriority["Mixed Priority<br/>η * max + (1-η) * mean"]
    end
    
    subgraph "Priority Storage"
        BatchPriority["Batch Priorities<br/>[B]"]
        UpdateReplay["replay.update_priorities<br/>(indices, priorities)"]
        MaxSeen["Track max_seen_priority<br/>For new items"]
    end
    
    TDError --> AbsError
    AbsError --> MaxError
    AbsError --> MeanError
    MaxError --> MixPriority
    MeanError --> MixPriority
    MixPriority --> BatchPriority
    BatchPriority --> UpdateReplay
    BatchPriority --> MaxSeen
```

**Priority Calculation** (used in R2D2, NGU, Agent57):

```python
def calculate_dist_priorities_from_td_error(td_error: torch.Tensor, priority_eta: float) -> np.ndarray:
    """
    Calculate priorities from TD errors for distributed RL algorithms.
    
    Args:
        td_error: TD errors with shape [T, B]
        priority_eta: mixing coefficient η ∈ [0, 1]
    
    Returns:
        Priorities with shape [B]
    """
    abs_td_error = torch.abs(td_error)
    max_error = torch.max(abs_td_error, dim=0)[0]  # [B]
    mean_error = torch.mean(abs_td_error, dim=0)   # [B]
    priorities = priority_eta * max_error + (1 - priority_eta) * mean_error
    return priorities.detach().cpu().numpy()
```

The mixing parameter `priority_eta` (typically 0.9) gives more weight to maximum TD error, ensuring sequences with any large error are replayed frequently. This is important for recurrent learning where correcting a single critical error can improve the entire sequence.

**Sources:** [deep_rl_zoo/ngu/agent.py:714-715](), [deep_rl_zoo/agent57/agent.py:790]()

---

This concludes the Advanced Topics documentation. These systems represent the cutting edge of deep reinforcement learning implementation, enabling algorithms to handle sparse rewards, partial observability, high-dimensional state spaces, and complex temporal dependencies. The modular design allows researchers to mix and match components when developing new algorithms.

---

