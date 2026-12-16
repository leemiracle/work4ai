<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl](evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/addsub.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/addsub.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/multiarith.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/multiarith.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl)
- [evals/benchmarks/math-evaluation-harness/trajectory.py](evals/benchmarks/math-evaluation-harness/trajectory.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource_utils/trajectory.py](evals/benchmarks/qwq-eval/eval/math_opensource_utils/trajectory.py)
- [evals/game/eval.py](evals/game/eval.py)
- [evals/game/run.sh](evals/game/run.sh)
- [run.sh](run.sh)
- [spiral/utils.py](spiral/utils.py)
- [train_spiral.py](train_spiral.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the SPIRAL repository, a Self-Play Reinforcement Learning framework that trains language models to develop reasoning capabilities through multi-turn, zero-sum game playing. SPIRAL eliminates the need for human supervision by having models play against continuously improving versions of themselves, creating an infinite curriculum of progressively challenging problems.

The repository contains three main systems:
- **Core Training System**: The distributed self-play RL pipeline for training models
- **Game Evaluation System**: Infrastructure for assessing strategic reasoning on competitive games  
- **Mathematical Evaluation System**: Comprehensive benchmarking on mathematical reasoning tasks

For detailed information about specific subsystems, see [SPIRAL Training System](#2), [Game Evaluation](#3.2), and [Mathematical Evaluation](#3.1).

## System Architecture

The SPIRAL system implements an actor-learner architecture for scalable self-play training, built on top of the OAT framework with TextArena game environments and comprehensive evaluation pipelines.

### High-Level System Components

```mermaid
graph TB
    subgraph "Core Training Pipeline"
        TRAIN[train_spiral.py]
        SPIRAL_ACTOR[SelfPlayActor]
        SPIRAL_LEARNER[SelfPlayLearner]
        TRAIN --> SPIRAL_ACTOR
        TRAIN --> SPIRAL_LEARNER
    end
    
    subgraph "Game Environments"
        TEXTARENA[TextArena Framework]
        KUHN[KuhnPoker-v1]
        TTT[TicTacToe-v0] 
        LIARS[LiarsDice-v1]
        NIM[Nim-v0]
        TEXTARENA --> KUHN
        TEXTARENA --> TTT
        TEXTARENA --> LIARS
        TEXTARENA --> NIM
    end
    
    subgraph "Infrastructure"
        OAT[OAT Framework]
        VLLM[vLLM Servers]
        COLLECTORS[VLLMCollector]
    end
    
    subgraph "Evaluation Systems"
        GAME_EVAL[evals/game/eval.py]
        MATH_EVAL[math-evaluation-harness]
        SIMPLE_EVALS[simple-evals]
        QWQ_EVAL[qwq-eval]
    end
    
    TRAIN --> OAT
    SPIRAL_ACTOR --> TEXTARENA
    SPIRAL_ACTOR --> VLLM
    SPIRAL_LEARNER --> VLLM
    GAME_EVAL --> COLLECTORS
    MATH_EVAL --> VLLM
    COLLECTORS --> VLLM
    
    SPIRAL_LEARNER --> GAME_EVAL
    SPIRAL_LEARNER --> MATH_EVAL
```

**Sources:** [train_spiral.py:1-1000](), [evals/game/eval.py:1-197](), [README.md:37-42]()

### Training Pipeline Flow

```mermaid
graph LR
    subgraph "Initialization"
        RUN_SH[run.sh]
        TRAIN_SPIRAL[train_spiral.py]
        RUN_SH --> TRAIN_SPIRAL
    end
    
    subgraph "Distributed Training"
        OAT_PROGRAM[get_program]
        SELF_PLAY_ARGS[SelfPlayArgs]
        ACTOR_CLS[SelfPlayActor]
        LEARNER_CLS[SelfPlayLearner]
        
        OAT_PROGRAM --> ACTOR_CLS
        OAT_PROGRAM --> LEARNER_CLS
        SELF_PLAY_ARGS --> OAT_PROGRAM
    end
    
    subgraph "Game Execution"
        PLAY_GAME[play_game_vectorized]
        MAKE_VEC_ENV[make_vec_env]
        AGENT_ACT[agent_act]
        EXTRACT_ACTION[extract_action]
        
        PLAY_GAME --> MAKE_VEC_ENV
        PLAY_GAME --> AGENT_ACT
        AGENT_ACT --> EXTRACT_ACTION
    end
    
    subgraph "Learning Updates"
        PREPARE_TRAJ[prepare_trajectories]
        SELFPLAY_COLLECTOR[SelfPlayCollector]
        PPO_UPDATE[PPO Updates]
        
        PREPARE_TRAJ --> SELFPLAY_COLLECTOR
        SELFPLAY_COLLECTOR --> PPO_UPDATE
    end
    
    TRAIN_SPIRAL --> OAT_PROGRAM
    ACTOR_CLS --> PLAY_GAME
    PLAY_GAME --> PREPARE_TRAJ
    LEARNER_CLS --> SELFPLAY_COLLECTOR
```

**Sources:** [train_spiral.py:958-977](), [train_spiral.py:117-216](), [train_spiral.py:730-951]()

## Core Training Components

The training system centers around the `SelfPlayActor` and `SelfPlayLearner` classes, which extend OAT's PPO components for self-play scenarios.

### Key Training Classes

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `SelfPlayArgs` | [train_spiral.py:62-111]() | Configuration dataclass extending PPOArgs |
| `SelfPlayActor` | [train_spiral.py:117-723]() | Generates self-play experiences via game playing |
| `SelfPlayLearner` | [train_spiral.py:730-951]() | Processes trajectories and performs policy updates |
| `GameState` | [spiral/utils.py:35-81]() | Maintains game history and trajectory data |

### Actor Operations

The `SelfPlayActor` orchestrates game playing through several key methods:

```mermaid
graph TD
    STEP[step]
    PLAY_GAME[play_game_vectorized]
    AGENT_ACT[agent_act]
    FIXED_OPP[fixed_opponent_act]
    EXTRACT_ACTION[extract_action]
    PREPARE_TRAJ[prepare_trajectories]
    
    STEP --> PLAY_GAME
    PLAY_GAME --> AGENT_ACT
    PLAY_GAME --> FIXED_OPP
    AGENT_ACT --> EXTRACT_ACTION
    PLAY_GAME --> PREPARE_TRAJ
    
    subgraph "Game Loop"
        GET_OBS[get_observation]
        ENV_STEP[env.step]
        ADD_TRAJ[add_trajectory_data]
        
        GET_OBS --> AGENT_ACT
        AGENT_ACT --> ENV_STEP
        ENV_STEP --> ADD_TRAJ
    end
    
    PLAY_GAME --> GET_OBS
```

**Sources:** [train_spiral.py:163-216](), [train_spiral.py:217-378](), [train_spiral.py:409-460]()

## Evaluation Infrastructure

The evaluation system encompasses both game-based strategic reasoning assessment and mathematical reasoning benchmarking.

### Game Evaluation Pipeline

```mermaid
graph TB
    subgraph "Game Evaluation Entry Points"
        RUN_SCRIPT[evals/game/run.sh]
        EVAL_PY[evals/game/eval.py]
        RUN_SCRIPT --> EVAL_PY
    end
    
    subgraph "Data Collection"
        COLLECT_DATA[collect_data]
        VLLM_COLLECTOR[VLLMCollector]
        CSV_MANAGER[CSVManagerData]
        
        COLLECT_DATA --> VLLM_COLLECTOR
        VLLM_COLLECTOR --> CSV_MANAGER
    end
    
    subgraph "Analysis & Logging"
        ANALYZE_DATA[analyze_data]
        WANDB_SUMMARY[wandb_summary.analyze]
        WANDB_LOGGING[Weights & Biases]
        
        ANALYZE_DATA --> WANDB_SUMMARY
        WANDB_SUMMARY --> WANDB_LOGGING
    end
    
    EVAL_PY --> COLLECT_DATA
    EVAL_PY --> ANALYZE_DATA
```

**Sources:** [evals/game/eval.py:122-170](), [evals/game/eval.py:171-191](), [evals/game/run.sh:110-124]()

### Mathematical Evaluation System

The mathematical evaluation infrastructure processes various datasets and provides comprehensive answer parsing and grading.

```mermaid
graph LR
    subgraph "Math Datasets"
        GSM8K[gsm8k/test.jsonl]
        ASDIV[asdiv/test.jsonl]
        MAWPS_MULTI[mawps/multiarith.jsonl]
        MAWPS_SINGLE[mawps/singleeq.jsonl]
        MAWPS_ADD[mawps/addsub.jsonl]
    end
    
    subgraph "Processing Pipeline"
        TRAJECTORY[trajectory.py]
        EXTRACT_PROGRAM[extract_program]
        EXTRACT_OUTPUT[extract_program_output]
        TEXT_TO_TRAJ[text_to_trajectory]
        
        TRAJECTORY --> EXTRACT_PROGRAM
        TRAJECTORY --> EXTRACT_OUTPUT
        TRAJECTORY --> TEXT_TO_TRAJ
    end
    
    subgraph "QwQ Evaluation"
        QWQ_TRAJ[qwq-eval/trajectory.py]
        QWQ_UTILS[math_opensource_utils]
        
        QWQ_TRAJ --> QWQ_UTILS
    end
    
    GSM8K --> TRAJECTORY
    ASDIV --> TRAJECTORY
    MAWPS_MULTI --> TRAJECTORY
    MAWPS_SINGLE --> TRAJECTORY
    MAWPS_ADD --> TRAJECTORY
```

**Sources:** [evals/benchmarks/math-evaluation-harness/trajectory.py:1-215](), [evals/benchmarks/qwq-eval/eval/math_opensource_utils/trajectory.py:1-218]()

## Supporting Infrastructure

### Template System and Action Processing

The system uses a template factory for prompt formatting and sophisticated action extraction:

```mermaid
graph TD
    TEMPLATE_FACTORY[TEMPLATE_FACTORY]
    EXTRACT_BOXED[extract_boxed_answer]
    EXTRACT_ACTION[extract_action]
    VALID_ACTION_PARSER[get_valid_action_parser]
    
    subgraph "Prompt Templates"
        QWEN3[qwen3]
        R1[r1]
        DEEPSEEK[deepseek_r1_distill_qwen]
    end
    
    subgraph "Action Validation"
        ACTION_SPACE[action_space]
        INVALID_ACTION[INVALID_ACTION]
    end
    
    TEMPLATE_FACTORY --> QWEN3
    TEMPLATE_FACTORY --> R1
    TEMPLATE_FACTORY --> DEEPSEEK
    
    EXTRACT_ACTION --> EXTRACT_BOXED
    EXTRACT_ACTION --> VALID_ACTION_PARSER
    VALID_ACTION_PARSER --> ACTION_SPACE
    EXTRACT_ACTION --> INVALID_ACTION
```

**Sources:** [train_spiral.py:556-651](), [spiral/utils.py:131-137](), [train_spiral.py:54]()

### Environment and Agent Integration

```mermaid
graph TB
    subgraph "Environment Creation"
        MAKE_ENV[make_env]
        MAKE_VEC_ENV[make_vec_env]
        LLM_OBS_WRAPPER[use_llm_obs_wrapper]
    end
    
    subgraph "Agent Types"
        RANDOM_AGENT[RandomAgent]
        OPENROUTER_AGENT[OpenRouterAgent]
        ONLINE_MODEL[online_model_player]
    end
    
    subgraph "Game State Management"
        GAME_STATE[GameState]
        ADD_INTERACTION[add_interaction]
        ADD_TRAJECTORY[add_trajectory_data]
        GET_PLAYER_TRAJ[get_player_trajectories]
    end
    
    MAKE_VEC_ENV --> LLM_OBS_WRAPPER
    RANDOM_AGENT --> GAME_STATE
    OPENROUTER_AGENT --> GAME_STATE
    ONLINE_MODEL --> GAME_STATE
    
    GAME_STATE --> ADD_INTERACTION
    GAME_STATE --> ADD_TRAJECTORY
    GAME_STATE --> GET_PLAYER_TRAJ
```

**Sources:** [train_spiral.py:223-241](), [train_spiral.py:380-407](), [spiral/utils.py:35-81]()

This overview establishes the foundational understanding of SPIRAL's architecture and main components. For detailed information about specific subsystems, refer to the dedicated sections: [SPIRAL Training System](#2) for core training components, [Game Evaluation](#3.2) for strategic reasoning assessment, and [Mathematical Evaluation](#3.1) for mathematical reasoning benchmarking.

---

