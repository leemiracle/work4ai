<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 10 TrackMania Competition · fetched 2026-12-07 -->

# TrackMania Competition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [readme/competition.md](readme/competition.md)
- [tmrl/tuto/competition/competition_eval.py](tmrl/tuto/competition/competition_eval.py)
- [tmrl/tuto/competition/custom_actor_module.py](tmrl/tuto/competition/custom_actor_module.py)

</details>



This page documents the **TrackMania Roborace League**, an open research competition for vision-based autonomous racing in TrackMania 2020. The competition provides a standardized benchmark for evaluating real-time self-driving policies using only camera observations and vehicle telemetry.

For information about setting up the TrackMania environment itself, see [TrackMania Environment Integration](#7). For details about implementing custom training algorithms, see [Library Tutorial: Building Custom Pipelines](#9).

---

## Competition Overview

The TrackMania Roborace League evaluates autonomous racing policies on the `tmrl-test.Map.Gbx` benchmark track. Participants implement the `ActorModule` interface to create racing policies using any methodology (deep RL, classical control, or other approaches). Submissions are evaluated based on lap completion time over multiple runs.

The competition features two categories:

- **Official Competition**: Real-world-like constraints using only camera images, speed, gear, and RPM
- **Freestyle "Off" Competition**: Custom environments leveraging additional game API access

**Key Facts:**

| Aspect | Specification |
|--------|--------------|
| **Track** | `tmrl-test.Map.Gbx` (provided in `TmrlData/resources`) |
| **Control Frequency** | 20 Hz |
| **Action Space** | 3 continuous floats [-1.0, 1.0]: gas, brake, steering |
| **Evaluation Metric** | Mean lap time over 10 runs |
| **Target Performance** | ~32s (superhuman, held by professional player) |

Sources: [readme/competition.md:1-98]()

---

## Competition Structure

### Official Competition (Beta Iteration)

The official competition uses the `Full` environment configuration, designed for real-world applicability:

```mermaid
graph TB
    subgraph "Observation Space"
        ImgHist["Image History<br/>4 × grayscale/color<br/>IMG_WIDTH × IMG_HEIGHT"]
        Speed["Speed (float)"]
        Gear["Gear (float)"]
        RPM["RPM (float)"]
        ActBuf["Action Buffer<br/>2 previous actions"]
    end
    
    subgraph "ActorModule Interface"
        Act["act(obs, test=True)<br/>→ np.array[3]"]
        Forward["forward(obs, test, compute_logprob)<br/>(optional for training)"]
    end
    
    subgraph "Action Space"
        Gas["Gas [-1.0, 1.0]"]
        Brake["Brake [-1.0, 1.0]"]
        Steer["Steering [-1.0, 1.0]"]
    end
    
    ImgHist --> Act
    Speed --> Act
    Gear --> Act
    RPM --> Act
    ActBuf --> Act
    
    Act --> Gas
    Act --> Brake
    Act --> Steer
    
    style Act fill:#e1f5ff
    style ImgHist fill:#fff4e1
```

**Official Competition: Observation and Action Spaces**

**Configurable Parameters:**

Participants may customize the following in `config.json`, within specified bounds:

| Parameter | Allowed Range | Default | Description |
|-----------|---------------|---------|-------------|
| `WINDOW_WIDTH` | [256, 958] | 256 | Game window width |
| `WINDOW_HEIGHT` | [128, 488] | 128 | Game window height |
| `IMG_WIDTH` | Any | 64 | Observation image width |
| `IMG_HEIGHT` | Any | 64 | Observation image height |
| `IMG_GRAYSCALE` | true/false | true | Grayscale vs color images |
| `IMG_HIST_LEN` | Any | 4 | Number of images in history |

Sources: [readme/competition.md:67-85](), [tmrl/tuto/competition/custom_actor_module.py:182-199]()

---

### Freestyle "Off" Competition

The freestyle competition accepts custom environments that may use additional game data (e.g., OpenPlanet API access, track position, simulation pausing). These submissions showcase approaches less applicable to real-world robotics but potentially relevant to game AI development.

**Current Leaderboard Example:**

| Rank | Team | Time (mean ± std) | Approach |
|------|------|-------------------|----------|
| 🐉 1 | Laurens Neinders | 38.737 ± 0.398 | SAC with track map encoding |
| 🐎 2 | - | - | - |

Sources: [readme/competition.md:38-64]()

---

## Submission Requirements

### ActorModule Interface

All submissions must implement the `ActorModule` interface. The only required method is `act()`:

```python
# From tmrl.actor import ActorModule (or TorchActorModule for PyTorch)

class MyActorModule(TorchActorModule):
    def act(self, obs, test=False):
        """
        Required method: compute action from observation.
        
        Args:
            obs: Observation from environment (structure depends on config.json)
            test: True during evaluation, False during training
            
        Returns:
            numpy.array: shape (3,), values in [-1.0, 1.0]
        """
        # Implementation here
        pass
```

The `observation_space` and `action_space` are passed to `__init__`:

```python
def __init__(self, observation_space, action_space):
    super().__init__(observation_space, action_space)
    # Initialize your model here
```

Sources: [tmrl/tuto/competition/custom_actor_module.py:425-570]()

---

### JSON Serialization Requirement

**Security Constraint:** The competition **does not accept pickle files** due to security risks. Participants must serialize model weights in human-readable JSON format.

```mermaid
graph LR
    subgraph "Training Phase"
        TrainModel["Train ActorModule<br/>with weights"]
        SaveJSON["save(path)<br/>JSON serialization"]
        WeightsFile["weights.json<br/>(human-readable)"]
    end
    
    subgraph "Evaluation Phase"
        LoadJSON["load(path, device)<br/>JSON deserialization"]
        EvalModel["ActorModule<br/>loaded weights"]
        CompEval["competition_eval.py<br/>runs 10 episodes"]
    end
    
    TrainModel --> SaveJSON
    SaveJSON --> WeightsFile
    WeightsFile --> LoadJSON
    LoadJSON --> EvalModel
    EvalModel --> CompEval
    
    style WeightsFile fill:#fff4e1
    style CompEval fill:#e1f5ff
```

**JSON Serialization Flow for Competition Submission**

**Implementation Pattern:**

Participants must override `save()` and `load()` methods:

```python
import json
import torch

class TorchJSONEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, torch.Tensor):
            return obj.cpu().detach().numpy().tolist()
        return json.JSONEncoder.default(self, obj)

class TorchJSONDecoder(json.JSONDecoder):
    def __init__(self, *args, **kwargs):
        super().__init__(object_hook=self.object_hook, *args, **kwargs)
    
    def object_hook(self, dct):
        for key in dct.keys():
            if isinstance(dct[key], list):
                dct[key] = torch.Tensor(dct[key])
        return dct

class MyActorModule(TorchActorModule):
    def save(self, path):
        with open(path, 'w') as json_file:
            json.dump(self.state_dict(), json_file, cls=TorchJSONEncoder)
    
    def load(self, path, device):
        self.device = device
        with open(path, 'r') as json_file:
            state_dict = json.load(json_file, cls=TorchJSONDecoder)
        self.load_state_dict(state_dict)
        self.to_device(device)
        return self
```

Sources: [tmrl/tuto/competition/custom_actor_module.py:398-494]()

---

## Evaluation Process

### Evaluation Script

The competition uses `competition_eval.py` to evaluate submissions:

```mermaid
graph TB
    subgraph "Setup"
        ConfigJSON["config.json<br/>SLEEP_TIME_AT_RESET=0.0"]
        ActorImpl["custom_actor_module.py<br/>MyActorModule implementation"]
        Weights["trained_weights.json"]
    end
    
    subgraph "Evaluation Script"
        LoadActor["Import MyActorModule"]
        CreateEnv["env_cls = GenericGymEnv<br/>with save_replays=True"]
        CreateWorker["RolloutWorker<br/>standalone=True"]
        RunEpisodes["rw.run_episodes()<br/>10 episodes"]
    end
    
    subgraph "Scoring"
        CheckCrashes["Count crashes<br/>(episode resets)"]
        RecordTimes["Record completion times"]
        CalcMean["Mean time ± std"]
        ApplyPenalty["Penalty: +10s per crash<br/>Eliminate after 3 crashes"]
    end
    
    ConfigJSON --> LoadActor
    ActorImpl --> LoadActor
    Weights --> LoadActor
    LoadActor --> CreateEnv
    CreateEnv --> CreateWorker
    CreateWorker --> RunEpisodes
    RunEpisodes --> CheckCrashes
    CheckCrashes --> RecordTimes
    RecordTimes --> ApplyPenalty
    ApplyPenalty --> CalcMean
    
    style RunEpisodes fill:#e1f5ff
    style CalcMean fill:#ffe1e1
```

**Competition Evaluation Pipeline**

**Key Components:**

The evaluation script [tmrl/tuto/competition/competition_eval.py:1-38]() performs the following:

1. **Import Custom ActorModule:** 
   ```python
   from custom_actor_module import MyActorModule
   ```

2. **Configure Environment with Replay Saving:**
   ```python
   config = cfg_obj.CONFIG_DICT
   config['interface_kwargs'] = {'save_replays': True}
   env_cls = partial(GenericGymEnv, id=cfg.RTGYM_VERSION, gym_kwargs={"config": config})
   ```

3. **Create Standalone Worker:**
   ```python
   rw = RolloutWorker(env_cls=env_cls,
                      actor_module_cls=MyActorModule,
                      device='cpu',  # Competition evaluates on CPU
                      obs_preprocessor=obs_preprocessor,
                      standalone=True)
   ```

4. **Run Episodes:**
   ```python
   rw.run_episodes()  # Executes multiple test episodes
   ```

**Scoring Rules:**

| Event | Impact |
|-------|--------|
| **Normal completion** | Record lap time |
| **Crash (episode reset)** | Skip this episode, add +10s penalty to next episode |
| **3rd crash** | Submission eliminated |
| **Final score** | Mean of valid lap times (with penalties) |

**Hardware Specification:**

Submissions must run at 20Hz on the evaluation hardware:
- **CPU:** Intel i7-12700H
- **GPU:** RTX 3080-Ti (laptop)
- **OS:** Windows 11
- **Concurrency:** TrackMania 2020 running in parallel

Sources: [readme/competition.md:83-102](), [tmrl/tuto/competition/competition_eval.py:1-38]()

---

## Creating Competition Entries

### Tutorial Pipeline

The competition tutorial [tmrl/tuto/competition/custom_actor_module.py:1-883]() provides a complete reference implementation using SAC (Soft Actor-Critic) with a CNN+MLP architecture.

```mermaid
graph TB
    subgraph "Model Components"
        VanillaCNN["VanillaCNN<br/>4 conv layers<br/>processes image history"]
        MLP["MLP<br/>256-256 layers<br/>processes features + telemetry"]
        ActorHead["Actor Head<br/>mu_layer, log_std_layer<br/>Gaussian distribution"]
        CriticHead["Critic Head<br/>Q-value output"]
    end
    
    subgraph "ActorModule"
        MyActorModule["MyActorModule<br/>(TorchActorModule)"]
        ActMethod["act(obs, test)<br/>→ action"]
        ForwardMethod["forward(obs, test, compute_logprob)<br/>→ (action, logprob)"]
        SaveLoad["save(path) / load(path, device)<br/>JSON serialization"]
    end
    
    subgraph "Training Agent"
        SACAgent["SACTrainingAgent<br/>(TrainingAgent)"]
        TrainMethod["train(batch)<br/>→ loss metrics"]
        GetActorMethod["get_actor()<br/>→ ActorModule copy"]
    end
    
    subgraph "TMRL Integration"
        TrainingOffline["TrainingOffline<br/>orchestrates training loop"]
        Trainer["Trainer<br/>runs on GPU machine"]
        RolloutWorker["RolloutWorker<br/>collects samples"]
        Server["Server<br/>coordinates communication"]
    end
    
    VanillaCNN --> MLP
    MLP --> ActorHead
    MLP --> CriticHead
    
    ActorHead --> MyActorModule
    MyActorModule --> ActMethod
    MyActorModule --> ForwardMethod
    MyActorModule --> SaveLoad
    
    CriticHead --> SACAgent
    MyActorModule --> SACAgent
    SACAgent --> TrainMethod
    SACAgent --> GetActorMethod
    
    SACAgent --> TrainingOffline
    TrainingOffline --> Trainer
    MyActorModule --> RolloutWorker
    
    Trainer --> Server
    RolloutWorker --> Server
    
    style MyActorModule fill:#e1f5ff
    style SACAgent fill:#ffe1e1
```

**Competition Tutorial Architecture**

### Model Architecture Example

The tutorial implements a hybrid CNN+MLP model suitable for the `Full` environment:

**CNN Processing (VanillaCNN):**

[tmrl/tuto/competition/custom_actor_module.py:295-386]()

- **Input:** Image history (default: 4 × 64×64 grayscale)
- **Layers:**
  - Conv2d(4→64, kernel=8, stride=2)
  - Conv2d(64→64, kernel=4, stride=2)
  - Conv2d(64→128, kernel=4, stride=2)
  - Conv2d(128→128, kernel=4, stride=2)
- **Output:** Flattened feature vector

**MLP Processing:**

- **Input:** CNN features + speed + gear + RPM + 2 previous actions (+ current action for critic)
- **Layers:** Linear(input_dim → 256 → 256 → output_dim)
- **Activations:** ReLU between layers

**Actor Output:**

- **Mean layer:** Linear(256 → 3)
- **Log-std layer:** Linear(256 → 3), clamped to [LOG_STD_MIN=-20, LOG_STD_MAX=2]
- **Distribution:** Multivariate Gaussian (Normal)
- **Final activation:** Tanh squashing to [-1.0, 1.0]

Sources: [tmrl/tuto/competition/custom_actor_module.py:233-616]()

---

### Training Configuration

Participants may customize training hyperparameters:

**Key Parameters in Tutorial:**

| Parameter | Value | Location | Description |
|-----------|-------|----------|-------------|
| `epochs` | `cfg.TMRL_CONFIG["MAX_EPOCHS"]` | config.json | Training epochs |
| `rounds` | `cfg.TMRL_CONFIG["ROUNDS_PER_EPOCH"]` | config.json | Rounds per epoch |
| `steps` | `cfg.TMRL_CONFIG["TRAINING_STEPS_PER_ROUND"]` | config.json | Steps per round |
| `memory_size` | `cfg.TMRL_CONFIG["MEMORY_SIZE"]` | config.json | Replay buffer size |
| `batch_size` | `cfg.TMRL_CONFIG["BATCH_SIZE"]` | config.json | Training batch size |
| `gamma` | 0.995 | Training agent | Discount factor |
| `polyak` | 0.995 | Training agent | Target network update rate |
| `alpha` | 0.01 | Training agent | Entropy coefficient |
| `lr_actor` | 0.00001 | Training agent | Actor learning rate |
| `lr_critic` | 0.00005 | Training agent | Critic learning rate |

**SAC Training Agent Implementation:**

The tutorial implements SAC [tmrl/tuto/competition/custom_actor_module.py:646-790]() with:

1. **Actor-Critic Architecture:**
   - 1 actor network (MyActorModule)
   - 2 critic networks (Q1, Q2) to reduce overestimation bias
   - Target networks updated via Polyak averaging

2. **Training Step:**
   ```python
   def train(self, batch):
       o, a, r, o2, d, _ = batch  # Decompose batch
       
       # Sample action from current policy
       pi, logp_pi = self.model.actor(obs=o, test=False, compute_logprob=True)
       
       # Compute Q-values
       q1 = self.model.q1(o, a)
       q2 = self.model.q2(o, a)
       
       # Compute target value
       with torch.no_grad():
           a2, logp_a2 = self.model.actor(o2)
           q_pi_targ = min(self.model_target.q1(o2, a2), self.model_target.q2(o2, a2))
           backup = r + self.gamma * (1 - d) * (q_pi_targ - self.alpha_t * logp_a2)
       
       # Update critics
       loss_q = ((q1 - backup)**2 + (q2 - backup)**2).mean()
       self.q_optimizer.zero_grad()
       loss_q.backward()
       self.q_optimizer.step()
       
       # Update actor
       q_pi = min(self.model.q1(o, pi), self.model.q2(o, pi))
       loss_pi = (self.alpha_t * logp_pi - q_pi).mean()
       self.pi_optimizer.zero_grad()
       loss_pi.backward()
       self.pi_optimizer.step()
       
       # Update target networks
       # ... Polyak averaging ...
   ```

Sources: [tmrl/tuto/competition/custom_actor_module.py:72-124](), [tmrl/tuto/competition/custom_actor_module.py:646-790]()

---

## Running the Competition Pipeline

### Distributed Training Setup

The tutorial supports distributed training across multiple machines:

```mermaid
graph LR
    subgraph "Machine 1: Server"
        ServerProc["python custom_actor_module.py<br/>--server"]
    end
    
    subgraph "Machine 2: Trainer (GPU)"
        TrainerProc["python custom_actor_module.py<br/>--trainer"]
        GPU["GPU Training<br/>cuda:0"]
    end
    
    subgraph "Machine 3: Worker (Game)"
        WorkerProc["python custom_actor_module.py<br/>--worker"]
        TM20["TrackMania 2020<br/>Environment"]
    end
    
    TrainerProc --> GPU
    WorkerProc --> TM20
    
    TrainerProc <-->|"samples<br/>weights"| ServerProc
    WorkerProc <-->|"samples<br/>weights"| ServerProc
    
    style GPU fill:#ffe1e1
    style TM20 fill:#e1ffe1
```

**Distributed Training Deployment**

**Network Configuration:**

Edit `config.json` on all machines:

```json
{
  "LOCALHOST_WORKER": false,
  "LOCALHOST_TRAINER": false,
  "PUBLIC_IP_SERVER": "<ip.of.the.server>",
  "PORT": 55555,
  "PASSWORD": "your_secure_password",
  "TLS": true  // Required for Internet training
}
```

**Launch Commands:**

1. **Start Server (any machine):**
   ```bash
   python custom_actor_module.py --server
   ```

2. **Start Trainer (GPU machine):**
   ```bash
   python custom_actor_module.py --trainer
   ```

3. **Start Worker(s) (game machine(s)):**
   ```bash
   python custom_actor_module.py --worker
   ```

4. **Test Trained Model (standalone):**
   ```bash
   python custom_actor_module.py --test
   ```

Sources: [tmrl/tuto/competition/custom_actor_module.py:20-45](), [tmrl/tuto/competition/custom_actor_module.py:840-883]()

---

## Submission Process

### Required Files

A complete competition submission includes:

1. **Python Script:** `custom_actor_module.py` (or custom name) implementing `MyActorModule`
2. **Trained Weights:** JSON file (e.g., `trained_weights.json`) with serialized model parameters
3. **Configuration:** `config.json` with `ENV` section (remove personal information)
4. **Team Information:** Name, description, optional video/repository links

**Submission Format:**

Create a discussion thread in the [GitHub Discussions](https://github.com/trackmania-rl/tmrl/discussions) section:

- **Thread Title:** "[Competition Submission] Team Name"
- **Attachments:** Python script, JSON weights, config.json
- **Description:** Approach summary, training details, any supporting materials

### Verification Checklist

Before submitting, verify:

- [ ] `ActorModule.act()` method implemented and tested
- [ ] Weights saved as JSON (not pickle)
- [ ] Custom `save()` and `load()` methods implemented
- [ ] Runs at 20Hz on evaluation hardware specs
- [ ] Config window dimensions within allowed bounds [256×128 to 958×488]
- [ ] Uses official action space (3 continuous values)
- [ ] Tested with `competition_eval.py` script
- [ ] `SLEEP_TIME_AT_RESET` set to 0.0 for evaluation

Sources: [readme/competition.md:106-119]()

---

## Advanced Topics

### Custom Observation Preprocessors

Participants may define custom observation preprocessing:

```python
# In custom_actor_module.py
def obs_preprocessor(obs):
    """
    Custom preprocessing applied to observations before feeding to ActorModule.
    
    Args:
        obs: Raw observation from environment
        
    Returns:
        Preprocessed observation
    """
    # Custom preprocessing logic
    return processed_obs
```

The evaluation script attempts to import this:

```python
# From competition_eval.py
try:
    from custom_actor_module import obs_preprocessor
except Exception as e:
    obs_preprocessor = cfg_obj.OBS_PREPROCESSOR  # Use default
```

Sources: [tmrl/tuto/competition/custom_actor_module.py:158-159](), [tmrl/tuto/competition/competition_eval.py:26-28]()

---

### Alternative Approaches

The competition accepts any methodology that implements `ActorModule`:

**Non-RL Approaches:**
- Classical control (PID, MPC, etc.)
- Search-based planning
- Imitation learning from human demonstrations
- Hybrid approaches

**Alternative RL Algorithms:**
- Model-based RL
- Policy gradient methods (PPO, TRPO)
- Evolutionary strategies
- Custom algorithms

Participants using non-RL approaches should:
1. Wrap their policy in `ActorModule.act()`
2. Use the `GenericGymEnv` for testing
3. Implement JSON serialization for any learned parameters

Sources: [readme/competition.md:13-16]()

---

## Configuration Reference

### Full Environment Config

Example `config.json` entry for official competition:

```json
{
  "ENV": {
    "RTGYM_INTERFACE": "TM20FULL",
    "WINDOW_WIDTH": 256,
    "WINDOW_HEIGHT": 128,
    "SLEEP_TIME_AT_RESET": 1.5,  // Set to 0.0 for evaluation
    "IMG_HIST_LEN": 4,
    "IMG_WIDTH": 64,
    "IMG_HEIGHT": 64,
    "IMG_GRAYSCALE": true,
    "RTGYM_CONFIG": {
      "time_step_duration": 0.05,
      "start_obs_capture": 0.04,
      "time_step_timeout_factor": 1.0,
      "act_buf_len": 2,
      "benchmark": false,
      "wait_on_done": true,
      "ep_max_length": 1000
    },
    "REWARD_CONFIG": {
      "END_OF_TRACK": 100.0,
      "CONSTANT_PENALTY": 0.0,
      "CHECK_FORWARD": 500,
      "CHECK_BACKWARD": 10,
      "FAILURE_COUNTDOWN": 10,
      "MIN_STEPS": 70,
      "MAX_STRAY": 100.0
    }
  }
}
```

Sources: [README.md:207-243]()

---

## Current Leaderboard

### Official Competition (Beta)

| Rank | Team | Time (mean ± std) | Approach | Resources |
|------|------|-------------------|----------|-----------|
| 🐉 1 | Baseline | ? | SAC, CNN, Full environment | [code](https://github.com/trackmania-rl/tmrl/blob/master/tmrl/custom/custom_models.py), [weights](https://github.com/trackmania-rl/tmrl/releases) |
| 🐎 2 | Baseline | 47.176 ± 0.769 | SAC, MLP, LIDAR environment | [code](https://github.com/trackmania-rl/tmrl/blob/master/tmrl/custom/custom_models.py), [video](https://www.youtube.com/watch?v=LN29DDlHp1U) |
| 🐆 3 | - | - | - | - |

**Superhuman Target:** ~32s (professional player)

Sources: [readme/competition.md:12-36]()

---

## Resources

### Tutorial Files

- **Competition Tutorial:** [tmrl/tuto/competition/custom_actor_module.py:1-883]()
- **Evaluation Script:** [tmrl/tuto/competition/competition_eval.py:1-38]()
- **Competition Documentation:** [readme/competition.md:1-129]()

### External Links

- **Competition Discussions:** https://github.com/trackmania-rl/tmrl/discussions
- **TMRL GitHub:** https://github.com/trackmania-rl/tmrl
- **Example Submission:** https://github.com/LaurensNeinders/tmrl-trackmap

### Support

For questions, suggestions, or participation inquiries:
- Create a discussion thread in the GitHub repository
- Contact the organization team for volunteer opportunities

Sources: [readme/competition.md:120-129]()

---

