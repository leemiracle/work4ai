<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 5 Training and Deployment · fetched 2026-12-07 -->

# Training and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



This page documents the complete training-to-deployment pipeline in LeggedGym-Ex, covering the workflow from initial policy training through model export to real robot deployment. The pipeline consists of five distinct phases: configuration, training, checkpointing, export, and deployment. Each phase uses specific utilities and follows well-defined patterns to ensure consistency across different robot platforms and RL methods.

**Scope**: This page focuses on the practical workflow of training policies and deploying them. For detailed information about specific RL algorithms, see [Page 4](#4). For configuration parameters, see [Page 8](#8). For the underlying simulator abstractions, see [Page 3](#3).

---

## Training Workflow Overview

The training workflow follows a standardized pipeline regardless of which robot or RL method is being used. The task registry acts as the central factory for creating environments and algorithm runners.

```mermaid
flowchart TB
    subgraph Configuration["Configuration Phase"]
        A1["task_registry.get_cfgs()"]
        A2["Returns: env_cfg, train_cfg"]
        A3["update_cfg_from_args()"]
        A1 --> A2
        A2 --> A3
    end
    
    subgraph Training["Training Phase"]
        B1["task_registry.make_env()"]
        B2["Environment Instance<br/>LeggedRobot subclass"]
        B3["task_registry.make_alg_runner()"]
        B4["OnPolicyRunner<br/>PPO algorithm"]
        B5["runner.learn()"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
    end
    
    subgraph Checkpointing["Checkpointing Phase"]
        C1["runner.save()"]
        C2["logs/experiment_name/run_name/"]
        C3["model_*.pt files"]
        C4["Saved every 500 iterations"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
    end
    
    subgraph Export["Export Phase"]
        D1["PolicyExporter variants"]
        D2["torch.jit.script()"]
        D3["exported/*.pt files"]
        D4["Optional: torch.onnx.export()"]
        
        D1 --> D2
        D2 --> D3
        D1 --> D4
    end
    
    subgraph Deployment["Deployment Phase"]
        E1["play.py script"]
        E2["Load exported policy"]
        E3["interaction_loop()"]
        E4["Real robot or evaluation"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    
    Configuration --> Training
    Training --> Checkpointing
    Checkpointing --> Export
    Export --> Deployment
    
    B5 -.iteration loop.-> C1
```

**Sources**: [legged_gym/scripts/play.py:219-250](), [legged_gym/utils/helpers.py:102-139]()

---

## Configuration Phase

Before training begins, the system loads two configuration objects: `env_cfg` (environment parameters) and `train_cfg` (training hyperparameters). These configurations define every aspect of the training run.

### Configuration Loading

The task registry retrieves configurations based on the task name:

| Step | Function | Returns | Purpose |
|------|----------|---------|---------|
| 1 | `task_registry.get_cfgs(name=args.task)` | `env_cfg, train_cfg` | Load base configurations |
| 2 | `update_cfg_from_args(env_cfg, cfg_train, args)` | Updated configs | Override with CLI arguments |
| 3 | `task_registry.make_env(name, args, env_cfg)` | `env, env_cfg` | Instantiate environment |

### Command Line Arguments

```mermaid
graph LR
    subgraph CLI["Command Line Arguments"]
        task["--task<br/>Task name"]
        num_envs["--num_envs<br/>Parallel environments"]
        max_iters["--max_iterations<br/>Training duration"]
        resume["--resume<br/>Continue training"]
        ckpt["--ckpt<br/>Checkpoint iteration"]
        load_run["--load_run<br/>Run directory"]
        wandb["--sync_wandb<br/>Enable W&B logging"]
    end
    
    subgraph Update["update_cfg_from_args()"]
        env_update["env_cfg.env.num_envs = args.num_envs"]
        train_update["cfg_train.runner.max_iterations"]
        resume_update["cfg_train.runner.resume"]
        ckpt_update["cfg_train.runner.checkpoint"]
    end
    
    task --> Update
    num_envs --> env_update
    max_iters --> train_update
    resume --> resume_update
    ckpt --> ckpt_update
```

**Key configuration parameters**:
- `args.task`: Specifies robot + method (e.g., `"go2_wtw"`, `"tron1_sf_ee"`)
- `args.num_envs`: Overrides default parallel environment count (default: 4096)
- `args.max_iterations`: Training duration in policy update iterations
- `args.resume`: Load checkpoint and continue training
- `args.ckpt`: Specific checkpoint iteration to load (-1 for latest)

**Sources**: [legged_gym/utils/helpers.py:102-139](), [legged_gym/utils/helpers.py:141-167]()

---

## Training Loop Execution

Once configuration is complete, the training loop executes through the PPO runner. The system collects experience in parallel environments, updates the policy, and periodically saves checkpoints.

### PPO Training Loop Structure

```mermaid
flowchart TB
    subgraph Initialization["Initialization"]
        I1["OnPolicyRunner.__init__()"]
        I2["Create actor-critic network"]
        I3["Create optimizer"]
        I4["Initialize storage buffers"]
        
        I1 --> I2
        I2 --> I3
        I3 --> I4
    end
    
    subgraph Collection["Experience Collection"]
        C1["for step in num_steps_per_env"]
        C2["obs = env.get_observations()"]
        C3["actions = actor_critic.act()"]
        C4["obs, rewards, dones = env.step()"]
        C5["storage.add_transitions()"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
        C4 --> C5
        C5 -.next step.-> C1
    end
    
    subgraph Update["Policy Update"]
        U1["storage.compute_returns()"]
        U2["for mini_batch in dataset"]
        U3["Compute PPO loss"]
        U4["optimizer.step()"]
        U5["Update learning rate"]
        
        U1 --> U2
        U2 --> U3
        U3 --> U4
        U4 --> U5
        U5 -.next batch.-> U2
    end
    
    subgraph Checkpoint["Checkpointing"]
        K1["if it % save_interval == 0"]
        K2["runner.save()"]
        K3["torch.save actor_critic.state_dict"]
        K4["torch.save optimizer.state_dict"]
        
        K1 --> K2
        K2 --> K3
        K3 --> K4
    end
    
    Initialization --> Collection
    Collection --> Update
    Update --> Checkpoint
    Checkpoint -.iteration loop.-> Collection
```

### Checkpoint File Structure

Checkpoints are saved to `logs/{experiment_name}/{run_name}/` with the following structure:

| File Pattern | Contents | Frequency |
|--------------|----------|-----------|
| `model_{iteration}.pt` | Actor-critic network state | Every 500 iterations |
| `optimizer_{iteration}.pt` | Optimizer state (Adam) | Every 500 iterations |
| `estimator_{iteration}.pt` | Estimator network state (EE methods only) | Every 500 iterations |

**Sources**: Based on RSL-RL runner pattern (external dependency)

---

## Running Inference with play.py

The `play.py` script provides an interactive environment for testing trained policies. It loads a trained checkpoint, creates an evaluation environment, and runs an interaction loop with optional joystick control and visualization.

### play.py Execution Flow

```mermaid
flowchart TB
    subgraph Initialization["Initialization - play() function"]
        P1["parse args with get_args()"]
        P2["task_registry.get_cfgs()"]
        P3["override_configs()"]
        P4["task_registry.make_env()"]
        P5["task_registry.make_alg_runner()"]
        P6["runner.get_inference_policy()"]
        
        P1 --> P2
        P2 --> P3
        P3 --> P4
        P4 --> P5
        P5 --> P6
    end
    
    subgraph Export["Policy Export"]
        E1["export_policy()"]
        E2["Select PolicyExporter variant"]
        E3["torch.jit.script()"]
        E4["Optional: torch.onnx.export()"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    
    subgraph Loop["Interaction Loop - interaction_loop()"]
        L1["Initialize Logger"]
        L2["Setup Joystick if needed"]
        L3["for i in range(10*max_episode_length)"]
        L4["Update commands from joystick"]
        L5["Set camera to follow robot"]
        L6["Get observations by task type"]
        L7["actions = policy(obs)"]
        L8["obs, rewards, dones = env.step()"]
        L9["logger.log_states()"]
        L10["logger.log_rewards()"]
        L11["time.sleep() for real-time"]
        
        L1 --> L2
        L2 --> L3
        L3 --> L4
        L4 --> L5
        L5 --> L6
        L6 --> L7
        L7 --> L8
        L8 --> L9
        L9 --> L10
        L10 --> L11
        L11 -.next iteration.-> L3
    end
    
    Initialization --> Export
    Export --> Loop
```

### Configuration Overrides for Testing

The `override_configs()` function modifies environment parameters for evaluation:

| Parameter | Training Value | Testing Value | Reason |
|-----------|---------------|---------------|---------|
| `env.num_envs` | 4096 | min(4096, 16) | Reduce compute for visualization |
| `terrain.num_rows` | 10 | 2 | Smaller terrain grid |
| `terrain.num_cols` | 20 | 2 | Smaller terrain grid |
| `terrain.curriculum` | True | False | Fixed terrain difficulty |
| `terrain.selected` | False | True | Manual terrain selection |
| `env.debug` | False | True | Enable debug visualizations |

**Sources**: [legged_gym/scripts/play.py:13-73]()

### Task-Specific Observation Handling

Different RL methods require different observation structures. The interaction loop branches based on task name:

```mermaid
graph TD
    subgraph TaskDetection["Task Type Detection"]
        T1["Check task name string"]
        T2["'ts' in task_name or 'cat' in task_name"]
        T3["'ee' in task_name"]
        T4["'dreamwaq' in task_name"]
        T5["else: vanilla"]
        
        T1 --> T2
        T1 --> T3
        T1 --> T4
        T1 --> T5
    end
    
    subgraph Observations["get_observations() return values"]
        O1["Teacher-Student:<br/>obs_buf, privileged_obs_buf,<br/>obs_history, critic_obs"]
        O2["Explicit Estimator:<br/>estimator_features,<br/>estimator_labels, _"]
        O3["DreamWaQ:<br/>obs_buf, privileged_obs_buf,<br/>obs_history, explicit_labels,<br/>next_states"]
        O4["Vanilla:<br/>obs"]
        
        T2 --> O1
        T3 --> O2
        T4 --> O3
        T5 --> O4
    end
    
    subgraph PolicyCall["Policy Invocation"]
        A1["actions = policy(obs_buf, obs_history)"]
        A2["actions = policy(estimator_features)"]
        A3["actions = policy(obs_buf, obs_history)"]
        A4["actions = policy(obs)"]
        
        O1 --> A1
        O2 --> A2
        O3 --> A3
        O4 --> A4
    end
```

**Sources**: [legged_gym/scripts/play.py:105-150]()

### Logging and Visualization

The `Logger` class tracks joint states, velocities, commands, and rewards:

| Logged Quantity | Access Path | Usage |
|-----------------|-------------|-------|
| DOF position target | `actions[robot_index, joint_index] * action_scale` | Track command following |
| DOF position actual | `env.simulator.dof_pos[robot_index, joint_index]` | Compare with target |
| DOF velocity | `env.simulator.dof_vel[robot_index, joint_index]` | Monitor dynamics |
| DOF torque | `env.simulator.torques[robot_index, joint_index]` | Check control effort |
| Base velocities | `env.simulator.base_lin_vel`, `base_ang_vel` | Verify locomotion |
| Contact forces | `env.simulator.link_contact_forces[..., feet_indices, 2]` | Gait analysis |

After `stop_state_log` steps (default: 300), the logger generates matplotlib plots showing state trajectories.

**Sources**: [legged_gym/scripts/play.py:99-188]()

---

## Policy Export System

Before deployment, trained PyTorch models must be converted to formats suitable for C++ inference or embedded systems. LeggedGym-Ex provides specialized exporter classes for each network architecture type.

### PolicyExporter Architecture

```mermaid
graph TB
    subgraph Selection["Exporter Selection - export_policy()"]
        S1["Check task name"]
        S2["'ts' in task_name or 'cat'"]
        S3["'ee' in task_name"]
        S4["'dreamwaq' in task_name"]
        S5["else: vanilla"]
        
        S1 --> S2
        S1 --> S3
        S1 --> S4
        S1 --> S5
    end
    
    subgraph Exporters["Exporter Classes"]
        E1["PolicyExporterTS"]
        E2["PolicyExporterEE"]
        E3["PolicyExporterWaQ"]
        E4["PolicyExporter"]
        E5["PolicyExporterLSTM"]
        
        S2 --> E1
        S3 --> E2
        S4 --> E3
        S5 --> E4
    end
    
    subgraph Components["Copied Components"]
        C1["TS: actor + encoder"]
        C2["EE: actor + estimator"]
        C3["WaQ: actor + vae"]
        C4["Standard: actor only"]
        C5["LSTM: actor + memory"]
        
        E1 -.copies.-> C1
        E2 -.copies.-> C2
        E3 -.copies.-> C3
        E4 -.copies.-> C4
        E5 -.copies.-> C5
    end
    
    subgraph Formats["Export Formats"]
        F1["TorchScript .pt"]
        F2["Optional ONNX .onnx"]
        
        C1 --> F1
        C2 --> F1
        C3 --> F1
        C4 --> F1
        C5 --> F1
        
        C1 -.if export_onnx.-> F2
        C2 -.if export_onnx.-> F2
        C3 -.if export_onnx.-> F2
        C4 -.if export_onnx.-> F2
    end
```

### Exporter Class Comparison

| Exporter Class | Forward Pass | Components | ONNX Inputs | Use Case |
|----------------|--------------|------------|-------------|----------|
| `PolicyExporter` | `actor(obs)` | `actor` | `nn_input` (1D) | Vanilla RL methods |
| `PolicyExporterTS` | `encoder(history)`<br/>`actor(obs + latent)` | `actor`<br/>`history_encoder` | `obs_input`<br/>`obs_history_input` | Teacher-student, CAT |
| `PolicyExporterEE` | `estimator(obs_history)`<br/>`actor(obs_history + estimated)` | `actor`<br/>`estimator` | `nn_input` (1D) | Explicit estimator |
| `PolicyExporterWaQ` | `vae.inference(history)`<br/>`actor(obs + vae_out)` | `actor`<br/>`vae` | `obs_input`<br/>`obs_history_input` | DreamWaQ |
| `PolicyExporterLSTM` | `memory(x, (h, c))`<br/>`actor(out)` | `actor`<br/>`memory (LSTM)` | N/A (stateful) | Recurrent policies |

**Sources**: [legged_gym/utils/helpers.py:180-353]()

### TorchScript Export Process

All exporters follow the same TorchScript conversion pattern:

1. **Deep copy networks to CPU**: `copy.deepcopy(actor_critic.actor).to('cpu')`
2. **Trace with torch.jit.script**: `traced_script_module = torch.jit.script(self)`
3. **Save to file**: `traced_script_module.save(path_pt)`

The filename format encodes run metadata: `{run_name}_ite{checkpoint_iteration}.pt`

**Sources**: [legged_gym/utils/helpers.py:188-208]()

### ONNX Export Process

When `--export_onnx` flag is set, exporters additionally produce ONNX format:

```python
# Example from PolicyExporterTS
dummy_obs = torch.randn(1, env_cfg.env.num_observations)
dummy_history = torch.randn(1, env_cfg.env.num_history_obs)
torch.onnx.export(
    self, 
    (dummy_obs, dummy_history),  # Example inputs
    path_onnx,
    verbose=True,
    export_params=True,
    input_names=["obs_input", "obs_history_input"],
    output_names=["nn_output"],
    opset_version=11
)
```

ONNX models enable deployment to:
- TensorRT for NVIDIA platforms
- OpenVINO for Intel platforms
- CoreML for Apple devices
- ONNX Runtime for cross-platform inference

**Sources**: [legged_gym/utils/helpers.py:234-247](), [legged_gym/utils/helpers.py:273-285](), [legged_gym/utils/helpers.py:311-324]()

---

## Exported Policy File Organization

After export, policies are organized in the logs directory:

```
logs/
└── {experiment_name}/
    └── {run_name}/
        ├── model_500.pt
        ├── model_1000.pt
        ├── ...
        ├── model_5000.pt
        └── exported/
            ├── {run_name}_ite5000.pt        # TorchScript
            └── {run_name}_ite5000.onnx      # ONNX (if enabled)
```

### Loading Exported Policies

The `get_load_path()` and `get_load_path_ee()` helper functions locate checkpoints:

```mermaid
flowchart TB
    subgraph LoadPath["get_load_path() logic"]
        L1["List runs in root directory"]
        L2["Sort runs alphabetically"]
        L3["Remove 'exported' directory"]
        L4["Select last_run or specified run"]
        L5["List model_*.pt files in run"]
        L6["Sort by iteration number"]
        L7["Select latest or specified checkpoint"]
        
        L1 --> L2
        L2 --> L3
        L3 --> L4
        L4 --> L5
        L5 --> L6
        L6 --> L7
    end
    
    subgraph LoadPathEE["get_load_path_ee() for EE methods"]
        E1["Same run/checkpoint selection"]
        E2["Find model_*.pt files"]
        E3["Find estimator_*.pt files"]
        E4["Return both paths"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
```

**Default behavior**:
- `load_run=-1`: Use most recent run directory
- `checkpoint=-1`: Use highest iteration number
- Returns full path: `{root}/{run}/model_{iteration}.pt`

**Sources**: [legged_gym/utils/helpers.py:48-100]()

---

## Deployment to Real Robots

Deployed policies run on real robot hardware using the exported TorchScript or ONNX models. The deployment environment differs significantly from simulation and requires careful consideration of latency, sensor noise, and safety constraints.

### Sim-to-Real Considerations

| Challenge | Mitigation Strategy | Implementation |
|-----------|---------------------|----------------|
| Sensor noise | Add noise during training | `cfg.noise.noise_scales`, `cfg.noise.noise_level` |
| Actuator dynamics | Domain randomization of PD gains | `cfg.domain_rand.randomize_gains` |
| Timing variability | Control delay randomization | `cfg.domain_rand.randomize_ctrl_delay` |
| Physical parameters | Mass, friction, COM randomization | `cfg.domain_rand.added_mass_range`, etc. |
| State estimation | Train explicit estimators | Estimator network predicts privileged info |

**Sources**: Based on environment configuration patterns from [legged_gym/envs/tron1_sf/tron1_sf.py:235-260]()

### Real Robot Interface Requirements

Deployed policies expect inputs in the same format as training:

**For vanilla policies**:
- Input: Single observation vector (45-61 dims depending on robot)
- Output: Joint position targets (relative to default pose)

**For teacher-student policies**:
- Input 1: Current observation (45-61 dims)
- Input 2: Observation history buffer (20 frames × obs_dims)
- Output: Joint position targets

**For explicit estimator policies**:
- Input: Observation history buffer (20 frames × obs_dims)
- Internal: Estimator predicts privileged state (24 dims)
- Output: Joint position targets

**For DreamWaQ policies**:
- Input 1: Current observation (45-61 dims)
- Input 2: Observation history buffer (20 frames × obs_dims)
- Internal: VAE inference on history
- Output: Joint position targets

### Action Scaling and Execution

Actions output by the policy must be scaled and offset before execution:

```python
# Pseudo-code for real robot deployment
raw_actions = policy(observations)  # Range: approximately [-1, 1]
dof_targets = raw_actions * action_scale + default_dof_pos

# Send to motors
for i, motor in enumerate(motors):
    motor.set_position_target(dof_targets[i])
```

Key parameters from training configuration:
- `cfg.control.action_scale`: Typically 0.25-0.5 for quadrupeds
- `cfg.init_state.default_joint_angles`: Default pose to offset from
- `cfg.control.decimation`: Simulation steps per policy step (e.g., 4)
- Control frequency: `sim_dt * decimation` (e.g., 0.02s * 4 = 50Hz)

**Sources**: Based on control patterns in base environment (referenced in architecture diagrams)

---

## Monitoring and Debugging Tools

### Joystick Control

The `--use_joystick` flag enables manual command input during evaluation:

```mermaid
graph LR
    subgraph Joystick["Joystick Input Mapping"]
        J1["Left Stick Y → -ly"]
        J2["Left Stick X → -lx"]
        J3["Right Stick X → -rx"]
    end
    
    subgraph Commands["Command Update"]
        C1["env.commands[:, 0] = -joystick.ly"]
        C2["env.commands[:, 1] = -joystick.lx"]
        C3["env.commands[:, 2] = -joystick.rx"]
    end
    
    subgraph Velocities["Velocity Commands"]
        V1["commands[0] → lin_vel_x"]
        V2["commands[1] → lin_vel_y"]
        V3["commands[2] → ang_vel_yaw"]
    end
    
    J1 --> C1
    J2 --> C2
    J3 --> C3
    
    C1 --> V1
    C2 --> V2
    C3 --> V3
```

Supported joystick types (set with `--joystick_type`):
- `xbox`: Xbox controller (default)
- `switch`: Nintendo Switch controller

**Sources**: [legged_gym/scripts/play.py:116-130]()

### Camera Following Mode

The `--follow_robot` flag makes the viewer camera track the robot during play:

```python
# From play.py interaction loop
if args.follow_robot:
    pos = env.simulator.base_pos[robot_index].cpu().numpy() + np.array(env.cfg.viewer.pos, dtype=np.float32)
    lookat = env.simulator.base_pos[robot_index].cpu().numpy() + np.array(env.cfg.viewer.lookat, dtype=np.float32)
    env.set_viewer_camera(pos, lookat)
```

Camera offset is configured in `env_cfg.viewer`:
- `pos`: Camera position relative to robot base (e.g., `[3.0, 3.0, 2.0]`)
- `lookat`: Look-at point relative to robot base (e.g., `[0.0, 0.0, 0.0]`)

**Sources**: [legged_gym/scripts/play.py:132-136]()

### Debug Visualization

Setting `env_cfg.env.debug = True` enables additional visualizations:
- Terrain height sampling points
- Contact force vectors
- Base velocity arrows
- Joint torque indicators

**Sources**: [legged_gym/scripts/play.py:69]()

---

## Common Deployment Workflows

### Training a New Policy

```bash
# Train GO2 with Walk These Ways method
python legged_gym/scripts/train.py --task=go2_wtw --num_envs=4096 --max_iterations=5000

# Train TRON1 with explicit estimator
python legged_gym/scripts/train.py --task=tron1_pf_ee --num_envs=4096 --max_iterations=3000

# Resume training from checkpoint
python legged_gym/scripts/train.py --task=go2_wtw --resume --load_run=Dec01_12-30-45 --ckpt=2500
```

### Evaluating a Trained Policy

```bash
# Basic evaluation
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000

# With joystick control
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000 --use_joystick --joystick_type=xbox

# Following camera for better visualization
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000 --follow_robot

# Export to ONNX for deployment
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000 --export_onnx
```

### Testing Different Terrains

Modify terrain configuration in `play.py` to test specific terrain types:

```python
# Uncomment desired terrain in override_configs()
# Stairs
env_cfg.terrain.terrain_kwargs = {
    "type": "terrain_utils.pyramid_stairs_terrain",
    "step_width": 0.31, 
    "step_height": -0.1, 
    "platform_size": 3.0
}

# Slopes
env_cfg.terrain.terrain_kwargs = {
    "type": "terrain_utils.pyramid_sloped_terrain",
    "slope": -0.4, 
    "platform_size": 3.0
}

# Random obstacles
env_cfg.terrain.terrain_kwargs = {
    "type": "terrain_utils.discrete_obstacles_terrain",
    "max_height": 0.1,
    "min_size": 1.0,
    "max_size": 2.0,
    "num_rects": 20,
    "platform_size": 3.0
}
```

**Sources**: [legged_gym/scripts/play.py:37-66]()

---

## Summary

The LeggedGym-Ex training and deployment pipeline provides a complete workflow from initial policy training through real robot deployment. Key features include:

1. **Standardized training pipeline**: Task registry factory pattern ensures consistency across methods
2. **Flexible checkpointing**: Save every 500 iterations with metadata-rich filenames
3. **Multi-format export**: TorchScript for C++ deployment, ONNX for embedded systems
4. **Method-specific exporters**: Automatic selection based on network architecture
5. **Interactive evaluation**: Joystick control, camera following, debug visualization
6. **Real robot support**: Domain randomization and state estimation for sim-to-real transfer

The modular design allows researchers to train policies with complex architectures (teacher-student, explicit estimators, VAE-based) and deploy them with minimal code changes.

---

