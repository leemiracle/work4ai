<!-- source: DeepWiki mcp.deepwiki.com · repo Lizhi-sjtu/MARL-code-pytorch · page 7 Training and Evaluation Workflows · fetched 2026-12-07 -->

# Training and Evaluation Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/MAPPO_MPE_main.py](1.MAPPO_MPE/MAPPO_MPE_main.py)
- [2.MAPPO_SMAC/MAPPO_SMAC_main.py](2.MAPPO_SMAC/MAPPO_SMAC_main.py)
- [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py](4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py)

</details>



This document describes the common training and evaluation patterns across all algorithm implementations in the MARL-code-pytorch repository. It covers the initialization procedures, main training loops, data collection strategies, evaluation protocols, and logging mechanisms used by the different algorithm-environment combinations.

For details about specific algorithm implementations, see [MAPPO](#4), [MADDPG and MATD3](#5), and [QMIX and VDN](#6). For environment-specific details, see [MPE](#3.1) and [SMAC](#3.2).

---

## Common Workflow Architecture

All implementations in the repository follow a unified high-level training workflow, implemented through `Runner` classes specific to each algorithm-environment combination. The workflow consists of four main phases: initialization, data collection, training, and evaluation.

```mermaid
graph TB
    Main["Main Entry Point<br/>(if __name__ == '__main__')"]
    ParseArgs["Parse Arguments<br/>(argparse.ArgumentParser)"]
    CreateRunner["Create Runner Instance<br/>(Runner_MAPPO_MPE/Runner_MAPPO_SMAC/Runner)"]
    RunMethod["Execute run() Method"]
    
    Init["Initialization Phase<br/>- Set seeds (np.random.seed, torch.manual_seed)<br/>- Create environment (make_env/StarCraft2Env)<br/>- Initialize agents (MAPPO/MADDPG/MATD3)<br/>- Setup ReplayBuffer<br/>- Create SummaryWriter"]
    
    Loop["Main Training Loop<br/>(while total_steps < max_train_steps)"]
    
    CheckEval{"Check Evaluation<br/>Frequency<br/>(total_steps // evaluate_freq)"}
    
    Evaluate["evaluate_policy()<br/>- Run episodes without exploration<br/>- Calculate metrics<br/>- Save models<br/>- Log to TensorBoard"]
    
    CollectData["Data Collection<br/>run_episode_mpe()<br/>run_episode_smac()<br/>or step-by-step collection"]
    
    CheckBuffer{"Training<br/>Condition<br/>Met?"}
    
    Train["Training Phase<br/>agent.train()<br/>or agent[i].train()"]
    
    Done{"Training<br/>Complete?"}
    
    FinalEval["Final Evaluation"]
    CloseEnv["Close Environment"]
    
    Main --> ParseArgs
    ParseArgs --> CreateRunner
    CreateRunner --> RunMethod
    RunMethod --> Init
    Init --> Loop
    Loop --> CheckEval
    CheckEval -->|Yes| Evaluate
    CheckEval -->|No| CollectData
    Evaluate --> CollectData
    CollectData --> CheckBuffer
    CheckBuffer -->|Yes| Train
    CheckBuffer -->|No| Loop
    Train --> Loop
    Loop --> Done
    Done -->|Yes| FinalEval
    Done -->|No| Loop
    FinalEval --> CloseEnv
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:11-149](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:11-169](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:12-143]()

---

## Runner Class Initialization

Each algorithm-environment combination implements a `Runner` class responsible for orchestrating the entire training and evaluation workflow. The initialization phase establishes the training environment, sets random seeds for reproducibility, creates agents, and configures logging infrastructure.

### Initialization Components

| Component | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3-MPE |
|-----------|-----------|------------|------------------|
| Runner Class | `Runner_MAPPO_MPE` | `Runner_MAPPO_SMAC` | `Runner` |
| Environment Creation | `make_env(env_name, discrete=True)` | `StarCraft2Env(map_name, seed)` | `make_env(env_name, discrete=False)` |
| Agent Initialization | Single `MAPPO_MPE(args)` instance | Single `MAPPO_SMAC(args)` instance | List of `MADDPG` or `MATD3` instances per agent |
| Replay Buffer | `ReplayBuffer(args)` | `ReplayBuffer(args)` | `ReplayBuffer(args)` |
| Logging | `SummaryWriter` with algorithm-specific log directory | `SummaryWriter` with algorithm-specific log directory | `SummaryWriter` with algorithm-specific log directory |

```mermaid
graph TB
    subgraph "Runner Initialization (__init__)"
        SetArgs["Store args, env_name,<br/>number, seed"]
        SetSeeds["Set Random Seeds<br/>np.random.seed(seed)<br/>torch.manual_seed(seed)"]
        CreateEnv["Create Environment"]
        ExtractDims["Extract Dimensions<br/>obs_dim, action_dim,<br/>state_dim, N (num agents)"]
        CreateAgent["Initialize Agent(s)"]
        CreateBuffer["Initialize ReplayBuffer"]
        CreateWriter["Create TensorBoard Writer<br/>SummaryWriter(log_dir)"]
        SetupNorm["Setup Normalization<br/>(if enabled)<br/>Normalization/RewardScaling"]
        InitMetrics["Initialize Metrics Storage<br/>evaluate_rewards/win_rates"]
        
        SetArgs --> SetSeeds
        SetSeeds --> CreateEnv
        CreateEnv --> ExtractDims
        ExtractDims --> CreateAgent
        CreateAgent --> CreateBuffer
        CreateBuffer --> CreateWriter
        CreateWriter --> SetupNorm
        SetupNorm --> InitMetrics
    end
    
    subgraph "Environment-Specific Setup"
        MAPPO_MPE["MAPPO-MPE:<br/>make_env(discrete=True)<br/>MPE scenarios"]
        MAPPO_SMAC["MAPPO-SMAC:<br/>StarCraft2Env(map_name)<br/>SMAC maps"]
        MADDPG_MPE["MADDPG/MATD3-MPE:<br/>make_env(discrete=False)<br/>Two env instances"]
    end
    
    CreateEnv -.->|implements| MAPPO_MPE
    CreateEnv -.->|implements| MAPPO_SMAC
    CreateEnv -.->|implements| MADDPG_MPE
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:12-48](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:12-48](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:13-51]()

### Dimension Extraction Patterns

The initialization phase extracts environment dimensions differently for MPE and SMAC environments:

**MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:22-28]()
```python
self.args.N = self.env.n
self.args.obs_dim_n = [self.env.observation_space[i].shape[0] for i in range(self.args.N)]
self.args.action_dim_n = [self.env.action_space[i].n for i in range(self.args.N)]
self.args.obs_dim = self.args.obs_dim_n[0]
self.args.action_dim = self.args.action_dim_n[0]
self.args.state_dim = np.sum(self.args.obs_dim_n)
```

**MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:21-26]()
```python
self.env_info = self.env.get_env_info()
self.args.N = self.env_info["n_agents"]
self.args.obs_dim = self.env_info["obs_shape"]
self.args.state_dim = self.env_info["state_shape"]
self.args.action_dim = self.env_info["n_actions"]
self.args.episode_limit = self.env_info["episode_limit"]
```

**MADDPG/MATD3-MPE:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:21-23]()
```python
self.args.N = self.env.n
self.args.obs_dim_n = [self.env.observation_space[i].shape[0] for i in range(self.args.N)]
self.args.action_dim_n = [self.env.action_space[i].shape[0] for i in range(self.args.N)]
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:22-32](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:21-32](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:21-27]()

---

## Main Training Loop

The main training loop is implemented in the `run()` method of each `Runner` class. The loop continues until `total_steps` reaches `max_train_steps`, with periodic evaluations triggered by the `evaluate_freq` parameter.

### On-Policy Training Loop (MAPPO)

MAPPO implementations follow an episode-based training pattern where complete episodes are collected before training occurs.

```mermaid
graph TB
    Start["run() Method Entry<br/>evaluate_num = -1<br/>total_steps = 0"]
    
    LoopCondition{"total_steps <<br/>max_train_steps?"}
    
    CheckEvalTime{"total_steps //<br/>evaluate_freq ><br/>evaluate_num?"}
    
    EvaluatePolicy["evaluate_policy()<br/>- Run evaluate_times episodes<br/>- Calculate average reward/win_rate<br/>- Log metrics<br/>- Save models"]
    
    IncrementEval["evaluate_num += 1"]
    
    RunEpisode["run_episode_mpe() or<br/>run_episode_smac()<br/>Returns: reward, steps"]
    
    UpdateSteps["total_steps += episode_steps"]
    
    CheckBuffer{"replay_buffer.episode_num<br/>==<br/>batch_size?"}
    
    TrainAgent["agent_n.train(<br/>replay_buffer,<br/>total_steps)"]
    
    ResetBuffer["replay_buffer.reset_buffer()"]
    
    FinalEval["Final evaluate_policy()"]
    CloseEnv["env.close()"]
    
    Start --> LoopCondition
    LoopCondition -->|Yes| CheckEvalTime
    LoopCondition -->|No| FinalEval
    CheckEvalTime -->|Yes| EvaluatePolicy
    CheckEvalTime -->|No| RunEpisode
    EvaluatePolicy --> IncrementEval
    IncrementEval --> RunEpisode
    RunEpisode --> UpdateSteps
    UpdateSteps --> CheckBuffer
    CheckBuffer -->|Yes| TrainAgent
    CheckBuffer -->|No| LoopCondition
    TrainAgent --> ResetBuffer
    ResetBuffer --> LoopCondition
    FinalEval --> CloseEnv
```

**MAPPO-MPE Implementation:** [1.MAPPO_MPE/MAPPO_MPE_main.py:50-65]()
```python
def run(self, ):
    evaluate_num = -1
    while self.total_steps < self.args.max_train_steps:
        if self.total_steps // self.args.evaluate_freq > evaluate_num:
            self.evaluate_policy()
            evaluate_num += 1
        
        _, episode_steps = self.run_episode_mpe(evaluate=False)
        self.total_steps += episode_steps
        
        if self.replay_buffer.episode_num == self.args.batch_size:
            self.agent_n.train(self.replay_buffer, self.total_steps)
            self.replay_buffer.reset_buffer()
    
    self.evaluate_policy()
    self.env.close()
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:50-65](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:50-65]()

### Off-Policy Training Loop (MADDPG/MATD3)

Off-policy algorithms use a step-by-step collection pattern with continuous training updates after sufficient data is collected in the replay buffer.

```mermaid
graph TB
    Start["run() Method Entry<br/>Initial evaluate_policy()"]
    
    LoopCondition{"total_steps <<br/>max_train_steps?"}
    
    ResetEnv["obs_n = env.reset()"]
    
    EpisodeLoop["Episode Loop<br/>(for _ in range(episode_limit))"]
    
    ChooseActions["Choose Actions with Exploration<br/>a_n = [agent.choose_action(<br/>obs, noise_std) for agent, obs]"]
    
    EnvStep["env.step(copy.deepcopy(a_n))<br/>Get obs_next_n, r_n, done_n"]
    
    StoreTransition["replay_buffer.store_transition(<br/>obs_n, a_n, r_n,<br/>obs_next_n, done_n)"]
    
    UpdateObs["obs_n = obs_next_n<br/>total_steps += 1"]
    
    DecayNoise["Decay noise_std<br/>(if use_noise_decay)"]
    
    CheckBufferSize{"replay_buffer.current_size<br/>> batch_size?"}
    
    TrainAgents["Train Each Agent<br/>for agent_id in range(N):<br/>agent[agent_id].train(<br/>replay_buffer, agent_n)"]
    
    CheckEvalFreq{"total_steps %<br/>evaluate_freq<br/>== 0?"}
    
    EvaluatePolicy["evaluate_policy()"]
    
    CheckDone{"all(done_n)?"}
    
    CloseEnvs["env.close()<br/>env_evaluate.close()"]
    
    Start --> LoopCondition
    LoopCondition -->|Yes| ResetEnv
    LoopCondition -->|No| CloseEnvs
    ResetEnv --> EpisodeLoop
    EpisodeLoop --> ChooseActions
    ChooseActions --> EnvStep
    EnvStep --> StoreTransition
    StoreTransition --> UpdateObs
    UpdateObs --> DecayNoise
    DecayNoise --> CheckBufferSize
    CheckBufferSize -->|Yes| TrainAgents
    CheckBufferSize -->|No| CheckEvalFreq
    TrainAgents --> CheckEvalFreq
    CheckEvalFreq -->|Yes| EvaluatePolicy
    CheckEvalFreq -->|No| CheckDone
    EvaluatePolicy --> CheckDone
    CheckDone -->|Yes| LoopCondition
    CheckDone -->|No| EpisodeLoop
```

**MADDPG/MATD3 Implementation:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:53-83]()
```python
def run(self, ):
    self.evaluate_policy()
    
    while self.total_steps < self.args.max_train_steps:
        obs_n = self.env.reset()
        for _ in range(self.args.episode_limit):
            a_n = [agent.choose_action(obs, noise_std=self.noise_std) 
                   for agent, obs in zip(self.agent_n, obs_n)]
            obs_next_n, r_n, done_n, _ = self.env.step(copy.deepcopy(a_n))
            self.replay_buffer.store_transition(obs_n, a_n, r_n, obs_next_n, done_n)
            obs_n = obs_next_n
            self.total_steps += 1
            
            if self.args.use_noise_decay:
                self.noise_std = self.noise_std - self.args.noise_std_decay 
                    if self.noise_std - self.args.noise_std_decay > self.args.noise_std_min 
                    else self.args.noise_std_min
            
            if self.replay_buffer.current_size > self.args.batch_size:
                for agent_id in range(self.args.N):
                    self.agent_n[agent_id].train(self.replay_buffer, self.agent_n)
            
            if self.total_steps % self.args.evaluate_freq == 0:
                self.evaluate_policy()
            
            if all(done_n):
                break
```

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:53-83]()

---

## Episode Execution

Episode execution methods handle the interaction between agents and environments, collecting observations, actions, rewards, and storing transitions for training.

### MAPPO-MPE Episode Execution

The `run_episode_mpe()` method executes a complete episode in the MPE environment, handling discrete actions and storing full trajectories.

```mermaid
graph TB
    Entry["run_episode_mpe(evaluate)"]
    Init["episode_reward = 0<br/>obs_n = env.reset()"]
    ResetScaling["Reset reward_scaling<br/>(if enabled)"]
    ResetRNN["Reset RNN hidden states<br/>(if use_rnn)"]
    
    EpisodeLoop["Episode Loop<br/>(for episode_step in range(episode_limit))"]
    
    ChooseAction["agent_n.choose_action(obs_n, evaluate)<br/>Returns: a_n, a_logprob_n"]
    
    GetState["s = np.array(obs_n).flatten()<br/>(global state)"]
    
    GetValue["v_n = agent_n.get_value(s)<br/>(state values)"]
    
    EnvStep["env.step(a_n)<br/>Returns: obs_next_n, r_n, done_n"]
    
    UpdateReward["episode_reward += r_n[0]"]
    
    CheckEvaluate{"evaluate?"}
    
    ApplyRewardNorm["Apply reward normalization<br/>or scaling (if enabled)"]
    
    StoreTransition["replay_buffer.store_transition(<br/>episode_step, obs_n, s,<br/>v_n, a_n, a_logprob_n,<br/>r_n, done_n)"]
    
    UpdateObs["obs_n = obs_next_n"]
    
    CheckDone{"all(done_n)?"}
    
    StoreLastValue["Get final state value<br/>replay_buffer.store_last_value(<br/>episode_step + 1, v_n)"]
    
    ReturnReward["Return episode_reward,<br/>episode_step + 1"]
    
    Entry --> Init
    Init --> ResetScaling
    ResetScaling --> ResetRNN
    ResetRNN --> EpisodeLoop
    EpisodeLoop --> ChooseAction
    ChooseAction --> GetState
    GetState --> GetValue
    GetValue --> EnvStep
    EnvStep --> UpdateReward
    UpdateReward --> CheckEvaluate
    CheckEvaluate -->|No| ApplyRewardNorm
    CheckEvaluate -->|Yes| UpdateObs
    ApplyRewardNorm --> StoreTransition
    StoreTransition --> UpdateObs
    UpdateObs --> CheckDone
    CheckDone -->|Yes| StoreLastValue
    CheckDone -->|No| EpisodeLoop
    StoreLastValue --> ReturnReward
```

**Implementation Details:** [1.MAPPO_MPE/MAPPO_MPE_main.py:81-115]()

Key operations per timestep:
1. **Action Selection:** `agent_n.choose_action(obs_n, evaluate)` at line 90
2. **State Construction:** Global state is concatenation of all observations at line 91
3. **Value Estimation:** `agent_n.get_value(s)` at line 92
4. **Environment Step:** `env.step(a_n)` at line 93
5. **Reward Processing:** Optional normalization/scaling at lines 97-100
6. **Transition Storage:** `replay_buffer.store_transition(...)` at line 103
7. **Final Value Storage:** After episode ends at lines 111-113

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:81-115]()

### MAPPO-SMAC Episode Execution

The `run_episode_smac()` method handles SMAC-specific features including available actions masking and win detection.

```mermaid
graph TB
    Entry["run_episode_smac(evaluate)"]
    Init["win_tag = False<br/>episode_reward = 0<br/>env.reset()"]
    ResetScaling["Reset reward_scaling<br/>(if enabled)"]
    ResetRNN["Reset RNN hidden states<br/>(if use_rnn)"]
    
    EpisodeLoop["Episode Loop<br/>(for episode_step in range(episode_limit))"]
    
    GetObs["obs_n = env.get_obs()<br/>(N, obs_dim)"]
    
    GetState["s = env.get_state()<br/>(state_dim,)"]
    
    GetAvail["avail_a_n = env.get_avail_actions()<br/>(N, action_dim)"]
    
    ChooseAction["agent_n.choose_action(<br/>obs_n, avail_a_n, evaluate)<br/>Returns: a_n, a_logprob_n"]
    
    GetValue["v_n = agent_n.get_value(s, obs_n)<br/>(state values)"]
    
    EnvStep["r, done, info = env.step(a_n)"]
    
    CheckWin["Check if battle_won<br/>in info dict"]
    
    UpdateReward["episode_reward += r"]
    
    CheckEvaluate{"evaluate?"}
    
    ApplyRewardNorm["Apply reward normalization<br/>or scaling (if enabled)"]
    
    CheckDW["Determine dw flag<br/>(dead/win vs episode_limit)"]
    
    StoreTransition["replay_buffer.store_transition(<br/>episode_step, obs_n, s, v_n,<br/>avail_a_n, a_n,<br/>a_logprob_n, r, dw)"]
    
    CheckDone{"done?"}
    
    StoreLastValue["Get final observations/state<br/>replay_buffer.store_last_value(<br/>episode_step + 1, v_n)"]
    
    ReturnResults["Return win_tag,<br/>episode_reward,<br/>episode_step + 1"]
    
    Entry --> Init
    Init --> ResetScaling
    ResetScaling --> ResetRNN
    ResetRNN --> EpisodeLoop
    EpisodeLoop --> GetObs
    GetObs --> GetState
    GetState --> GetAvail
    GetAvail --> ChooseAction
    ChooseAction --> GetValue
    GetValue --> EnvStep
    EnvStep --> CheckWin
    CheckWin --> UpdateReward
    UpdateReward --> CheckEvaluate
    CheckEvaluate -->|No| ApplyRewardNorm
    CheckEvaluate -->|Yes| CheckDone
    ApplyRewardNorm --> CheckDW
    CheckDW --> StoreTransition
    StoreTransition --> CheckDone
    CheckDone -->|Yes| StoreLastValue
    CheckDone -->|No| EpisodeLoop
    StoreLastValue --> ReturnResults
```

**SMAC-Specific Features:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:85-132]()

Key differences from MPE:
1. **Available Actions:** `env.get_avail_actions()` provides action masking at line 97
2. **Direct State Access:** `env.get_state()` returns global state at line 96 (not concatenated observations)
3. **Win Detection:** Checks `info['battle_won']` at line 101
4. **Done Flag Handling:** Distinguishes between dead/win (`dw=True`) and reaching episode limit (`dw=False`) at lines 114-117
5. **Return Values:** Includes `win_tag` for tracking battle outcomes at line 132

**Sources:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:85-132]()

### MADDPG/MATD3 Step-by-Step Execution

Unlike MAPPO, MADDPG/MATD3 do not have separate episode execution methods. Instead, they perform step-by-step interaction within the main training loop.

**Key Characteristics:**
- **Exploration Noise:** Actions are perturbed with Gaussian noise via `noise_std` parameter at line 60
- **Action Copying:** Uses `copy.deepcopy(a_n)` to prevent MPE environment from modifying the action array at line 62
- **Immediate Storage:** Transitions are stored immediately after each step at line 64
- **Noise Decay:** Exploration noise gradually decreases over training at lines 69-70
- **Per-Agent Training:** Each agent is trained independently at lines 74-75

**Sources:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:56-81]()

---

## Evaluation Procedures

Evaluation is performed periodically during training to assess policy performance without exploration. All implementations use the `evaluate_policy()` method to run multiple evaluation episodes and compute average metrics.

### Evaluation Workflow Comparison

| Aspect | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3-MPE |
|--------|-----------|------------|------------------|
| Metric Tracked | Average episode reward | Win rate and episode reward | Average episode reward |
| Episodes per Evaluation | `evaluate_times` (default: 3) | `evaluate_times` (default: 32) | `evaluate_times` (default: 3) |
| Exploration Disabled | `evaluate=True` flag | `evaluate=True` flag | `noise_std=0` |
| Model Saving | Every evaluation | Every evaluation (commented out) | Every evaluation |
| TensorBoard Logging | `evaluate_step_rewards` | `win_rate` | `evaluate_step_rewards` |
| File Saving | `.npy` file with rewards | `.npy` file with win rates | `.npy` file with rewards |

```mermaid
graph TB
    subgraph "MAPPO-MPE Evaluation"
        MAPPO_Start["evaluate_policy()"]
        MAPPO_Init["evaluate_reward = 0"]
        MAPPO_Loop["for _ in range(evaluate_times)"]
        MAPPO_Episode["episode_reward, _ =<br/>run_episode_mpe(evaluate=True)"]
        MAPPO_Accum["evaluate_reward += episode_reward"]
        MAPPO_Avg["evaluate_reward /= evaluate_times"]
        MAPPO_Log["Log to TensorBoard<br/>Save .npy file<br/>Save model"]
        
        MAPPO_Start --> MAPPO_Init
        MAPPO_Init --> MAPPO_Loop
        MAPPO_Loop --> MAPPO_Episode
        MAPPO_Episode --> MAPPO_Accum
        MAPPO_Accum --> MAPPO_Loop
        MAPPO_Loop --> MAPPO_Avg
        MAPPO_Avg --> MAPPO_Log
    end
    
    subgraph "MAPPO-SMAC Evaluation"
        SMAC_Start["evaluate_policy()"]
        SMAC_Init["win_times = 0<br/>evaluate_reward = 0"]
        SMAC_Loop["for _ in range(evaluate_times)"]
        SMAC_Episode["win_tag, episode_reward, _ =<br/>run_episode_smac(evaluate=True)"]
        SMAC_CheckWin{"win_tag?"}
        SMAC_IncrWin["win_times += 1"]
        SMAC_Accum["evaluate_reward += episode_reward"]
        SMAC_Calc["win_rate = win_times / evaluate_times<br/>evaluate_reward /= evaluate_times"]
        SMAC_Log["Log to TensorBoard<br/>Save .npy file"]
        
        SMAC_Start --> SMAC_Init
        SMAC_Init --> SMAC_Loop
        SMAC_Loop --> SMAC_Episode
        SMAC_Episode --> SMAC_CheckWin
        SMAC_CheckWin -->|Yes| SMAC_IncrWin
        SMAC_CheckWin -->|No| SMAC_Accum
        SMAC_IncrWin --> SMAC_Accum
        SMAC_Accum --> SMAC_Loop
        SMAC_Loop --> SMAC_Calc
        SMAC_Calc --> SMAC_Log
    end
    
    subgraph "MADDPG/MATD3 Evaluation"
        MAD_Start["evaluate_policy()"]
        MAD_Init["evaluate_reward = 0"]
        MAD_Loop["for _ in range(evaluate_times)"]
        MAD_Reset["obs_n = env_evaluate.reset()<br/>episode_reward = 0"]
        MAD_EpisodeLoop["Episode Loop<br/>(for _ in range(episode_limit))"]
        MAD_Action["a_n = [agent.choose_action(obs,<br/>noise_std=0) for agent, obs]"]
        MAD_Step["env_evaluate.step(a_n)"]
        MAD_Accum1["episode_reward += r_n[0]"]
        MAD_Accum2["evaluate_reward += episode_reward"]
        MAD_Avg["evaluate_reward /= evaluate_times"]
        MAD_Log["Log to TensorBoard<br/>Save .npy file<br/>Save all agent models"]
        
        MAD_Start --> MAD_Init
        MAD_Init --> MAD_Loop
        MAD_Loop --> MAD_Reset
        MAD_Reset --> MAD_EpisodeLoop
        MAD_EpisodeLoop --> MAD_Action
        MAD_Action --> MAD_Step
        MAD_Step --> MAD_Accum1
        MAD_Accum1 --> MAD_EpisodeLoop
        MAD_EpisodeLoop --> MAD_Accum2
        MAD_Accum2 --> MAD_Loop
        MAD_Loop --> MAD_Avg
        MAD_Avg --> MAD_Log
    end
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:86-107]()

### Evaluation Implementation Details

**MAPPO-MPE Evaluation:** [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79]()
- Calls `run_episode_mpe(evaluate=True)` which disables action noise
- Logs metric as `evaluate_step_rewards_{env_name}`
- Saves model using `agent_n.save_model(env_name, number, seed, total_steps)`
- Stores rewards in `./data_train/MAPPO_env_{env_name}_number_{number}_seed_{seed}.npy`

**MAPPO-SMAC Evaluation:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83]()
- Tracks both win rate and average reward
- Uses `win_tag` from episode execution to count wins at lines 71-73
- Logs metric as `win_rate_{env_name}` at line 80
- Stores win rates in `.npy` file at line 82
- Model saving commented out at line 83

**MADDPG/MATD3 Evaluation:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:86-107]()
- Uses separate `env_evaluate` instance to avoid interfering with training
- Disables exploration by setting `noise_std=0` at line 92
- Logs current noise standard deviation along with reward at line 102
- Saves all agent models in loop at lines 106-107

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:67-79](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:67-83](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:86-107]()

---

## Logging and Monitoring

All implementations use PyTorch's `SummaryWriter` from `torch.utils.tensorboard` for real-time training monitoring and NumPy arrays for persistent storage of evaluation metrics.

### TensorBoard Integration

```mermaid
graph LR
    Runner["Runner Instance"]
    Writer["SummaryWriter<br/>(self.writer)"]
    LogDir["Log Directory<br/>runs/{algorithm}/{details}"]
    TensorBoard["TensorBoard<br/>Visualization"]
    
    Runner -->|creates| Writer
    Writer -->|writes to| LogDir
    LogDir -->|read by| TensorBoard
    
    subgraph "Logged Metrics"
        EvalRewards["evaluate_step_rewards<br/>(MAPPO-MPE, MADDPG/MATD3)"]
        WinRate["win_rate<br/>(MAPPO-SMAC)"]
    end
    
    Writer -->|add_scalar| EvalRewards
    Writer -->|add_scalar| WinRate
```

### Log Directory Patterns

| Implementation | Log Directory Format | Example |
|----------------|---------------------|---------|
| MAPPO-MPE | `runs/MAPPO/MAPPO_env_{env_name}_number_{number}_seed_{seed}` | `runs/MAPPO/MAPPO_env_simple_spread_number_1_seed_0` |
| MAPPO-SMAC | `runs/MAPPO/MAPPO_env_{env_name}_number_{number}_seed_{seed}` | `runs/MAPPO/MAPPO_env_3m_number_1_seed_0` |
| MADDPG/MATD3 | `runs/{algorithm}/{algorithm}_env_{env_name}_number_{number}_seed_{seed}` | `runs/MATD3/MATD3_env_simple_spread_number_1_seed_0` |

**Initialization:**
- **MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:38-39]()
- **MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:38-39]()
- **MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:45-46]()

### Metric Logging

**During Evaluation:**

MAPPO-MPE logs evaluation rewards at [1.MAPPO_MPE/MAPPO_MPE_main.py:76]():
```python
self.writer.add_scalar('evaluate_step_rewards_{}'.format(self.env_name), 
                       evaluate_reward, global_step=self.total_steps)
```

MAPPO-SMAC logs win rates at [2.MAPPO_SMAC/MAPPO_SMAC_main.py:80]():
```python
self.writer.add_scalar('win_rate_{}'.format(self.env_name), 
                       win_rate, global_step=self.total_steps)
```

MADDPG/MATD3 logs evaluation rewards at [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:103]():
```python
self.writer.add_scalar('evaluate_step_rewards_{}'.format(self.env_name), 
                       evaluate_reward, global_step=self.total_steps)
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:76](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:80](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:103]()

### Persistent Storage

All implementations save evaluation metrics to `.npy` files for post-training analysis and plotting.

**File Naming Patterns:**

| Implementation | File Path Format | Stored Data |
|----------------|-----------------|-------------|
| MAPPO-MPE | `./data_train/MAPPO_env_{env_name}_number_{number}_seed_{seed}.npy` | `evaluate_rewards` list |
| MAPPO-SMAC | `./data_train/MAPPO_env_{env_name}_number_{number}_seed_{seed}.npy` | `win_rates` list |
| MADDPG/MATD3 | `./data_train/{algorithm}_env_{env_name}_number_{number}_seed_{seed}.npy` | `evaluate_rewards` list |

**Save Operations:**
- **MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:78]()
- **MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:82]()
- **MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:105]()

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:78](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:82](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:105]()

---

## Model Checkpointing

Model checkpointing differs between implementations, with MAPPO calling agent-level `save_model()` methods and MADDPG/MATD3 saving individual agent models.

### Checkpoint Triggers

| Implementation | Checkpoint Frequency | Method Called |
|----------------|---------------------|---------------|
| MAPPO-MPE | Every evaluation | `agent_n.save_model(env_name, number, seed, total_steps)` |
| MAPPO-SMAC | Commented out | `agent_n.save_model(env_name, number, seed, total_steps)` |
| MADDPG/MATD3 | Every evaluation | `agent[agent_id].save_model(env_name, algorithm, number, total_steps, agent_id)` for each agent |

**MAPPO-MPE Model Saving:** [1.MAPPO_MPE/MAPPO_MPE_main.py:79]()
```python
self.agent_n.save_model(self.env_name, self.number, self.seed, self.total_steps)
```

**MAPPO-SMAC Model Saving:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:83]()
```python
# self.agent_n.save_model(self.env_name, self.number, self.seed, self.total_steps)
```
Note: Commented out in the implementation, likely to save disk space during extensive SMAC experiments.

**MADDPG/MATD3 Model Saving:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:106-107]()
```python
for agent_id in range(self.args.N):
    self.agent_n[agent_id].save_model(self.env_name, self.args.algorithm, 
                                       self.number, self.total_steps, agent_id)
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:79](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:83](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:106-107]()

---

## Hyperparameter Configuration

All main scripts use `argparse.ArgumentParser` to define and parse hyperparameters. The hyperparameters are algorithm-specific but follow common patterns for learning rates, batch sizes, and training tricks.

### Command-Line Argument Structure

```mermaid
graph TB
    Main["if __name__ == '__main__'"]
    Parser["argparse.ArgumentParser<br/>(description)"]
    
    subgraph "Common Parameters"
        MaxSteps["max_train_steps<br/>(training duration)"]
        EpisodeLimit["episode_limit<br/>(max steps per episode)"]
        EvalFreq["evaluate_freq<br/>(evaluation interval)"]
        EvalTimes["evaluate_times<br/>(episodes per evaluation)"]
    end
    
    subgraph "Algorithm-Specific"
        BatchSize["batch_size"]
        LearningRate["lr / lr_a / lr_c"]
        Gamma["gamma<br/>(discount factor)"]
        NetworkDims["hidden_dim / mlp_hidden_dim / rnn_hidden_dim"]
    end
    
    subgraph "Training Tricks"
        AdvNorm["use_adv_norm"]
        RewardNorm["use_reward_norm"]
        LRDecay["use_lr_decay"]
        GradClip["use_grad_clip"]
        OrthoInit["use_orthogonal_init"]
    end
    
    ParseArgs["args = parser.parse_args()"]
    CreateRunner["Runner(..., args=args)"]
    Run["runner.run()"]
    
    Main --> Parser
    Parser --> MaxSteps
    Parser --> BatchSize
    Parser --> AdvNorm
    MaxSteps --> ParseArgs
    BatchSize --> ParseArgs
    AdvNorm --> ParseArgs
    ParseArgs --> CreateRunner
    CreateRunner --> Run
```

### Hyperparameter Defaults by Algorithm

| Parameter | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3 |
|-----------|-----------|------------|--------------|
| `max_train_steps` | 3,000,000 | 1,000,000 | 1,000,000 |
| `episode_limit` | 25 | From environment | 25 |
| `evaluate_freq` | 5,000 | 5,000 | 5,000 |
| `evaluate_times` | 3 | 32 | 3 |
| `batch_size` | 32 episodes | 32 episodes | 1,024 transitions |
| `learning_rate` | 5e-4 | 5e-4 | 5e-4 (actor and critic) |
| `gamma` | 0.99 | 0.99 | 0.95 |
| `hidden_dim` | 64 (MLP and RNN) | 64 (MLP and RNN) | 64 |

**Argument Parsing Locations:**
- **MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:119-147]()
- **MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:136-164]()
- **MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-136]()

### Algorithm-Specific Parameters

**MAPPO Parameters:**
- `lamda`: GAE lambda parameter (0.95)
- `epsilon`: PPO clipping parameter (0.2)
- `K_epochs`: Number of PPO update epochs (15)
- `mini_batch_size`: Minibatch size for PPO updates (8 episodes)
- `entropy_coef`: Entropy coefficient for exploration (0.01)
- `use_rnn`: Whether to use RNN (False for MPE, True for SMAC)
- `use_agent_specific`: Agent-specific global state (SMAC only)

**MADDPG/MATD3 Parameters:**
- `buffer_size`: Replay buffer capacity (1,000,000)
- `noise_std_init`: Initial exploration noise (0.2)
- `noise_std_min`: Minimum exploration noise (0.05)
- `noise_decay_steps`: Noise decay duration (300,000 steps)
- `tau`: Target network soft update rate (0.01)

**MATD3-Specific:**
- `policy_noise`: Target policy smoothing noise (0.2)
- `noise_clip`: Maximum target noise (0.5)
- `policy_update_freq`: Delayed policy update frequency (2)

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:119-147](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:136-164](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:111-136]()

---

## On-Policy vs Off-Policy Training Patterns

The repository implements both on-policy (MAPPO) and off-policy (MADDPG/MATD3, QMIX/VDN) algorithms, which differ significantly in their data collection and training patterns.

### Training Pattern Comparison

```mermaid
graph TB
    subgraph "On-Policy Pattern: MAPPO"
        OP_Collect["Episode Collection<br/>- Run batch_size complete episodes<br/>- Store all transitions<br/>- Compute GAE advantages"]
        OP_Train["Training<br/>- Use all collected data<br/>- Multiple epochs (K_epochs)<br/>- Mini-batches"]
        OP_Discard["Discard Data<br/>- replay_buffer.reset_buffer()<br/>- Data used only once"]
        
        OP_Collect --> OP_Train
        OP_Train --> OP_Discard
        OP_Discard --> OP_Collect
    end
    
    subgraph "Off-Policy Pattern: MADDPG/MATD3"
        OFF_Step["Step-by-Step Collection<br/>- Execute single transitions<br/>- Add exploration noise<br/>- Store in replay buffer"]
        OFF_Check{"Buffer Size ><br/>batch_size?"}
        OFF_Train["Training<br/>- Sample random batch<br/>- Single gradient update<br/>- Repeat per agent"]
        OFF_Continue["Data Reused<br/>- Buffer persists<br/>- FIFO when full"]
        
        OFF_Step --> OFF_Check
        OFF_Check -->|Yes| OFF_Train
        OFF_Check -->|No| OFF_Step
        OFF_Train --> OFF_Continue
        OFF_Continue --> OFF_Step
    end
```

### Key Differences

| Aspect | On-Policy (MAPPO) | Off-Policy (MADDPG/MATD3) |
|--------|-------------------|---------------------------|
| **Data Collection** | Episode-based batches | Step-by-step continuous |
| **Buffer Usage** | Temporary storage, cleared after training | Persistent replay buffer with FIFO |
| **Training Trigger** | After collecting `batch_size` episodes | After every step (if buffer > `batch_size`) |
| **Data Reuse** | Single use, then discarded | Multiple uses via random sampling |
| **Exploration** | Stochastic policy from distribution | Deterministic policy + Gaussian noise |
| **Training Epochs** | Multiple epochs (`K_epochs`) over same data | Single gradient update per sample |
| **Advantage Calculation** | GAE (Generalized Advantage Estimation) | TD error from critic |

**On-Policy Training Trigger:** [1.MAPPO_MPE/MAPPO_MPE_main.py:60-62]()
```python
if self.replay_buffer.episode_num == self.args.batch_size:
    self.agent_n.train(self.replay_buffer, self.total_steps)
    self.replay_buffer.reset_buffer()
```

**Off-Policy Training Trigger:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:72-75]()
```python
if self.replay_buffer.current_size > self.args.batch_size:
    for agent_id in range(self.args.N):
        self.agent_n[agent_id].train(self.replay_buffer, self.agent_n)
```

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:60-62](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:72-75]()

---

## Reward Processing

Both MAPPO implementations support reward normalization and reward scaling to stabilize training. These techniques are applied during data collection but not during evaluation.

### Reward Processing Options

```mermaid
graph TB
    GetReward["Receive Reward r_n<br/>from env.step()"]
    
    CheckEval{"evaluate<br/>mode?"}
    
    CheckNorm{"use_reward_norm?"}
    
    ApplyNorm["r_n = reward_norm(r_n)<br/>Normalization(shape)"]
    
    CheckScale{"use_reward_scaling?"}
    
    ApplyScale["r_n = reward_scaling(r_n)<br/>RewardScaling(shape, gamma)"]
    
    StoreReward["Store processed r_n<br/>in replay buffer"]
    
    SkipProcessing["Use raw r_n"]
    
    GetReward --> CheckEval
    CheckEval -->|Yes| SkipProcessing
    CheckEval -->|No| CheckNorm
    CheckNorm -->|Yes| ApplyNorm
    CheckNorm -->|No| CheckScale
    ApplyNorm --> StoreReward
    CheckScale -->|Yes| ApplyScale
    CheckScale -->|No| StoreReward
    ApplyScale --> StoreReward
```

### Initialization and Application

**MAPPO-MPE Initialization:** [1.MAPPO_MPE/MAPPO_MPE_main.py:43-48]()
```python
if self.args.use_reward_norm:
    print("------use reward norm------")
    self.reward_norm = Normalization(shape=self.args.N)
elif self.args.use_reward_scaling:
    print("------use reward scaling------")
    self.reward_scaling = RewardScaling(shape=self.args.N, gamma=self.args.gamma)
```

**MAPPO-MPE Application:** [1.MAPPO_MPE/MAPPO_MPE_main.py:96-100]()
```python
if not evaluate:
    if self.args.use_reward_norm:
        r_n = self.reward_norm(r_n)
    elif args.use_reward_scaling:
        r_n = self.reward_scaling(r_n)
```

**MAPPO-SMAC Configuration:**
- Uses `shape=1` for reward normalization/scaling (team reward) at [2.MAPPO_SMAC/MAPPO_SMAC_main.py:45-48]()
- Resets reward scaling at episode start at [2.MAPPO_SMAC/MAPPO_SMAC_main.py:89-90]()

**Default Settings:**
- `use_reward_norm`: True (enabled by default)
- `use_reward_scaling`: False (disabled by default)
- The two techniques are mutually exclusive

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:43-48](), [1.MAPPO_MPE/MAPPO_MPE_main.py:96-100](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:43-48](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:104-108]()

---

## Execution Entry Points

Each main script provides a standard entry point pattern with environment selection and runner instantiation.

### Standard Execution Pattern

```mermaid
graph LR
    Entry["if __name__ == '__main__'"]
    ParseArgs["Parse Arguments<br/>parser.parse_args()"]
    SelectEnv["Select Environment<br/>from predefined list"]
    CreateRunner["Instantiate Runner<br/>(args, env_name, number, seed)"]
    Run["Execute runner.run()"]
    
    Entry --> ParseArgs
    ParseArgs --> SelectEnv
    SelectEnv --> CreateRunner
    CreateRunner --> Run
```

### Environment Selection by Implementation

**MAPPO-MPE:** [1.MAPPO_MPE/MAPPO_MPE_main.py:148-149]()
```python
runner = Runner_MAPPO_MPE(args, env_name="simple_spread", number=1, seed=0)
runner.run()
```

**MAPPO-SMAC:** [2.MAPPO_SMAC/MAPPO_SMAC_main.py:166-169]()
```python
env_names = ['3m', '8m', '2s3z']
env_index = 0
runner = Runner_MAPPO_SMAC(args, env_name=env_names[env_index], number=1, seed=0)
runner.run()
```

**MADDPG/MATD3:** [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:138-143]()
```python
args.noise_std_decay = (args.noise_std_init - args.noise_std_min) / args.noise_decay_steps

env_names = ["simple_speaker_listener", "simple_spread"]
env_index = 0
runner = Runner(args, env_name=env_names[env_index], number=1, seed=0)
runner.run()
```

### Runtime Parameters

The `number` and `seed` parameters enable running multiple experiments:
- `number`: Experiment number for organizing multiple runs
- `seed`: Random seed for reproducibility

These parameters affect:
- Log directory naming
- Model checkpoint naming
- Data file naming
- Random number generator initialization

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py:148-149](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py:166-169](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py:138-143]()

---

## Summary of Workflow Components

The following table summarizes the key components and their locations across implementations:

| Component | MAPPO-MPE | MAPPO-SMAC | MADDPG/MATD3 |
|-----------|-----------|------------|--------------|
| **Runner Class** | `Runner_MAPPO_MPE` | `Runner_MAPPO_SMAC` | `Runner` |
| **Main Loop** | `run()` [line 50] | `run()` [line 50] | `run()` [line 53] |
| **Episode Execution** | `run_episode_mpe()` [line 81] | `run_episode_smac()` [line 85] | Inline in main loop |
| **Evaluation** | `evaluate_policy()` [line 67] | `evaluate_policy()` [line 67] | `evaluate_policy()` [line 86] |
| **Buffer Type** | Episode-based | Episode-based | Transition-based |
| **Training Trigger** | `episode_num == batch_size` | `episode_num == batch_size` | `current_size > batch_size` |
| **Metric Logged** | Episode reward | Win rate | Episode reward |
| **Model Saving** | Every evaluation | Commented out | Every evaluation (per agent) |

**Sources:** [1.MAPPO_MPE/MAPPO_MPE_main.py](), [2.MAPPO_SMAC/MAPPO_SMAC_main.py](), [4.MADDPG_MATD3_MPE/MADDPG_MATD3_main.py]()