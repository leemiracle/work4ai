<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/pymarl · page 5 Running Experiments · fetched 2026-11-13 -->

# Running Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/.gitignore](src/.gitignore)
- [src/__init__.py](src/__init__.py)
- [src/components/__init__.py](src/components/__init__.py)

</details>



This page provides a comprehensive guide to running experiments in the PyMARL framework. It covers experiment execution, configuration, saving and loading models, and viewing results. For information about configuring algorithms, see [Algorithm Configuration](#2.2), and for details about environment setup, refer to [Environment Configuration](#2.1).

## 1. Experiment Runners

PyMARL provides different types of runners to execute experiments, each serving different purposes.

```mermaid
classDiagram
    class Runner {
        +setup()
        +run()
        +_save_results()
        +log_train_stats_t()
        +log_test_stats_t()
    }
    
    class EpisodeRunner {
        +run()
        +_run_episode()
    }
    
    class ParallelRunner {
        +run()
        +_run_parallel()
    }
    
    Runner <|-- EpisodeRunner
    Runner <|-- ParallelRunner
```

### 1.1 Episode Runner

The Episode Runner executes one episode at a time, making it simpler and easier to debug. This runner is also required for saving replays in StarCraft II.

### 1.2 Parallel Runner

The Parallel Runner runs multiple environments in parallel, which can significantly speed up training but makes debugging more challenging.

Sources: README.md

## 2. Running an Experiment

### 2.1 Basic Command Structure

To run an experiment, use the main.py script with the appropriate configuration parameters:

```
python3 src/main.py --config=<algorithm> --env-config=<environment> with env_args.map_name=<map_name>
```

For example, to run QMIX on the StarCraft II 2s3z map:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

Sources: README.md:35-39

### 2.2 Running with Docker

To run experiments using the Docker container:

```
bash run.sh $GPU python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z
```

Replace `$GPU` with the ID of the GPU you want to use.

Sources: README.md:47-50

## 3. Experiment Workflow

The following diagram illustrates the experiment workflow in PyMARL:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant run_sequential as "run_sequential()"
    participant Runner as "Runner"
    participant mac as "Multi-Agent Controller"
    participant Env as "Environment"
    participant Learner as "Learner"
    participant ReplayBuffer as "ReplayBuffer"
    
    main->>run_sequential: Start experiment
    run_sequential->>Runner: Initialize
    
    loop For each episode
        Runner->>Env: Reset environment
        Env->>Runner: Initial state
        
        loop Until episode ends
            Runner->>mac: get_actions(state)
            mac->>Runner: Return actions
            Runner->>Env: Step(actions)
            Env->>Runner: Next state, rewards, done
            Runner->>ReplayBuffer: Store experience
            
            alt Training step
                Runner->>ReplayBuffer: Sample batch
                Runner->>Learner: train(batch)
                Learner->>mac: Update agent parameters
            end
        end
        
        Runner->>main: Log episode statistics
    end
```

The experiment workflow begins with the `main.py` script, which initializes the Runner. The Runner then manages the interaction between the environment, the Multi-Agent Controller (MAC), and the Learner. For each episode, the environment is reset, and then actions are taken until the episode ends. During training, experiences are stored in a replay buffer and used to update the agent parameters.

Sources: README.md

## 4. Saving and Loading Results

### 4.1 Saving Models

Models can be saved during training by setting the `save_model` parameter to `True` (default is `False`). The frequency of saving can be adjusted using the `save_model_interval` parameter.

Models are saved in the results directory under a folder called `models`. Each run creates a subdirectory containing models saved at different timesteps during training.

Example configuration:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z save_model=True save_model_interval=100000
```

Sources: README.md:58-60

### 4.2 Loading Models

To continue training from a saved model or to test a trained model, use the `checkpoint_path` parameter:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z checkpoint_path=results/models/qmix/2s3z/model_500000
```

Training will resume from the specified checkpoint.

Sources: README.md:64-64

## 5. Watching StarCraft II Replays

The `save_replay` option allows saving replay files for loaded models. When using this option:

1. Ensure you're using the episode runner: `runner=episode`
2. Specify a checkpoint path with `checkpoint_path`
3. Set `save_replay=True`

Example:

```
python3 src/main.py --config=qmix --env-config=sc2 with env_args.map_name=2s3z checkpoint_path=results/models/qmix/2s3z/model_500000 runner=episode save_replay=True
```

Replay files will be saved in the Replay directory of StarCraft II. The saved replays can be watched by double-clicking on them or using:

```
python -m pysc2.bin.play --norender --rgb_minimap_size 0 --replay NAME.SC2Replay
```

Note: Replays cannot be watched using the Linux version of StarCraft II. Use either Mac or Windows versions.

Sources: README.md:66-76

## 6. Results and Experiment Management

```mermaid
graph TD
    RunExperiment["run_experiment()"] --> ResultsDir["Results Directory"]
    ResultsDir --> ModelsDir["models/"]
    ResultsDir --> SacredInfo["sacred/"]
    ResultsDir --> Config["config.json"]
    ResultsDir --> Stats["stats.csv"]
    
    ModelsDir --> ModelCheckpoints["model_timestamp/"]
    SacredInfo --> RunRecords["run_records"]
    SacredInfo --> ConfigBackups["config_backups"]
```

All experiment results are stored in the `Results` folder. Each experiment run creates a subdirectory containing:

- Models saved during training (if enabled)
- Sacred experiment information
- Configuration files
- Statistics in CSV format

The Sacred framework is used for experiment management, tracking configurations and results.

Sources: README.md:52

## 7. Common Experiment Parameters

The following parameters can be used to customize experiment execution:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--config` | Algorithm configuration | Required |
| `--env-config` | Environment configuration | Required |
| `env_args.map_name` | Map name for StarCraft II | Required |
| `runner` | Type of runner (episode or parallel) | parallel |
| `save_model` | Whether to save models | False |
| `save_model_interval` | Interval for saving models | 100000 |
| `checkpoint_path` | Path to load a model | None |
| `save_replay` | Whether to save StarCraft II replays | False |
| `env_args.save_replay_prefix` | Prefix for replay files | map_name |
| `test_nepisode` | Number of test episodes | 20 |
| `test_interval` | Interval for running test episodes | 10000 |

Sources: README.md

## 8. Advanced Usage

### 8.1 Using Different StarCraft II Versions

The performance of algorithms can vary between different versions of StarCraft II. The results reported in the SMAC paper use SC2.4.6.2.69232, not SC2.4.10.

To use a specific version, ensure you have that version installed and correctly configured.

### 8.2 Running on Beta Maps

The previous config files used for the SMAC Beta have the suffix `_beta`. To run experiments on beta maps:

```
python3 src/main.py --config=qmix_beta --env-config=sc2_beta with env_args.map_name=2s3z
```

Sources: README.md:1-5, README.md:54

---

