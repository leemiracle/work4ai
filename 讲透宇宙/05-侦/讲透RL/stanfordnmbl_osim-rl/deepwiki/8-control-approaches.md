<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 8 Control Approaches · fetched 2026-12-07 -->

# Control Approaches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTE_NeurIPS2019_reward.txt](NOTE_NeurIPS2019_reward.txt)
- [cmaes/__init__.py](cmaes/__init__.py)
- [cmaes/optim_L2M2019Ctrl_2D.py](cmaes/optim_L2M2019Ctrl_2D.py)
- [cmaes/optim_par_L2M2019Ctrl.py](cmaes/optim_par_L2M2019Ctrl.py)
- [cmaes/optim_par_L2M2019Ctrl_2D.py](cmaes/optim_par_L2M2019Ctrl_2D.py)
- [cmaes/plot_cma.py](cmaes/plot_cma.py)
- [cmaes/solver.py](cmaes/solver.py)
- [cmaes/solver_cma.py](cmaes/solver_cma.py)
- [cmaes/test_problems.py](cmaes/test_problems.py)
- [cmaes/utils.py](cmaes/utils.py)
- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [examples/train_190803_1_actor](examples/train_190803_1_actor)
- [examples/train_190803_1_critic](examples/train_190803_1_critic)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)
- [osim/env/arm.py](osim/env/arm.py)

</details>



This page documents the control strategies available in the osim-rl repository for generating muscle activations in musculoskeletal simulation environments. The repository supports three main paradigms: **model-based control** (physiologically-plausible reflex controllers), **learning-based control** (deep reinforcement learning with DDPG), and **parameter optimization** (CMA-ES for tuning controller parameters). These approaches can be used independently or combined in hybrid architectures.

For environment-specific reward structures that these controllers optimize, see [Reward Functions](#6). For details on the L2M2019 challenge that these controllers target, see [NeurIPS 2019: Learn to Move - Walk Around](#9.1).

---

## Overview of Control Paradigms

The repository provides three primary control approaches, each with distinct characteristics:

```mermaid
graph TB
    subgraph "Model-Based Control"
        ReflexCtrl["OsimReflexCtrl<br/>(osim_loco_reflex_song2019.py)"]
        LocoCtrl["LocoCtrl<br/>(loco_reflex_song2019.py)"]
        ReflexCtrl --> LocoCtrl
        ReflexParams["45 parameters (3D)<br/>37 parameters (2D)"]
        ReflexCtrl -.uses.-> ReflexParams
    end
    
    subgraph "Learning-Based Control"
        DDPG["DDPG Agent<br/>(keras-rl)"]
        Actor["Actor Network"]
        Critic["Critic Network"]
        Memory["SequentialMemory"]
        DDPG --> Actor
        DDPG --> Critic
        DDPG --> Memory
    end
    
    subgraph "Parameter Optimization"
        CMAES["CMASolver<br/>(solver_cma.py)"]
        Parallel["Parallel Evaluation<br/>(joblib)"]
        CMAES --> Parallel
        Parallel -.optimizes.-> ReflexParams
    end
    
    subgraph "Environments"
        L2M["L2M2019Env"]
        Arm["Arm2DEnv"]
    end
    
    ReflexCtrl --> L2M
    Actor --> L2M
    Actor --> Arm
    CMAES -.tunes.-> ReflexCtrl
    
    subgraph "Hybrid Strategies"
        Imitation["Imitation Learning<br/>(from reflex demos)"]
        Hierarchical["Hierarchical Control<br/>(reflex base + learned)"]
    end
    
    ReflexCtrl -.provides demos.-> Imitation
    ReflexCtrl -.base layer.-> Hierarchical
    Actor -.learns.-> Hierarchical
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:1-135](), [cmaes/solver_cma.py:19-151](), [Diagram 4 from overview]()

---

## Reflex-Based Controller (OsimReflexCtrl)

### Architecture and Implementation

The `OsimReflexCtrl` class provides a physiologically-plausible locomotion controller based on the Song & Geyer (2015) model of spinal reflex circuits. It wraps the core `LocoCtrl` implementation and adapts it for use with osim-rl environments.

```mermaid
graph TB
    subgraph "OsimReflexCtrl Wrapper"
        Wrapper["OsimReflexCtrl<br/>(osim_loco_reflex_song2019.py)"]
        ObsAdapter["_obs2reflexobs()<br/>Converts environment observations"]
        StimAdapter["_reflexstim2stim()<br/>Converts to muscle order"]
    end
    
    subgraph "Core Controller"
        LocoCtrl["LocoCtrl<br/>(loco_reflex_song2019.py)"]
        SpinalControl["spinal_control_leg()"]
        BrainControl["brain_control()"]
        PhaseDetection["Phase State Machine"]
    end
    
    subgraph "Control Parameters"
        ParSpace["par_space<br/>(valid ranges)"]
        CPKeys["cp_keys<br/>(45 parameter names)"]
        CPMap["cp_map<br/>(parameter dictionary)"]
    end
    
    subgraph "Muscle Groups"
        HAB["HAB (hip abductors)"]
        HFL["HFL (hip flexors)"]
        GLU["GLU (gluteus)"]
        HAM["HAM (hamstrings)"]
        VAS["VAS (vastus)"]
        GAS["GAS (gastrocnemius)"]
        SOL["SOL (soleus)"]
        TA["TA (tibialis anterior)"]
    end
    
    Wrapper --> ObsAdapter
    Wrapper --> LocoCtrl
    LocoCtrl --> SpinalControl
    LocoCtrl --> BrainControl
    LocoCtrl --> PhaseDetection
    
    SpinalControl --> HAB
    SpinalControl --> HFL
    SpinalControl --> GLU
    SpinalControl --> HAM
    SpinalControl --> VAS
    SpinalControl --> GAS
    SpinalControl --> SOL
    SpinalControl --> TA
    
    ParSpace --> LocoCtrl
    CPKeys --> CPMap
    CPMap --> LocoCtrl
    
    Wrapper --> StimAdapter
    StimAdapter --> HAB
    StimAdapter --> HFL
    StimAdapter --> GLU
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:13-135](), [envs/control/loco_reflex_song2019.py:23-154]()

### Control Modes and Dimensionality

The controller supports both 2D and 3D control modes with different parameter counts:

| Mode | Parameters | Control Dimension | Muscle Groups |
|------|-----------|-------------------|---------------|
| 3D | 45 | `control_dimension=3` | 11 muscles per leg (including HAB, HAD) |
| 2D | 37 | `control_dimension=2` | 9 muscles per leg (no frontal plane) |

```mermaid
graph LR
    subgraph "Initialization"
        Init["__init__(dt, mode)"]
        Mode3D["mode='3D'<br/>n_par=45"]
        Mode2D["mode='2D'<br/>n_par=37"]
        Init --> Mode3D
        Init --> Mode2D
    end
    
    subgraph "Parameter Space"
        ParSpace["par_space<br/>(min, max tuples)"]
        CPKeys["cp_keys<br/>(parameter names)"]
    end
    
    subgraph "LocoCtrl Instance"
        CtrlInstance["self.ctrl = LocoCtrl()"]
        Params["params vector"]
        CtrlInstance -.receives.-> Params
    end
    
    Mode3D --> CPKeys
    Mode2D --> CPKeys
    CPKeys --> ParSpace
    ParSpace --> CtrlInstance
    
    subgraph "Methods"
        Update["update(obs)"]
        SetParams["set_control_params(params)"]
        Reset["reset()"]
    end
    
    CtrlInstance --> Update
    CtrlInstance --> SetParams
    CtrlInstance --> Reset
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:15-28](), [envs/control/loco_reflex_song2019.py:126-154]()

### Control Parameter Structure

The controller uses 45 parameters (3D mode) organized into functional groups:

```mermaid
graph TB
    subgraph "Trunk Control Parameters"
        TrunkTgt["theta_tgt<br/>(trunk angle target)"]
        TrunkC0["c0<br/>(base trunk control)"]
        TrunkCV["cv<br/>(velocity modulation)"]
    end
    
    subgraph "Hip Flexor Parameters"
        HFLPG["HFL_3_PG, HFL_6_PG, HFL_10_PG<br/>(proportional gains)"]
        HFLDG["HFL_3_DG, HFL_6_DG<br/>(derivative gains)"]
    end
    
    subgraph "Gluteus Parameters"
        GLUPG["GLU_3_PG, GLU_6_PG, GLU_10_PG"]
        GLUDG["GLU_3_DG, GLU_6_DG"]
    end
    
    subgraph "Knee Control"
        KneeTgt["knee_sw_tgt, knee_tgt, knee_off_st"]
        VASPG["VAS_1_FG, VAS_2_PG, VAS_10_PG"]
        BFSHPG["BFSH_2_PG, BFSH_7_PG, BFSH_8_PG, BFSH_10_PG"]
        BFSHDG["BFSH_7_DG_alpha, BFSH_8_DG"]
    end
    
    subgraph "Ankle Control"
        AnkleTgt["ankle_tgt"]
        GASFG["GAS_2_FG"]
        SOLFG["SOL_1_FG"]
        TAPG["TA_5_PG"]
    end
    
    subgraph "Frontal Plane (3D only)"
        HABPG["HAB_3_PG, HAB_6_PG"]
        HABDG["HAB_3_DG"]
        HADPG["HAD_3_PG, HAD_6_PG"]
        HADDG["HAD_3_DG"]
    end
```

Parameter ranges are defined in `par_space` tuple at [envs/control/loco_reflex_song2019.py:87-117]().

**Sources:** [envs/control/loco_reflex_song2019.py:69-117](), [osim/control/params_2D.txt:1-38]()

### Observation to Reflex Sensor Mapping

The `_obs2reflexobs()` method converts environment observations to the controller's expected sensor format:

```mermaid
graph LR
    subgraph "Environment Observation"
        PelvisObs["pelvis dict<br/>(roll, pitch, vel)"]
        LegObs["r_leg/l_leg dicts<br/>(joints, muscles, GRF)"]
    end
    
    subgraph "Sensor Data Structure"
        BodySensors["body sensors<br/>(theta, d_pos, dtheta)"]
        LegSensors["leg sensors<br/>(contact, load, angles, forces)"]
    end
    
    subgraph "Coordinate Transformations"
        Theta["theta[0]: roll (x-axis)<br/>theta[1]: pitch (y-axis)"]
        DPos["d_pos[0]: forward (x)<br/>d_pos[1]: leftward (y)"]
        Angles["phi_hip, phi_knee, phi_ankle<br/>alpha = hip - 0.5*knee"]
    end
    
    PelvisObs --> BodySensors
    LegObs --> LegSensors
    
    BodySensors --> Theta
    BodySensors --> DPos
    LegSensors --> Angles
    
    subgraph "Contact Detection"
        GRF["ground_reaction_forces[2]<br/>(vertical component)"]
        Contact["contact_ipsi = 1 if load > 0.1"]
        GRF --> Contact
    end
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:55-97]()

---

## Learning-Based Control (DDPG)

### DDPG Agent Architecture

The repository uses the Deep Deterministic Policy Gradient (DDPG) algorithm from `keras-rl` for learning continuous control policies. Training examples are provided for both `Arm2DEnv` and `L2M2019Env`.

```mermaid
graph TB
    subgraph "Actor Network"
        ObsInput["observation_input<br/>(env observation space)"]
        ActorLayers["dense_1, dense_2, dense_3<br/>(hidden layers)"]
        ActorOutput["dense_4<br/>(action output)"]
        ActorActivation["activation: tanh/sigmoid<br/>(bounded actions)"]
        
        ObsInput --> ActorLayers
        ActorLayers --> ActorOutput
        ActorOutput --> ActorActivation
    end
    
    subgraph "Critic Network"
        ObsInput2["observation_input"]
        ActionInput["action_input"]
        Flatten["flatten_2"]
        Concat["concatenate_1"]
        CriticLayers["dense_5, dense_6, dense_7"]
        QValue["dense_8<br/>(Q-value output)"]
        
        ObsInput2 --> Flatten
        ActionInput --> Concat
        Flatten --> Concat
        Concat --> CriticLayers
        CriticLayers --> QValue
    end
    
    subgraph "Memory and Exploration"
        Memory["SequentialMemory<br/>(limit=100000)"]
        Noise["OrnsteinUhlenbeckProcess<br/>(exploration noise)"]
    end
    
    subgraph "DDPG Agent"
        Agent["DDPGAgent"]
        Processor["Processor<br/>(observation preprocessing)"]
        Agent --> Memory
        Agent --> Noise
        Agent --> Processor
    end
    
    ActorActivation -.policy.-> Agent
    QValue -.value.-> Agent
```

**Sources:** [examples/train_190803_1_actor:1-5](), [examples/train_190803_1_critic:1-5]()

### Training Configuration for Arm2DEnv

Example DDPG training setup for the 2D arm reaching task:

| Component | Configuration |
|-----------|---------------|
| **Actor Network** | Input: obs_space → Dense(256) → Dense(128) → Dense(64) → Output: action_space |
| **Critic Network** | Input: [obs, action] → Concatenate → Dense(512) → Dense(256) → Dense(128) → Q-value |
| **Memory** | SequentialMemory(limit=100000) |
| **Exploration** | OrnsteinUhlenbeckProcess(theta=0.15, mu=0, sigma=0.3) |
| **Optimizer** | Adam(lr=0.001 for actor, lr=0.002 for critic) |
| **Batch Size** | 64 |
| **Gamma** | 0.99 |

**Sources:** [osim/env/arm.py:1-120](), [examples/train_190803_1_actor](), [examples/train_190803_1_critic]()

### Simple Control Example: Arm2DEnv

The `Arm2DEnv` provides a basic example of control for a 2D arm reaching task:

```mermaid
graph TB
    subgraph "Arm2DEnv"
        Reset["reset()"]
        Step["step(action)"]
        Reward["reward()"]
        GetObs["get_observation()"]
    end
    
    subgraph "Observation Space"
        TargetPos["target_x, target_y"]
        JointState["r_shoulder, r_elbow<br/>(pos, vel, acc)"]
        MuscleAct["6 muscle activations"]
        MarkerPos["r_radius_styloid pos"]
        
        Obs["observation vector<br/>(size: 16)"]
        TargetPos --> Obs
        JointState --> Obs
        MuscleAct --> Obs
        MarkerPos --> Obs
    end
    
    subgraph "Action Space"
        MuscleCmd["6 muscle activations<br/>(continuous [0, 1])"]
    end
    
    subgraph "Reward Calculation"
        Distance["penalty = (marker_pos - target)**2"]
        RewardFunc["reward = 1 - penalty"]
        NanCheck["if isnan: penalty = 1"]
        
        Distance --> NanCheck
        NanCheck --> RewardFunc
    end
    
    Reset --> GetObs
    GetObs --> Obs
    Step --> MuscleCmd
    Step --> Reward
    Reward --> Distance
```

**Sources:** [osim/env/arm.py:10-104]()

---

## Parameter Optimization with CMA-ES

### CMA-ES Solver Architecture

The Covariance Matrix Adaptation Evolution Strategy (CMA-ES) is used to optimize the parameters of the reflex controller. The implementation supports parallel evaluation for efficient optimization.

```mermaid
graph TB
    subgraph "Optimization Problem"
        CMATrain["CMATrainPar<br/>(optim_par_L2M2019Ctrl.py)"]
        FuncF["f(v_params)<br/>(evaluates population)"]
        FuncFind["f_ind(params)<br/>(evaluates individual)"]
    end
    
    subgraph "CMASolver"
        Solver["CMASolver<br/>(solver_cma.py)"]
        Options["CMAOptions<br/>(popsize, maxiter, verbosity)"]
        Normalize["normalize/unnormalize<br/>(parameter scaling)"]
    end
    
    subgraph "Parallel Evaluation"
        Joblib["Parallel(n_jobs=N_PROC)"]
        Workers["delayed(f_ind)<br/>(parallel workers)"]
        Timeout["timeout=TIMEOUT<br/>(10 minutes)"]
    end
    
    subgraph "Environment Execution"
        EnvSetup["L2M2019Env(difficulty, seed)"]
        CtrlSetup["OsimReflexCtrl(mode, dt)"]
        EnvReset["env.reset(init_pose)"]
        EnvStep["env.step(action)<br/>(timestep_limit steps)"]
        TotalReward["Accumulate total_reward"]
    end
    
    CMATrain --> FuncF
    FuncF --> Joblib
    Joblib --> Workers
    Workers --> FuncFind
    FuncFind --> EnvSetup
    EnvSetup --> CtrlSetup
    CtrlSetup --> EnvReset
    EnvReset --> EnvStep
    EnvStep --> TotalReward
    TotalReward -.return.-> Workers
    
    Solver --> CMATrain
    Options --> Solver
    Normalize --> Solver
    
    subgraph "Best Parameter Tracking"
        BestReward["best_total_reward"]
        SaveParams["np.savetxt(filename, params)"]
        TotalReward -.compare.-> BestReward
        BestReward --> SaveParams
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:1-115](), [cmaes/solver_cma.py:19-151]()

### Optimization Configuration

Configuration for CMA-ES optimization of reflex controller parameters:

| Parameter | 3D Configuration | 2D Configuration |
|-----------|------------------|------------------|
| **Parameter Count** | 45 | 37 |
| **Population Size** | 16 (N_POP) | 16 |
| **Parallel Workers** | 2 (N_PROC) | 2 |
| **Timeout** | 600 seconds | 600 seconds |
| **Max Iterations** | 400 | 400 |
| **Initial Sigma** | 0.01 | 0.01 |
| **Simulation Time** | 20 seconds | 20 seconds |
| **Timestep** | 0.01 seconds | 0.01 seconds |

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:8-14](), [cmaes/optim_par_L2M2019Ctrl_2D.py:8-14]()

### Initial Pose Configuration

The optimization uses a specific initial pose to standardize evaluations:

```python
init_pose = np.array([
    1.5,              # forward speed
    0.9,              # pelvis height
    10*np.pi/180,     # trunk lean
    -3*np.pi/180, -30*np.pi/180, -10*np.pi/180, 10*np.pi/180,  # right leg
    -3*np.pi/180,   5*np.pi/180, -40*np.pi/180,  0*np.pi/180   # left leg
])
```

Format: `[speed, height, trunk_lean, r_hip_abd, r_hip_ext, r_knee_ext, r_ankle_ext, l_hip_abd, l_hip_ext, l_knee_ext, l_ankle_ext]`

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:16-18](), [cmaes/optim_par_L2M2019Ctrl_2D.py:16-18]()

### Evaluation Function Structure

```mermaid
graph TB
    subgraph "f_ind Function Flow"
        Start["f_ind(n_gen, i_worker, params)"]
        InitLoop["Initialization Loop<br/>(with error handling)"]
        CreateCtrl["locoCtrl = OsimReflexCtrl()"]
        CreateEnv["env = L2M2019Env()"]
        ChangeModel["env.change_model(model, difficulty)"]
        ResetEnv["env.reset(init_pose)"]
        
        Start --> InitLoop
        InitLoop --> CreateCtrl
        InitLoop --> CreateEnv
        CreateEnv --> ChangeModel
        ChangeModel --> ResetEnv
    end
    
    subgraph "Simulation Loop"
        SetParams["locoCtrl.set_control_params(params)"]
        UpdateCtrl["action = locoCtrl.update(obs_dict)"]
        StepEnv["env.step(action)"]
        AccumReward["total_reward += reward"]
        CheckDone["if done: break"]
        
        ResetEnv --> SetParams
        SetParams --> UpdateCtrl
        UpdateCtrl --> StepEnv
        StepEnv --> AccumReward
        AccumReward --> CheckDone
        CheckDone -.continue.-> SetParams
    end
    
    subgraph "Return Value"
        PrintStats["print score, time, footsteps"]
        Return["return total_reward"]
        
        CheckDone -.done.-> PrintStats
        PrintStats --> Return
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:20-61]()

### Parallel Evaluation with Error Handling

The CMA-ES implementation includes robust error handling for parallel evaluation:

```mermaid
graph TB
    subgraph "CMATrainPar.f()"
        IncrementGen["self.n_gen += 1"]
        TimeoutLoop["timeout_error = True"]
    end
    
    subgraph "Parallel Execution"
        TryBlock["try: Parallel evaluation"]
        JoblibCall["Parallel(n_jobs=N_PROC, timeout=TIMEOUT)"]
        DelayedCalls["delayed(f_ind) for each param set"]
        Results["v_total_reward = results"]
        SetFlag["timeout_error = False"]
        
        TryBlock --> JoblibCall
        JoblibCall --> DelayedCalls
        DelayedCalls --> Results
        Results --> SetFlag
    end
    
    subgraph "Error Handling"
        ExceptBlock["except: timeout error"]
        IncrementError["error_count += 1"]
        PrintError["print 'timeout error'"]
        Retry["Loop until success"]
        
        ExceptBlock --> IncrementError
        IncrementError --> PrintError
        PrintError --> Retry
    end
    
    subgraph "Best Parameter Update"
        CheckBest["if reward > best_total_reward"]
        UpdateBest["self.best_total_reward = reward"]
        SaveFile["np.savetxt(filename, params)"]
        
        Results --> CheckBest
        CheckBest --> UpdateBest
        UpdateBest --> SaveFile
    end
    
    IncrementGen --> TimeoutLoop
    TimeoutLoop --> TryBlock
    TryBlock -.timeout.-> ExceptBlock
    SetFlag --> CheckBest
    
    subgraph "Return"
        NegateRewards["return [-r for r in v_total_reward]"]
        CheckBest --> NegateRewards
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:64-97]()

---

## Hybrid Control Strategies

### Imitation Learning from Reflex Controller

The reflex controller can serve as a source of demonstrations for imitation learning:

```mermaid
graph LR
    subgraph "Expert Controller"
        ReflexCtrl["OsimReflexCtrl<br/>(with optimized params)"]
        ExpertPolicy["Expert Policy<br/>(deterministic)"]
        ReflexCtrl --> ExpertPolicy
    end
    
    subgraph "Demonstration Collection"
        Rollouts["Collect Trajectories<br/>(obs, action pairs)"]
        Dataset["Expert Dataset"]
        ExpertPolicy --> Rollouts
        Rollouts --> Dataset
    end
    
    subgraph "Learning Agent"
        NeuralNet["Neural Network Policy"]
        SupervisedLoss["Supervised Loss<br/>(behavior cloning)"]
        Dataset --> SupervisedLoss
        SupervisedLoss --> NeuralNet
    end
    
    subgraph "Fine-Tuning"
        RLFine["RL Fine-Tuning<br/>(optional)"]
        NeuralNet -.initialize.-> RLFine
    end
```

This approach allows the learned policy to bootstrap from the physiologically-plausible reflex controller before fine-tuning with reinforcement learning.

**Sources:** [Diagram 4 from overview](), [osim/control/osim_loco_reflex_song2019.py:1-135]()

### Hierarchical Control Architecture

Hierarchical control combines the reflex controller as a base layer with a learned high-level policy:

```mermaid
graph TB
    subgraph "High-Level Policy"
        HLRL["Learned Policy<br/>(Neural Network)"]
        HLObs["High-level observations<br/>(target velocity, position)"]
        HLActions["Modulation parameters<br/>(target angles, gains)"]
        
        HLObs --> HLRL
        HLRL --> HLActions
    end
    
    subgraph "Low-Level Controller"
        ReflexBase["OsimReflexCtrl<br/>(base reflex circuits)"]
        Modulated["Modulated Parameters"]
        MuscleStim["Muscle Stimulations"]
        
        HLActions --> Modulated
        Modulated --> ReflexBase
        ReflexBase --> MuscleStim
    end
    
    subgraph "Environment"
        L2M2019["L2M2019Env"]
        MuscleStim --> L2M2019
        L2M2019 -.observations.-> HLObs
    end
    
    subgraph "Training"
        HLReward["High-Level Reward<br/>(task completion)"]
        L2M2019 --> HLReward
        HLReward -.gradient.-> HLRL
    end
```

In this architecture:
- The **low-level controller** (reflex-based) handles fast, local feedback loops
- The **high-level policy** (learned) provides strategic modulation of reflex parameters
- The learned policy operates at a slower timescale than the reflex controller

**Sources:** [Diagram 4 from overview](), [envs/control/loco_reflex_song2019.py:23-154]()

### Curriculum Learning with Difficulty Levels

The `L2M2019Env` supports multiple difficulty levels that can be used for curriculum learning:

| Difficulty | Description | Use Case |
|-----------|-------------|----------|
| 0 | Basic locomotion | Initial training / parameter optimization |
| 2 | Round 1 (right-side targets) | Progressive training |
| 3 | Round 2 (omnidirectional) | Advanced navigation |

```mermaid
graph LR
    subgraph "Curriculum Stages"
        Stage0["difficulty=0<br/>Basic Walking"]
        Stage2["difficulty=2<br/>Forward Targets"]
        Stage3["difficulty=3<br/>Omnidirectional"]
        
        Stage0 --> Stage2
        Stage2 --> Stage3
    end
    
    subgraph "Progressive Training"
        Train0["Train/Optimize at difficulty=0"]
        Transfer2["Transfer to difficulty=2"]
        Train2["Fine-tune at difficulty=2"]
        Transfer3["Transfer to difficulty=3"]
        Train3["Fine-tune at difficulty=3"]
        
        Train0 --> Transfer2
        Transfer2 --> Train2
        Train2 --> Transfer3
        Transfer3 --> Train3
    end
```

**Sources:** [cmaes/optim_par_L2M2019Ctrl.py:24](), [cmaes/optim_par_L2M2019Ctrl_2D.py:24]()

---

## Control Parameter Files

Optimized parameter sets are stored as text files for reuse:

```mermaid
graph TB
    subgraph "Parameter Storage"
        Params2D["osim/control/params_2D.txt<br/>(37 parameters)"]
        BestParams["optim_data/cma/*_best.txt<br/>(optimization results)"]
    end
    
    subgraph "Loading Parameters"
        LoadTxt["np.loadtxt(filename)"]
        Params2D --> LoadTxt
        BestParams --> LoadTxt
    end
    
    subgraph "Controller Initialization"
        CreateCtrl["OsimReflexCtrl(mode='2D')"]
        SetParams["ctrl.set_control_params(params)"]
        LoadTxt --> SetParams
        CreateCtrl --> SetParams
    end
    
    subgraph "Evaluation"
        EnvStep["env.step(action)"]
        SetParams --> EnvStep
    end
```

Example parameter file format at [osim/control/params_2D.txt:1-38]() shows 37 floating-point values, one per line, corresponding to the parameter order in `cp_keys`.

**Sources:** [osim/control/params_2D.txt:1-38](), [cmaes/optim_par_L2M2019Ctrl.py:85-95]()

---

