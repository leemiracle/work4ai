<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 6 Evaluation and Monitoring · fetched 2026-11-13 -->

# Evaluation and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/02-configuration/configuration.md](docs/02-configuration/configuration.md)
- [docs/10-huggingface/huggingface.md](docs/10-huggingface/huggingface.md)
- [docs/11-release-notes/release-notes.md](docs/11-release-notes/release-notes.md)
- [sample_factory/algo/sampling/evaluation_sampling_api.py](sample_factory/algo/sampling/evaluation_sampling_api.py)
- [sample_factory/algo/sampling/stats.py](sample_factory/algo/sampling/stats.py)
- [sample_factory/algo/sampling/sync_sampling_api.py](sample_factory/algo/sampling/sync_sampling_api.py)
- [sample_factory/cfg/arguments.py](sample_factory/cfg/arguments.py)
- [sample_factory/cfg/cfg.py](sample_factory/cfg/cfg.py)
- [sample_factory/enjoy.py](sample_factory/enjoy.py)
- [sample_factory/eval.py](sample_factory/eval.py)
- [sample_factory/huggingface/huggingface_utils.py](sample_factory/huggingface/huggingface_utils.py)
- [sample_factory/huggingface/push_to_hub.py](sample_factory/huggingface/push_to_hub.py)
- [sample_factory/utils/gpu_utils.py](sample_factory/utils/gpu_utils.py)
- [sample_factory/utils/utils.py](sample_factory/utils/utils.py)
- [sf_examples/sampler/use_simplified_sampling_api.py](sf_examples/sampler/use_simplified_sampling_api.py)
- [tests/algo/test_learner.py](tests/algo/test_learner.py)

</details>



This page covers Sample Factory's comprehensive evaluation and monitoring capabilities, including model evaluation APIs, performance visualization, and model sharing functionality. The evaluation system enables testing trained policies, collecting performance metrics, generating videos, and sharing results through various channels.

For information about the training system that produces models to evaluate, see [Training System](#4). For details about configuration parameters, see [Configuration](#7).

## Overview

Sample Factory provides multiple pathways for evaluating trained models and monitoring their performance. The evaluation system is built around several key components that work together to provide comprehensive analysis capabilities.

```mermaid
graph TB
    subgraph "Evaluation Entry Points"
        ENJOY["enjoy.py<br/>Interactive Evaluation"]
        EVAL_PY["eval.py<br/>Batch Evaluation"] 
        CUSTOM["Custom Scripts<br/>Using APIs"]
    end
    
    subgraph "Core Evaluation APIs"
        EVAL_API["EvalSamplingAPI<br/>Asynchronous Sampling"]
        SYNC_API["SyncSamplingAPI<br/>Synchronous Sampling"]
        SAMPLING_LOOP["SamplingLoop<br/>Event-Driven Collection"]
    end
    
    subgraph "Model Loading & Execution"
        LOAD_STATE["load_state_dict()<br/>Checkpoint Loading"]
        ACTOR_CRITIC["ActorCritic<br/>Policy Execution"]
        ENV_MAKE["make_env()<br/>Environment Setup"]
    end
    
    subgraph "Output Generation"
        STATS["Statistics Collection<br/>Rewards, Episode Length"]
        VIDEO["Video Generation<br/>MP4 Recording"]
        METRICS["Performance Metrics<br/>FPS, Throughput"]
    end
    
    subgraph "Sharing & Export"
        HF_UTILS["HuggingFace Utils<br/>Model Cards, Upload"]
        CSV_EXPORT["CSV Export<br/>Detailed Results"]
        TENSORBOARD["TensorBoard<br/>Real-time Monitoring"]
    end
    
    ENJOY --> EVAL_API
    EVAL_PY --> EVAL_API
    CUSTOM --> SYNC_API
    CUSTOM --> EVAL_API
    
    EVAL_API --> SAMPLING_LOOP
    SYNC_API --> SAMPLING_LOOP
    
    SAMPLING_LOOP --> LOAD_STATE
    SAMPLING_LOOP --> ACTOR_CRITIC
    SAMPLING_LOOP --> ENV_MAKE
    
    ACTOR_CRITIC --> STATS
    ACTOR_CRITIC --> VIDEO
    SAMPLING_LOOP --> METRICS
    
    STATS --> HF_UTILS
    VIDEO --> HF_UTILS
    STATS --> CSV_EXPORT
    METRICS --> TENSORBOARD
    
    style ENJOY fill:#e1f5fe
    style EVAL_API fill:#f3e5f5
    style STATS fill:#e8f5e8
    style HF_UTILS fill:#fff3e0
```

Sources: [sample_factory/enjoy.py:1-293](), [sample_factory/eval.py:1-120](), [sample_factory/algo/sampling/evaluation_sampling_api.py:1-316]()

## Core Components

### Evaluation APIs

The evaluation system provides two primary APIs for different use cases:

**EvalSamplingAPI** - The main asynchronous evaluation interface that supports complex evaluation scenarios with full statistics collection. This API is used by both `enjoy.py` and `eval.py` for comprehensive model testing.

**SyncSamplingAPI** - A simplified synchronous interface for basic trajectory collection, primarily used in custom scripts and testing scenarios.

```mermaid
graph LR
    subgraph "EvalSamplingAPI Architecture"
        EVAL_API["EvalSamplingAPI<br/>Main Controller"]
        SAMPLING_LOOP["SamplingLoop<br/>Event Loop Manager"]
        BUFFER_MGR["BufferMgr<br/>Shared Memory"]
        PARAM_SERVERS["ParameterServer<br/>Model Weights"]
        LEARNERS["Learner<br/>Model Loading"]
    end
    
    subgraph "Sampling Components"
        SAMPLER["AbstractSampler<br/>Parallel/Serial"]
        ROLLOUT_WORKERS["Rollout Workers<br/>Environment Steps"]
        INFERENCE_WORKERS["Inference Workers<br/>Policy Forward Pass"]
    end
    
    EVAL_API --> SAMPLING_LOOP
    EVAL_API --> BUFFER_MGR
    EVAL_API --> PARAM_SERVERS
    EVAL_API --> LEARNERS
    
    SAMPLING_LOOP --> SAMPLER
    SAMPLER --> ROLLOUT_WORKERS
    SAMPLER --> INFERENCE_WORKERS
    
    BUFFER_MGR --> SAMPLER
    PARAM_SERVERS --> INFERENCE_WORKERS
```

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:234-316](), [sample_factory/algo/sampling/sync_sampling_api.py:16-66]()

### Statistics Collection

The evaluation system collects comprehensive statistics through a message-passing architecture:

| Statistic Type | Handler Function | Description |
|----------------|------------------|-------------|
| Episode Stats | `_episodic_stats_handler()` | Rewards, episode length, custom metrics |
| Timing Stats | `timing_msg_handler()` | FPS, throughput measurements |
| Sample Stats | `samples_stats_handler()` | Sample collection counts |

The statistics are aggregated in `policy_avg_stats` dictionaries, organized by policy ID for multi-policy scenarios.

Sources: [sample_factory/algo/sampling/evaluation_sampling_api.py:144-165](), [sample_factory/algo/sampling/stats.py:14-32]()

## Evaluation Workflows

### Interactive Evaluation with enjoy.py

The `enjoy()` function provides the primary interface for interactive model evaluation:

```mermaid
graph TD
    START["enjoy() Entry Point"] --> LOAD_CFG["load_from_checkpoint()<br/>Configuration Loading"]
    LOAD_CFG --> ENV_SETUP["make_env()<br/>Environment Creation"]
    ENV_SETUP --> MODEL_SETUP["create_actor_critic()<br/>Model Instantiation"]
    MODEL_SETUP --> LOAD_WEIGHTS["load_state_dict()<br/>Checkpoint Loading"]
    
    LOAD_WEIGHTS --> EVAL_LOOP["Evaluation Loop"]
    EVAL_LOOP --> POLICY_FORWARD["actor_critic()<br/>Policy Forward Pass"]
    POLICY_FORWARD --> ENV_STEP["env.step()<br/>Environment Interaction"]
    ENV_STEP --> RENDER["render_frame()<br/>Visual Output"]
    RENDER --> STATS_COLLECT["Statistics Collection"]
    
    STATS_COLLECT --> EPISODE_CHECK{"Episode Complete?"}
    EPISODE_CHECK -->|No| POLICY_FORWARD
    EPISODE_CHECK -->|Yes| EPISODE_STATS["Episode Statistics<br/>Reward, Length"]
    
    EPISODE_STATS --> MAX_CHECK{"Max Episodes<br/>Reached?"}
    MAX_CHECK -->|No| POLICY_FORWARD
    MAX_CHECK -->|Yes| VIDEO_GEN["generate_replay_video()<br/>Optional Video Creation"]
    
    VIDEO_GEN --> HF_UPLOAD["HuggingFace Upload<br/>Optional Model Sharing"]
    HF_UPLOAD --> END["Return Results"]
```

Sources: [sample_factory/enjoy.py:103-293]()

### Batch Evaluation with eval.py

The `generate_trajectories()` function provides automated batch evaluation for collecting large datasets:

```mermaid
graph LR
    subgraph "Batch Evaluation Flow"
        GEN_TRAJ["generate_trajectories()"] --> INIT_SAMPLER["EvalSamplingAPI.init()"]
        INIT_SAMPLER --> START_SAMPLING["sampler.start()"]
        START_SAMPLING --> COLLECT_LOOP["Collection Loop"]
        
        COLLECT_LOOP --> EPISODE_COUNT{"Episodes <br/> Target?"}
        EPISODE_COUNT -->|No| COLLECT_LOOP
        EPISODE_COUNT -->|Yes| STOP_SAMPLER["sampler.stop()"]
        
        STOP_SAMPLER --> PRINT_STATS["_print_eval_summaries()"]
        PRINT_STATS --> SAVE_CSV["_save_eval_results()"]
    end
    
    subgraph "Monitoring"
        FPS_STATS["_print_fps_stats()<br/>Throughput Monitoring"]
        PROGRESS["Progress Reporting<br/>Episodes/Target"]
    end
    
    COLLECT_LOOP --> FPS_STATS
    COLLECT_LOOP --> PROGRESS
```

Sources: [sample_factory/eval.py:77-120]()

## Configuration Parameters

### Evaluation-Specific Parameters

The evaluation system supports extensive configuration through command-line parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--fps` | 0 | Rendering FPS (0 = unlimited) |
| `--eval_env_frameskip` | None | Frameskip for evaluation (overrides training frameskip) |
| `--no_render` | False | Disable visual rendering |
| `--save_video` | False | Record video during evaluation |
| `--video_frames` | 1e9 | Number of frames to record |
| `--max_num_episodes` | 1e9 | Maximum episodes to evaluate |
| `--eval_deterministic` | False | Use deterministic actions (argmax) |
| `--sample_env_episodes` | 256 | Episodes for batch evaluation |

Sources: [sample_factory/cfg/cfg.py:647-721]()

### HuggingFace Integration Parameters

| Parameter | Description |
|-----------|-------------|
| `--push_to_hub` | Enable HuggingFace Hub upload |
| `--hf_repository` | Repository ID (username/repo_name) |
| `--train_script` | Module name for training script |
| `--enjoy_script` | Module name for evaluation script |

Sources: [sample_factory/cfg/cfg.py:678-708]()

## Monitoring and Visualization

### Real-time Performance Monitoring

The evaluation system provides comprehensive performance monitoring through FPS statistics and throughput measurements:

```python
# FPS calculation in _print_fps_stats()
fps = delta_sampled / delta_time
fps_frameskip = fps * cfg.env_frameskip
```

### Video Generation

The `generate_replay_video()` function creates MP4 recordings of agent performance with automatic frame scaling and format conversion:

```mermaid
graph LR
    FRAMES["Video Frames<br/>RGB Arrays"] --> RESIZE_CHECK{"Frame Size <br/> >= 180px?"}
    RESIZE_CHECK -->|No| SCALE["cv2.resize()<br/>Scale to Minimum"]
    RESIZE_CHECK -->|Yes| FORMAT["Format Conversion"]
    SCALE --> FORMAT
    
    FORMAT --> CV2_WRITER["cv2.VideoWriter<br/>Temporary MP4"]
    CV2_WRITER --> FFMPEG["ffmpeg Conversion<br/>Final MP4"]
    FFMPEG --> OUTPUT["replay.mp4<br/>Final Video"]
```

Sources: [sample_factory/huggingface/huggingface_utils.py:13-41]()

## Model Sharing

### HuggingFace Hub Integration

Sample Factory provides comprehensive HuggingFace Hub integration for sharing trained models:

**Model Card Generation** - The `generate_model_card()` function creates detailed README.md files with:
- Model training information
- Usage instructions for downloaded models
- Performance metrics and evaluation results
- Training continuation instructions

**Repository Management** - The `push_to_hf()` function handles:
- Repository creation on HuggingFace Hub
- File upload with proper metadata
- Model versioning and updates

Sources: [sample_factory/huggingface/huggingface_utils.py:43-147](), [sample_factory/huggingface/push_to_hub.py:10-61]()

---

