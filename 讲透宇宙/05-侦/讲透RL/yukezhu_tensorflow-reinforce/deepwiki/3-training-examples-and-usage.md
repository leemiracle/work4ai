<!-- source: DeepWiki mcp.deepwiki.com · repo yukezhu/tensorflow-reinforce · page 3 Training Examples and Usage · fetched 2026-12-07 -->

# Training Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_cem_cartpole.py](run_cem_cartpole.py)
- [run_ql_cartpole.py](run_ql_cartpole.py)

</details>



This document provides an overview of the training scripts that demonstrate practical usage of the reinforcement learning algorithms implemented in the tensorflow-reinforce framework. These scripts serve as complete examples showing how to integrate the core algorithm implementations with OpenAI Gym environments for end-to-end training workflows.

For detailed information about the specific algorithm implementations, see [Core Algorithm Implementations](#2). For step-by-step tutorials of individual scripts, see the subsections [Q-Learning CartPole Tutorial](#3.1), [CartPole Algorithm Comparison](#3.2), and [Advanced Environment Examples](#3.3).

## Training Script Architecture

The training scripts follow a consistent architectural pattern that integrates algorithm classes with environment interfaces and training loops.

### Script-Algorithm-Environment Integration Flow

```mermaid
graph TD
    subgraph "Training Scripts Layer"
        runQLCart["run_ql_cartpole.py"]
        runCEMCart["run_cem_cartpole.py"]
        runDQNCart["run_dqn_cartpole.py"]
        runREINCart["run_reinforce_cartpole.py"]
        runACActro["run_actor_critic_acrobot.py"]
        runDDPGMuj["run_ddpg_mujoco.py"]
    end
    
    subgraph "Algorithm Classes (rl/ module)"
        QLearner["QLearner"]
        NeuralQLearner["NeuralQLearner"]
        PolicyGradientREINFORCE["PolicyGradientREINFORCE"]
        PolicyGradientActorCritic["PolicyGradientActorCritic"]
        PolicyGradientDDPG["PolicyGradientDDPG"]
    end
    
    subgraph "Environment Interface"
        CartPoleEnv["gym.make('CartPole-v0')"]
        AcrobotEnv["gym.make('Acrobot-v1')"]
        MujocoEnv["gym.make('MuJoCo-*')"]
    end
    
    subgraph "Training Components"
        StateDiscretize["digitalizeState()"]
        EpisodeLoop["Episode Training Loop"]
        RewardTracking["episode_history deque"]
        ConvergenceCheck["mean_rewards >= threshold"]
    end
    
    runQLCart --> QLearner
    runQLCart --> CartPoleEnv
    runQLCart --> StateDiscretize
    
    runCEMCart --> CartPoleEnv
    runCEMCart --> EpisodeLoop
    
    runDQNCart --> NeuralQLearner
    runDQNCart --> CartPoleEnv
    
    runREINCart --> PolicyGradientREINFORCE
    runREINCart --> CartPoleEnv
    
    runACActro --> PolicyGradientActorCritic
    runACActro --> AcrobotEnv
    
    runDDPGMuj --> PolicyGradientDDPG
    runDDPGMuj --> MujocoEnv
    
    runQLCart --> EpisodeLoop
    runCEMCart --> RewardTracking
    runDQNCart --> EpisodeLoop
    runREINCart --> EpisodeLoop
    runACActro --> EpisodeLoop
    runDDPGMuj --> EpisodeLoop
    
    EpisodeLoop --> RewardTracking
    RewardTracking --> ConvergenceCheck
```

Sources: [README.md:10-18](), [run_ql_cartpole.py:1-66](), [run_cem_cartpole.py:1-57]()

## Algorithm-Environment Compatibility Matrix

The training scripts demonstrate specific algorithm-environment pairings based on action space requirements and algorithmic capabilities.

| Training Script | Algorithm Class | Environment | Action Space | State Space | Key Features |
|---|---|---|---|---|---|
| `run_ql_cartpole.py` | `QLearner` | CartPole-v0 | Discrete (2) | Continuous → Discretized | State digitization, tabular Q-table |
| `run_cem_cartpole.py` | Built-in CEM | CartPole-v0 | Discrete (2) | Continuous | Evolutionary optimization, no neural network |
| `run_dqn_cartpole.py` | `NeuralQLearner` | CartPole-v0 | Discrete (2) | Continuous | Deep Q-Network, experience replay |
| `run_reinforce_cartpole.py` | `PolicyGradientREINFORCE` | CartPole-v0 | Discrete (2) | Continuous | Monte Carlo policy gradient |
| `run_actor_critic_acrobot.py` | `PolicyGradientActorCritic` | Acrobot-v1 | Discrete (3) | Continuous | Actor-critic architecture |
| `run_ddpg_mujoco.py` | `PolicyGradientDDPG` | MuJoCo environments | Continuous | Continuous | Continuous control, noise injection |

Sources: [README.md:10-18]()

## Common Training Patterns

### Standard Training Loop Structure

All training scripts implement a consistent episode-based training loop with performance monitoring and convergence detection.

```mermaid
graph TD
    subgraph "Training Loop Pattern"
        InitEnv["env = gym.make(env_name)"]
        InitAgent["agent = AlgorithmClass(...)"]
        InitTracking["episode_history = deque(maxlen=100)"]
        
        subgraph "Episode Loop (MAX_EPISODES)"
            ResetEnv["observation = env.reset()"]
            ProcessState["state = process_observation(observation)"]
            InitAction["action = agent.initializeState(state)"]
            
            subgraph "Step Loop (MAX_STEPS)"
                EnvStep["observation, reward, done, _ = env.step(action)"]
                ProcessNewState["state = process_observation(observation)"]
                UpdateAgent["action = agent.updateModel(state, reward)"]
                CheckDone["if done: break"]
            end
            
            TrackReward["episode_history.append(total_rewards)"]
            CalcMean["mean_rewards = np.mean(episode_history)"]
            CheckConvergence["if mean_rewards >= threshold: break"]
        end
    end
    
    InitEnv --> InitAgent
    InitAgent --> InitTracking
    InitTracking --> ResetEnv
    
    ResetEnv --> ProcessState
    ProcessState --> InitAction
    InitAction --> EnvStep
    
    EnvStep --> ProcessNewState
    ProcessNewState --> UpdateAgent
    UpdateAgent --> CheckDone
    CheckDone --> EnvStep
    CheckDone --> TrackReward
    
    TrackReward --> CalcMean
    CalcMean --> CheckConvergence
    CheckConvergence --> ResetEnv
```

Sources: [run_ql_cartpole.py:23-65](), [run_cem_cartpole.py:26-56]()

### State Processing Variations

Different algorithms require different state preprocessing approaches, demonstrated across the training scripts.

```mermaid
graph LR
    subgraph "State Processing Strategies"
        RawState["Raw Observation\n(continuous values)"]
        
        subgraph "Tabular Q-Learning"
            Discretize["digitalizeState()\nBin continuous values"]
            StateID["Integer state ID\nfor Q-table indexing"]
        end
        
        subgraph "Neural Methods"
            DirectFeed["Direct observation\nto neural network"]
            NetworkInput["Continuous state vector"]
        end
        
        subgraph "CEM Method"
            PolicyInput["observation_to_action()\nDirect policy evaluation"]
            ActionOutput["Deterministic action selection"]
        end
    end
    
    RawState --> Discretize
    RawState --> DirectFeed
    RawState --> PolicyInput
    
    Discretize --> StateID
    DirectFeed --> NetworkInput
    PolicyInput --> ActionOutput
```

Sources: [run_ql_cartpole.py:15-16](), [run_ql_cartpole.py:32-35](), [run_cem_cartpole.py:9-13]()

## Training Script Implementation Details

### Q-Learning CartPole State Discretization

The `run_ql_cartpole.py` script demonstrates a complete state discretization approach for tabular Q-learning:

```mermaid
graph TD
    subgraph "State Discretization Process"
        ContObs["Continuous Observation\n[cart_pos, pole_angle, cart_vel, angle_rate]"]
        
        subgraph "Binning Configuration"
            CartPosBins["cart_position_bins\nnp.linspace(-2.4, 2.4, 11)"]
            PoleAngleBins["pole_angle_bins\nnp.linspace(-2, 2, 11)"]
            CartVelBins["cart_velocity_bins\nnp.linspace(-1, 1, 11)"]
            AngleRateBins["angle_rate_bins\nnp.linspace(-3.5, 3.5, 11)"]
        end
        
        subgraph "Digitization Process"
            DigitizeOp["np.digitize() for each dimension"]
            ConcatState["Concatenate digit indices"]
            StateID["digitalizeState()\nint(''.join(str(o) for o in observation))"]
        end
        
        QLTable["QLearner Q-table lookup\nstate_dim = 10^4"]
    end
    
    ContObs --> CartPosBins
    ContObs --> PoleAngleBins
    ContObs --> CartVelBins
    ContObs --> AngleRateBins
    
    CartPosBins --> DigitizeOp
    PoleAngleBins --> DigitizeOp
    CartVelBins --> DigitizeOp
    AngleRateBins --> DigitizeOp
    
    DigitizeOp --> ConcatState
    ConcatState --> StateID
    StateID --> QLTable
```

Sources: [run_ql_cartpole.py:10-16](), [run_ql_cartpole.py:32-36](), [run_ql_cartpole.py:18-21]()

### Cross-Entropy Method Implementation

The `run_cem_cartpole.py` script shows a parameter-space search approach without neural networks:

```mermaid
graph TD
    subgraph "CEM Training Process"
        InitTheta["theta_mean = zeros\ntheta_std = ones"]
        
        subgraph "Batch Sampling"
            SampleTheta["theta_sample = tile(theta_mean) +\ntile(theta_std) * randn()"]
            BatchSize["batch_size = 25 parameter vectors"]
        end
        
        subgraph "Evaluation Phase"
            ThetaRollout["theta_rollout(env, theta, MAX_STEPS)"]
            PolicyEval["observation_to_action(ob, theta)\nob.dot(W1) + b1 < 0"]
            RewardCollection["reward_sample for each theta"]
        end
        
        subgraph "Selection and Update"
            TopSelection["top_idx = argsort(-reward_sample)\ntop 20% performers"]
            UpdateDistribution["theta_mean = top_theta.mean()\ntheta_std = top_theta.std()"]
        end
    end
    
    InitTheta --> SampleTheta
    SampleTheta --> BatchSize
    BatchSize --> ThetaRollout
    ThetaRollout --> PolicyEval
    PolicyEval --> RewardCollection
    RewardCollection --> TopSelection
    TopSelection --> UpdateDistribution
    UpdateDistribution --> SampleTheta
```

Sources: [run_cem_cartpole.py:28-44](), [run_cem_cartpole.py:9-13](), [run_cem_cartpole.py:15-24]()

## Performance Monitoring and Convergence

All training scripts implement standardized performance tracking using rolling averages and convergence thresholds.

### Performance Tracking Pattern

| Component | Implementation | Purpose |
|---|---|---|
| Episode History | `deque(maxlen=100)` | Store recent episode rewards |
| Running Average | `np.mean(episode_history)` | Calculate performance over window |
| Convergence Threshold | `mean_rewards >= 195.0` | CartPole solving criterion |
| Progress Logging | Episode number, timesteps, rewards | Training monitoring |

The convergence check pattern appears consistently across scripts:

- Initialize: `episode_history = deque(maxlen=100)` [run_ql_cartpole.py:26]()
- Track: `episode_history.append(total_rewards)` [run_ql_cartpole.py:56]()
- Evaluate: `mean_rewards = np.mean(episode_history)` [run_ql_cartpole.py:57]()
- Converge: `if mean_rewards >= 195.0: break` [run_ql_cartpole.py:63-65]()

Sources: [run_ql_cartpole.py:26](), [run_ql_cartpole.py:56-65](), [run_cem_cartpole.py:36](), [run_cem_cartpole.py:47-56]()

---

