<!-- source: DeepWiki mcp.deepwiki.com · repo rail-berkeley/rlkit · page 7 Experiment Management · fetched 2026-11-13 -->

# Experiment Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simplegym/sac.py](examples/simplegym/sac.py)
- [examples/simplegym/sac_hc.py](examples/simplegym/sac_hc.py)
- [rlkit/launchers/launcher_util.py](rlkit/launchers/launcher_util.py)
- [rlkit/samplers/util.py](rlkit/samplers/util.py)
- [rlkit/torch/skewfit/video_gen.py](rlkit/torch/skewfit/video_gen.py)
- [rlkit/util/video.py](rlkit/util/video.py)
- [scripts/run_goal_conditioned_policy.py](scripts/run_goal_conditioned_policy.py)
- [scripts/run_policy.py](scripts/run_policy.py)
- [tests/regression/simplegym/test_sac.py](tests/regression/simplegym/test_sac.py)
- [tests/regression/simplegym/test_sac_progress.csv](tests/regression/simplegym/test_sac_progress.csv)

</details>



This page documents RLKit's experiment management system, which provides tools for configuring, launching, running, logging, and analyzing reinforcement learning experiments across various compute platforms. This system handles the entire lifecycle of experiments, from initial parameter configuration to the visualization of trained policies.

For information about creating different reinforcement learning algorithms, see [Algorithm Implementations](#3), and for details about data collection, see [Data Collection and Management](#4).

## 1. Experiment Workflow

RLKit's experiment management system follows a consistent workflow that begins with experiment configuration and ends with analysis of results. This section outlines the key components and steps in the experiment workflow.

### Experiment Workflow Diagram

```mermaid
flowchart TD
    subgraph "Experiment Configuration"
        variant["Experiment Variant"]
        config["Configure Parameters"]
        config --> variant
    end
    
    subgraph "Experiment Launching"
        launcher["run_experiment()"]
        variant --> launcher
        mode["Select Execution Mode\n(local/ec2/slurm/etc)"]
        mode --> launcher
        launcher --> experiment["experiment_function(variant)"]
    end
    
    subgraph "Experiment Execution"
        experiment --> init["Initialize\nEnvironments, Networks, etc."]
        init --> algorithm["Create Algorithm Instance"]
        algorithm --> train["algorithm.train()"]
    end
    
    subgraph "Logging & Output"
        train --> logger["Logger"]
        logger --> metrics["Performance Metrics"]
        logger --> models["Saved Models"]
        logger --> snapshots["Experiment Snapshots"]
    end
    
    subgraph "Analysis & Visualization"
        models --> run_policy["Run Trained Policy"]
        run_policy --> video["Generate Videos"]
    end
```

Sources: [rlkit/launchers/launcher_util.py:90-177](), [rlkit/launchers/launcher_util.py:436-516](), [examples/simplegym/sac.py:17-96]()

## 2. Experiment Configuration

Experiments in RLKit are configured through Python dictionaries called "variants" that specify all the parameters needed for an experiment. These variants are passed to experiment functions that set up and run the experiment.

### Key Configuration Parameters

```mermaid
classDiagram
    class "ExperimentVariant" {
        +algorithm: String
        +version: String
        +exp_prefix: String
        +seed: Integer
        +env_name: String
        +layer_size: Integer
        +replay_buffer_size: Integer
        +algorithm_kwargs: Dict
        +trainer_kwargs: Dict
    }
    
    class "algorithm_kwargs" {
        +num_epochs: Integer
        +num_eval_steps_per_epoch: Integer
        +num_trains_per_train_loop: Integer
        +num_expl_steps_per_train_loop: Integer
        +min_num_steps_before_training: Integer
        +max_path_length: Integer
        +batch_size: Integer
    }
    
    class "trainer_kwargs" {
        +discount: Float
        +soft_target_tau: Float
        +target_update_period: Integer
        +policy_lr: Float
        +qf_lr: Float
        +reward_scale: Float
        +use_automatic_entropy_tuning: Boolean
    }
    
    "ExperimentVariant" -- "algorithm_kwargs"
    "ExperimentVariant" -- "trainer_kwargs"
```

Sources: [examples/simplegym/sac.py:98-123](), [examples/simplegym/sac_hc.py:98-123]()

### Example Configuration

Below is an example configuration for a SAC experiment on the Pendulum environment:

```python
variant = dict(
    algorithm="SAC",
    version="normal",
    layer_size=256,
    replay_buffer_size=int(1E6),
    algorithm_kwargs=dict(
        num_epochs=21,
        num_eval_steps_per_epoch=1000,
        num_trains_per_train_loop=1000,
        num_expl_steps_per_train_loop=1000,
        min_num_steps_before_training=1000,
        max_path_length=1000,
        batch_size=256,
    ),
    trainer_kwargs=dict(
        discount=0.99,
        soft_target_tau=5e-3,
        target_update_period=1,
        policy_lr=3E-4,
        qf_lr=3E-4,
        reward_scale=1,
        use_automatic_entropy_tuning=True,
    ),
    env_name="Pendulum-v0",
    seed=random.randint(0, 100000),
)
```

Sources: [examples/simplegym/sac.py:98-123]()

## 3. Launching Experiments

RLKit provides a flexible system for launching experiments on various compute platforms through the `run_experiment()` function.

### Execution Modes

```mermaid
flowchart TD
    run_experiment["run_experiment()"]
    
    subgraph "Local Execution"
        local["mode='local'"]
        here_no_doodad["mode='here_no_doodad'"]
        local_docker["mode='local_docker'"]
        local_singularity["mode='local_singularity'"]
    end
    
    subgraph "Remote Execution"
        ec2["mode='ec2'"]
        gcp["mode='gcp'"]
        ssh["mode='ssh'"]
        slurm["mode='slurm_singularity' or 'sss'"]
    end
    
    run_experiment --> Local Execution
    run_experiment --> Remote Execution
    
    local --> doodad_local["doodad.mode.Local"]
    here_no_doodad --> run_experiment_here["run_experiment_here()"]
    local_docker --> doodad_docker["doodad.mode.LocalDocker"]
    local_singularity --> doodad_singularity["doodad.mode.LocalSingularity"]
    
    ec2 --> doodad_ec2["doodad.mode.EC2AutoconfigDocker"]
    gcp --> doodad_gcp["doodad.mode.GCPDocker"]
    ssh --> doodad_ssh["doodad.mode.SSHDocker"]
    slurm --> doodad_slurm["doodad.mode.SlurmSingularity or ScriptSlurmSingularity"]
```

Sources: [rlkit/launchers/launcher_util.py:436-840]()

### Basic Experiment Launch

To launch an experiment:

```python
from rlkit.launchers.launcher_util import run_experiment

def experiment(variant):
    # Set up environment, networks, algorithm, etc.
    # ...
    algorithm.train()

run_experiment(
    experiment,
    variant=variant,
    exp_prefix='sac-pendulum',
    mode="here_no_doodad",
    unpack_variant=True,
)
```

Sources: [examples/simplegym/sac.py:126-133]()

### Remote Execution Options

When launching experiments on remote platforms, RLKit provides additional options:

| Platform | Mode | Description | Additional Parameters |
|----------|------|-------------|----------------------|
| EC2 | `'ec2'` | Amazon EC2 | `instance_type`, `spot_price`, `region` |
| GCP | `'gcp'` | Google Cloud Platform | `gcp_kwargs` |
| SSH | `'ssh'` | Remote SSH host | `ssh_host` |
| SLURM | `'slurm_singularity'` or `'sss'` | SLURM cluster | `time_in_mins` |

Sources: [rlkit/launchers/launcher_util.py:636-767]()

## 4. Logging and Output Management

RLKit uses a structured logging system that saves experiment results, model snapshots, and performance metrics. The logging system creates organized directories for each experiment.

### Log Directory Structure

```mermaid
flowchart TD
    base_log_dir["base_log_dir/"]
    exp_prefix["exp_prefix/"]
    exp_name["YYYY_MM_DD_HH_MM_SS_XXXX--s-SEED/"]
    
    base_log_dir --> exp_prefix
    exp_prefix --> exp_name
    
    exp_name --> debug["debug.log\n(Text Log)"]
    exp_name --> progress["progress.csv\n(Tabular Data)"]
    exp_name --> variant["variant.json\n(Experiment Config)"]
    exp_name --> git_info["git_infos.txt\n(Git Info)"]
    exp_name --> experiment["experiment.pkl\n(Experiment Data)"]
    exp_name --> snapshots["itr_X.pkl\n(Algorithm Snapshots)"]
```

Sources: [rlkit/launchers/launcher_util.py:192-220](), [rlkit/launchers/launcher_util.py:223-314]()

### Key Log Files

| File | Description |
|------|-------------|
| `debug.log` | Text logs of the experiment |
| `progress.csv` | Tabular data with performance metrics |
| `variant.json` | Experiment configuration parameters |
| `git_infos.txt` | Git information for reproducibility |
| `experiment.pkl` | Pickled experiment data |
| `itr_X.pkl` | Algorithm snapshots at various iterations |

Sources: [rlkit/launchers/launcher_util.py:223-314]()

## 5. Experiment Tracking

RLKit includes several mechanisms to track and reproduce experiments.

### Git Integration

The experiment management system automatically records git information, including:
- Repository directory
- Code differences (uncommitted changes)
- Commit hash
- Branch name

This information enables exact reproduction of experiments by ensuring the code state is tracked.

```python
git_infos = get_git_infos(conf.CODE_DIRS_TO_MOUNT)
```

Sources: [rlkit/launchers/launcher_util.py:34-57](), [rlkit/launchers/launcher_util.py:261-310]()

### Experiment Reproducibility

To ensure reproducibility, RLKit tracks:

1. Random seeds for all random number generators
2. Full experiment configuration
3. Environment versions
4. Code state through git tracking

A key function for this is `set_seed()`, which sets seeds for Python's random, NumPy, and PyTorch:

```python
def set_seed(seed):
    seed = int(seed)
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
```

Sources: [rlkit/launchers/launcher_util.py:347-357]()

## 6. Visualization and Analysis

RLKit provides tools for visualizing and analyzing trained policies.

### Running Trained Policies

The repository contains scripts for running trained policies:

1. `run_policy.py`: For standard policies
2. `run_goal_conditioned_policy.py`: For goal-conditioned policies

These scripts load a trained policy from a snapshot file and run it in the environment:

```python
# Example from run_policy.py
data = torch.load(args.file)
policy = data['evaluation/policy']
env = data['evaluation/env']
```

Sources: [scripts/run_policy.py:1-40](), [scripts/run_goal_conditioned_policy.py:1-57]()

### Video Generation

RLKit includes utilities for generating videos of trained policies using the `dump_video()` function:

```mermaid
flowchart TD
    dump_video["dump_video()"]
    dump_video --> collect["Collect Rollouts"]
    collect --> render["Render Observations"]
    render --> frames["Generate Frames"]
    frames --> video["Save Video File"]
    
    subgraph "Video Options"
        rows["rows"]
        columns["columns"]
        horizon["horizon"]
        pad_length["pad_length"]
        pad_color["pad_color"]
    end
    
    Video Options --> dump_video
```

Sources: [rlkit/util/video.py:12-96](), [rlkit/torch/skewfit/video_gen.py:36-116]()

### Performance Analysis

Experiment results are saved in `progress.csv`, which can be analyzed using standard data analysis tools. This file contains performance metrics tracked during training:

```
epoch,eval/Average Returns,eval/Returns Mean,expl/Average Returns,...
0,-1399.65,-1399.65,-1460.17,...
1,-1426.61,-1426.61,-1105.45,...
```

Sources: [tests/regression/simplegym/test_sac_progress.csv:1-4]()

## 7. Execution Environments

RLKit supports various execution environments through the doodad library, which provides a unified interface for running experiments on different platforms.

### Container Support

```mermaid
flowchart LR
    subgraph "Container Support"
        docker["Docker"]
        singularity["Singularity"]
    end
    
    subgraph "Configuration"
        docker_image["docker_image"]
        singularity_image["singularity_image"]
        use_gpu["use_gpu"]
    end
    
    Configuration --> Container Support
    Container Support --> modes["Execution Modes"]
```

Sources: [rlkit/launchers/launcher_util.py:634-653]()

### Mount System

The doodad library used by RLKit provides a mount system that maps local directories to directories in containers or remote machines:

```python
# Code mounts for code directories
CODE_MOUNTS = [
    mount.MountLocal(local_dir=REPO_DIR, pythonpath=True),
]

# Non-code mounts for data directories
NON_CODE_MOUNTS = []

# Output mount for storing results
output_mount = mount.MountLocal(
    local_dir=base_log_dir,
    mount_point=None,
    output=True,
)
```

Sources: [rlkit/launchers/launcher_util.py:410-419](), [rlkit/launchers/launcher_util.py:843-917]()

## Conclusion

RLKit's experiment management system provides a comprehensive framework for configuring, launching, tracking, and analyzing reinforcement learning experiments. By standardizing these processes, it enables reproducible research across various compute platforms while maintaining flexibility for different algorithm requirements.

The system integrates with other components of RLKit, such as the algorithm implementations, data collection, and environment interfaces, to provide a complete reinforcement learning research pipeline.

---

