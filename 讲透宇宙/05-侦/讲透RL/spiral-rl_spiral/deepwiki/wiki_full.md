# Page: Overview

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

# Page: SPIRAL Training System

# SPIRAL Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/trajectory.py](evals/benchmarks/math-evaluation-harness/trajectory.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource_utils/trajectory.py](evals/benchmarks/qwq-eval/eval/math_opensource_utils/trajectory.py)
- [spiral/utils.py](spiral/utils.py)
- [train_spiral.py](train_spiral.py)

</details>



## Purpose and Scope

The SPIRAL Training System implements a distributed self-play reinforcement learning framework that trains language models to play strategic games and solve mathematical reasoning problems. The system uses Proximal Policy Optimization (PPO) to train models through self-play interactions in game environments, with comprehensive evaluation across both game-playing and mathematical reasoning tasks.

This document covers the core training pipeline, actor-learner architecture, and evaluation framework. For information about game environments, see [Game Environments](#2.2). For mathematical evaluation systems, see [Mathematical Evaluation](#3.1).

## System Architecture

The SPIRAL Training System is built on a distributed actor-learner architecture using the OAT framework for orchestration and TextArena for game environments. The system consists of two main components that work together to generate self-play experiences and update model policies.

### Core Training Architecture

```mermaid
graph TB
    subgraph "OAT_Framework" ["OAT Framework"]
        PROGRAM[get_program] --> LAUNCH[lp.launch]
        LAUNCH --> DIST_TRAIN["Distributed Training"]
    end
    
    subgraph "Training_Components" ["Training Components"]
        ARGS[SelfPlayArgs] --> ACTOR[SelfPlayActor]
        ARGS --> LEARNER[SelfPlayLearner]
        ACTOR --> COLLECTOR[SelfPlayCollector]
        COLLECTOR --> LEARNER
    end
    
    subgraph "Game_Infrastructure" ["Game Infrastructure"]
        TEXTARENA[TextArena] --> ENVS[Game Environments]
        ENVS --> KUHN[KuhnPoker-v1]
        ENVS --> TTT[TicTacToe-v0]
        VLLM[vLLM Engine] --> ACTOR
    end
    
    subgraph "Evaluation_Systems" ["Evaluation Systems"]
        GAME_EVAL[Game Evaluation] --> LEARNER
        MATH_EVAL[Math Evaluation] --> LEARNER
        ORACLE[MATHOracle] --> ACTOR
    end
    
    DIST_TRAIN --> ACTOR
    DIST_TRAIN --> LEARNER
    ACTOR --> ENVS
    LEARNER --> GAME_EVAL
    LEARNER --> MATH_EVAL
    
    style ACTOR fill:#e1f5fe
    style LEARNER fill:#f3e5f5
    style ARGS fill:#fff3e0
```

Sources: [train_spiral.py:958-976](), [train_spiral.py:33-49]()

### Actor-Learner Communication Flow

```mermaid
graph LR
    subgraph "SelfPlayActor" ["SelfPlayActor"]
        STEP[step] --> PLAY_GAME[play_game_vectorized]
        PLAY_GAME --> AGENT_ACT[agent_act]
        AGENT_ACT --> PREP_TRAJ[prepare_trajectories]
        PREP_TRAJ --> SERIALIZE[serialize_ipc]
    end
    
    subgraph "Game_Loop" ["Game Loop"]
        VEC_ENVS[vec_envs] --> GET_OBS[get_observation]
        GET_OBS --> VLLM_GEN[vLLM Generate]
        VLLM_GEN --> EXTRACT[extract_action]
        EXTRACT --> ENV_STEP[env.step]
        ENV_STEP --> GAME_STATE[GameState]
    end
    
    subgraph "SelfPlayLearner" ["SelfPlayLearner"]
        COLLECT[SelfPlayCollector] --> FEEDBACK[process_feedback_data]
        FEEDBACK --> PPO_UPDATE[PPO Update]
        PPO_UPDATE --> MODEL_UPDATE[Model Update]
    end
    
    SERIALIZE --> COLLECT
    PLAY_GAME --> VEC_ENVS
    GAME_STATE --> PREP_TRAJ
    MODEL_UPDATE --> VLLM_GEN
    
    style STEP fill:#e8f5e8
    style COLLECT fill:#fff2e8
    style PPO_UPDATE fill:#f0e8ff
```

Sources: [train_spiral.py:163-215](), [train_spiral.py:217-378](), [train_spiral.py:730-753]()

## Core Components

### SelfPlayActor Class

The `SelfPlayActor` class extends OAT's `PPOActor` to handle self-play game interactions. It manages the game-playing loop, model inference, and trajectory collection.

| Method | Purpose | Key Functionality |
|--------|---------|------------------|
| `init()` | Initialize actor | Set up vLLM sampling params, game state paths, role baselines |
| `step()` | Main collection loop | Generate trajectory data through self-play games |
| `play_game_vectorized()` | Play multiple games | Create vectorized environments, run game loops |
| `agent_act()` | Generate actions | Use vLLM to generate actions from observations |
| `prepare_trajectories()` | Process game data | Convert game states to PPO trajectory format |
| `extract_action()` | Parse model outputs | Extract valid actions from generated text |

The actor supports both self-play and fixed opponent modes, with configurable opponent types including random agents and external LLM agents via OpenRouter.

Sources: [train_spiral.py:117-651]()

### SelfPlayLearner Class

The `SelfPlayLearner` class extends OAT's `PPOLearner` to handle self-play training and comprehensive evaluation across games and mathematical reasoning tasks.

| Method | Purpose | Key Functionality |
|--------|---------|------------------|
| `_init()` | Initialize learner | Set up self-play collector, masked aggregator |
| `prepare_data()` | Data preparation | Create dummy datasets for self-play training |
| `process_feedback_data()` | Handle trajectories | Add collected trajectories to PPO buffer |
| `evaluate()` | Comprehensive evaluation | Run game evaluation and math reasoning tests |
| `compute_monte_carlo_advantages()` | Advantage computation | Calculate rewards for policy updates |

The learner orchestrates distributed evaluation across multiple game environments and mathematical reasoning benchmarks.

Sources: [train_spiral.py:730-951]()

## Training Pipeline

### Training Configuration

The training system uses the `SelfPlayArgs` dataclass to configure all aspects of the training pipeline:

```mermaid
graph TB
    subgraph "Environment_Config" ["Environment Configuration"]
        ENV_ID[env_id] --> GAMES["KuhnPoker-v1<br/>TicTacToe-v0"]
        NUM_ENVS[num_envs] --> PARALLEL[Parallel Games]
        LLM_OBS[use_llm_obs_wrapper] --> OBS_FORMAT[Observation Format]
    end
    
    subgraph "Opponent_Config" ["Opponent Configuration"]
        FIXED_OPP[fixed_opponent] --> RANDOM[Random Agent]
        FIXED_OPP --> GEMINI[Gemini Models]
        FIXED_OPP --> SELF_PLAY[Self-Play Mode]
    end
    
    subgraph "Training_Config" ["Training Configuration"]
        REWARD_SCALE[reward_scaling] --> GAMMA[Discount Factor]
        ROLE_BASELINE[use_role_baseline] --> EMA[EMA Tracking]
        FILTER_ZERO[filter_zero_adv] --> GRAD_NOISE[Gradient Noise]
    end
    
    subgraph "Evaluation_Config" ["Evaluation Configuration"]
        EVAL_GAMES[eval_games] --> EVAL_ENVS[eval_env_ids]
        EVAL_OPPONENTS[eval_opponent_names] --> EVAL_TEMPLATE[eval_prompt_template]
        EVAL_DATA[eval_data] --> MATH_BENCHMARKS[Math Datasets]
    end
```

Sources: [train_spiral.py:62-110]()

### Game Trajectory Processing

The system processes game interactions through a structured trajectory pipeline:

```mermaid
graph TD
    subgraph "Game_Interaction" ["Game Interaction"]
        OBSERVATION[Player Observation] --> TEMPLATE[Prompt Template]
        TEMPLATE --> VLLM_CALL[vLLM Generation]
        VLLM_CALL --> RAW_OUTPUT[Raw Text Output]
        RAW_OUTPUT --> EXTRACT_ACTION[extract_action]
    end
    
    subgraph "Action_Processing" ["Action Processing"]
        EXTRACT_ACTION --> PARSE_TEMPLATE[Template Parsing]
        PARSE_TEMPLATE --> BOXED_EXTRACT[Boxed Answer Extraction]
        BOXED_EXTRACT --> ACTION_VALID[Action Validation]
        ACTION_VALID --> FINAL_ACTION[Final Action]
    end
    
    subgraph "Trajectory_Creation" ["Trajectory Creation"]
        FINAL_ACTION --> GAME_STATE[GameState.add_trajectory_data]
        GAME_STATE --> REWARD_CALC[Reward Calculation]
        REWARD_CALC --> ROLE_BASELINE[Role Baseline Subtraction]
        ROLE_BASELINE --> TOKEN_REWARDS[Token-level Rewards]
        TOKEN_REWARDS --> TRAJECTORY_DATA[TrajectoryData]
    end
    
    style EXTRACT_ACTION fill:#e8f5e8
    style GAME_STATE fill:#f0e8ff
    style TRAJECTORY_DATA fill:#fff2e8
```

Sources: [train_spiral.py:409-460](), [train_spiral.py:462-545](), [train_spiral.py:547-651]()

### Reward and Baseline System

The training system implements a sophisticated reward shaping mechanism:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Role Baseline** | Reduce variance | EMA tracking per player role |
| **Reward Scaling** | Normalize rewards | Configurable scaling factor |
| **Discount Factor** | Temporal weighting | Gamma parameter for future rewards |
| **Token-level Rewards** | Dense rewards | Distribute turn rewards to tokens |
| **Zero Advantage Filtering** | Noise reduction | Skip zero-gradient trajectories |

The role baseline uses exponential moving averages to track expected rewards for each player position, reducing variance in policy gradients.

Sources: [train_spiral.py:485-491](), [train_spiral.py:547-554]()

## Evaluation Framework

### Multi-Domain Evaluation

The system performs comprehensive evaluation across two primary domains:

```mermaid
graph TB
    subgraph "Game_Evaluation" ["Game Evaluation"]
        GAME_ENVS[Game Environments] --> OPPONENTS[Opponent Types]
        OPPONENTS --> RANDOM_OPP[Random Agents]
        OPPONENTS --> LLM_OPP[LLM Agents]
        GAME_ENVS --> METRICS[Game Metrics]
        METRICS --> WIN_RATE[Win Rate]
        METRICS --> TURN_COUNT[Turn Count]
        METRICS --> INVALID_MOVES[Invalid Moves]
    end
    
    subgraph "Math_Evaluation" ["Math Evaluation"]
        MATH_DATASETS[Math Datasets] --> ORACLE[MATHOracle]
        ORACLE --> EVAL_TEMPLATE[Evaluation Template]
        EVAL_TEMPLATE --> ANSWER_EXTRACT[Answer Extraction]
        ANSWER_EXTRACT --> SCORING[Accuracy Scoring]
        SCORING --> BENCHMARKS[Benchmark Results]
    end
    
    subgraph "Distributed_Execution" ["Distributed Execution"]
        RANK_0[Rank 0 Coordination] --> WORK_DIST[Work Distribution]
        WORK_DIST --> ACTORS[Actor Processes]
        ACTORS --> RESULT_COLLECT[Result Collection]
        RESULT_COLLECT --> METRIC_AGG[Metric Aggregation]
    end
    
    GAME_EVALUATION --> DISTRIBUTED_EXECUTION
    MATH_EVALUATION --> DISTRIBUTED_EXECUTION
    
    style ORACLE fill:#e1f5fe
    style METRIC_AGG fill:#f3e5f5
```

Sources: [train_spiral.py:824-951](), [train_spiral.py:652-722]()

### Evaluation Metrics and Aggregation

The `EvaluationMetrics` class handles distributed metric collection and aggregation:

| Metric Type | Components | Purpose |
|-------------|------------|---------|
| **Game Metrics** | Win rate, draw rate, invalid moves | Strategic reasoning assessment |
| **Math Metrics** | Accuracy, response length, execution time | Mathematical reasoning evaluation |
| **System Metrics** | Evaluation time, game count, trajectory count | Performance monitoring |

The evaluation system distributes work across multiple actor processes and aggregates results using distributed synchronization primitives.

Sources: [train_spiral.py:842-894](), [train_spiral.py:904-950]()

## Integration with Supporting Systems

### Template and Prompt Processing

The system uses a template factory system for consistent prompt formatting:

```mermaid
graph LR
    subgraph "Template_System" ["Template System"]
        TEMPLATE_FACTORY[TEMPLATE_FACTORY] --> QWEN3[qwen3]
        TEMPLATE_FACTORY --> R1[r1]
        TEMPLATE_FACTORY --> DEEPSEEK[deepseek_r1_distill_qwen]
    end
    
    subgraph "Action_Extraction" ["Action Extraction"]
        RAW_TEXT[Raw Model Output] --> TEMPLATE_PARSE[Template-specific Parsing]
        TEMPLATE_PARSE --> BOXED_EXTRACT[extract_boxed_answer]
        BOXED_EXTRACT --> ACTION_VALID[Action Validation]
        ACTION_VALID --> FINAL_ACTION[Final Action]
    end
    
    subgraph "Utilities" ["Utilities"]
        GAME_STATE[GameState] --> HISTORY[Game History]
        EMA[EMA] --> BASELINE[Role Baseline]
        INVALID_ACTION[INVALID_ACTION] --> ERROR_HANDLING[Error Handling]
    end
    
    TEMPLATE_FACTORY --> TEMPLATE_PARSE
    GAME_STATE --> RAW_TEXT
    EMA --> TEMPLATE_PARSE
```

Sources: [train_spiral.py:425-428](), [train_spiral.py:556-650](), [spiral/utils.py:131-136]()

### Trajectory Data Structures

The system uses structured trajectory data for PPO training:

| Field | Type | Purpose |
|-------|------|---------|
| `prompt` | str | Player observation text |
| `prompt_ids` | List[int] | Tokenized prompt |
| `response` | str | Generated action text |
| `response_ids` | List[int] | Tokenized response |
| `rewards` | List[float] | Token-level rewards |
| `loss_mask` | bool | Training mask for truncated responses |
| `info` | Dict | Metadata (player_id, turn, validity, etc.) |

This structured approach enables efficient PPO training while maintaining rich metadata for analysis and debugging.

Sources: [train_spiral.py:515-543](), [spiral/utils.py:74-80]()

---

# Page: Self-Play Components

# Self-Play Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/trajectory.py](evals/benchmarks/math-evaluation-harness/trajectory.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource_utils/trajectory.py](evals/benchmarks/qwq-eval/eval/math_opensource_utils/trajectory.py)
- [spiral/utils.py](spiral/utils.py)
- [train_spiral.py](train_spiral.py)

</details>



This document provides detailed documentation of the core self-play reinforcement learning components that form the foundation of the SPIRAL training system. It covers the `SelfPlayActor` and `SelfPlayLearner` classes, their configurations, interactions, and the training loop implementation.

For information about game environments used in training, see [Game Environments](#2.2). For comprehensive evaluation systems, see [Evaluation Systems](#3).

## Core Components Overview

The self-play system consists of three primary components that work together to implement distributed reinforcement learning through game-playing:

```mermaid
graph TD
    SelfPlayArgs[SelfPlayArgs<br/>"Configuration dataclass"]
    SelfPlayActor[SelfPlayActor<br/>"Experience generation"]
    SelfPlayLearner[SelfPlayLearner<br/>"Model learning"]
    
    SelfPlayArgs --> SelfPlayActor
    SelfPlayArgs --> SelfPlayLearner
    
    SelfPlayActor --> |"TrajectoryData"| SelfPlayLearner
    SelfPlayLearner --> |"Updated model"| SelfPlayActor
    
    subgraph "OAT Framework Base Classes"
        PPOActor["PPOActor"]
        PPOLearner["PPOLearner"]
        PPOArgs["PPOArgs"]
    end
    
    PPOArgs --> SelfPlayArgs
    PPOActor --> SelfPlayActor
    PPOLearner --> SelfPlayLearner
```

Sources: [train_spiral.py:62-111](), [train_spiral.py:117-651](), [train_spiral.py:730-951]()

## SelfPlayArgs Configuration

The `SelfPlayArgs` class extends the OAT framework's `PPOArgs` to add self-play specific configuration options:

| Configuration Category | Key Parameters | Description |
|---|---|---|
| Environment | `env_id`, `num_envs`, `use_llm_obs_wrapper` | Game environment selection and setup |
| Self-Play | `fixed_opponent`, `filter_zero_adv`, `use_role_baseline` | Opponent configuration and training optimization |
| Rewards | `reward_scaling`, `gamma`, `use_intermediate_rewards` | Reward computation and shaping |
| Evaluation | `eval_games`, `eval_env_ids`, `eval_opponent_names` | Evaluation configuration |
| Game Management | `max_context_length`, `max_turns`, `dump_game_state_every` | Game state and logging controls |

```mermaid
graph LR
    PPOArgs["PPOArgs<br/>(OAT Base)"] --> SelfPlayArgs
    
    subgraph "Self-Play Extensions"
        ENV["Environment Settings<br/>env_id, num_envs"]
        OPPONENT["Opponent Settings<br/>fixed_opponent"]
        REWARD["Reward Settings<br/>reward_scaling, gamma"]
        EVAL["Evaluation Settings<br/>eval_games, eval_env_ids"]
    end
    
    SelfPlayArgs --> ENV
    SelfPlayArgs --> OPPONENT
    SelfPlayArgs --> REWARD
    SelfPlayArgs --> EVAL
```

Sources: [train_spiral.py:62-111]()

## SelfPlayActor Implementation

The `SelfPlayActor` class extends `PPOActor` to generate self-play experiences by playing complete games rather than single-turn inference:

### Key Methods and Functionality

```mermaid
graph TD
    init["init()<br/>Initialize actor settings"]
    step["step()<br/>Main trajectory collection"]
    play_game["play_game_vectorized()<br/>Play complete games"]
    agent_act["agent_act()<br/>Model action selection"]
    fixed_opponent_act["fixed_opponent_act()<br/>Fixed opponent actions"]
    prepare_trajectories["prepare_trajectories()<br/>Convert to TrajectoryData"]
    
    init --> step
    step --> play_game
    play_game --> agent_act
    play_game --> fixed_opponent_act
    play_game --> prepare_trajectories
    
    subgraph "Game Environment"
        make_vec_env["make_vec_env()<br/>Create vectorized environments"]
        env_step["env.step()<br/>Environment interactions"]
    end
    
    play_game --> make_vec_env
    agent_act --> env_step
```

### Actor Initialization Process

The actor initialization sets up key components for self-play:

- **Sampling Parameters**: Configures vLLM sampling for both training and evaluation
- **Role Assignment**: Determines which player role (0 or 1) the model will play
- **Opponent Setup**: Initializes fixed opponents (random or LLM-based)
- **Baseline Tracking**: Sets up role-based reward baselines using EMA

Sources: [train_spiral.py:120-162]()

### Game Playing Loop

The vectorized game playing process handles multiple simultaneous games:

1. **Environment Setup**: Creates vectorized environments with specified settings
2. **Game Loop**: Continues until all games are complete
3. **Action Selection**: Uses either the model policy or fixed opponent
4. **State Tracking**: Maintains game state and trajectory data
5. **Termination Handling**: Manages game completion and reward assignment

Sources: [train_spiral.py:217-378]()

### Action Extraction and Formatting

The actor implements sophisticated action extraction to handle different prompt templates:

```mermaid
graph LR
    raw_output["Raw Model Output"] --> extract_action["extract_action()"]
    
    subgraph "Template Handling"
        r1["R1 Template<br/>&lt;answer&gt; tags"]
        qwen["Qwen Template<br/>\\boxed{} notation"]
        deepseek["DeepSeek Template<br/>\\boxed{} + &lt;think&gt;"]
    end
    
    extract_action --> r1
    extract_action --> qwen
    extract_action --> deepseek
    
    subgraph "Post-processing"
        format_brackets["Format to [action]"]
        validate_action["Validate against action space"]
    end
    
    r1 --> format_brackets
    qwen --> format_brackets
    deepseek --> format_brackets
    format_brackets --> validate_action
    
    validate_action --> |"Valid"| final_action["Final Action"]
    validate_action --> |"Invalid"| invalid_action["INVALID_ACTION"]
```

Sources: [train_spiral.py:556-651]()

## SelfPlayLearner Implementation

The `SelfPlayLearner` extends `PPOLearner` to handle self-play specific learning requirements:

### Key Overrides and Adaptations

```mermaid
graph TD
    _init["_init()<br/>Initialize learner"]
    prepare_data["prepare_data()<br/>Skip external dataset loading"]
    process_feedback["process_feedback_data()<br/>Process trajectory data"]
    evaluate["evaluate()<br/>Dual evaluation system"]
    
    _init --> prepare_data
    prepare_data --> process_feedback
    process_feedback --> evaluate
    
    subgraph "Data Management"
        dummy_dataset["DummyPromptDataset<br/>Placeholder for OAT"]
        self_play_collector["SelfPlayCollector<br/>Collects game trajectories"]
    end
    
    prepare_data --> dummy_dataset
    _init --> self_play_collector
    
    subgraph "Evaluation Types"
        game_eval["Game Evaluation<br/>Strategic reasoning"]
        math_eval["Math Evaluation<br/>General reasoning"]
    end
    
    evaluate --> game_eval
    evaluate --> math_eval
```

### Data Preparation Strategy

The learner implements a unique data preparation approach that bypasses OAT's standard dataset loading:

- **Dummy Datasets**: Creates placeholder datasets to satisfy OAT's infrastructure requirements
- **Self-Play Collector**: Replaces standard data collection with game-specific trajectory collection
- **Dynamic Dataset Loading**: Loads evaluation datasets for reasoning benchmarks

Sources: [train_spiral.py:755-789]()

### Dual Evaluation System

The learner implements comprehensive evaluation across two domains:

1. **Game Evaluation**: Tests strategic reasoning through game-playing against various opponents
2. **Math Evaluation**: Assesses general reasoning capabilities on mathematical benchmarks

Sources: [train_spiral.py:824-951]()

## Training Loop and Interactions

The complete training system orchestrates the interaction between actors and learners:

```mermaid
sequenceDiagram
    participant Main as "run_self_play_rl()"
    participant Program as "OAT Program"
    participant Actor as "SelfPlayActor"
    participant Learner as "SelfPlayLearner"
    participant Env as "Game Environment"
    
    Main->>Program: get_program(SelfPlayLearner, SelfPlayActor)
    Program->>Actor: Initialize with config
    Program->>Learner: Initialize with config
    
    loop Training Loop
        Actor->>Env: Create vectorized environments
        Actor->>Env: Play games and collect trajectories
        Env->>Actor: Return game outcomes and rewards
        Actor->>Learner: Send TrajectoryData
        Learner->>Learner: Process trajectories and update model
        Learner->>Actor: Send updated model parameters
        
        alt Evaluation Step
            Learner->>Actor: Run game evaluation
            Actor->>Env: Play evaluation games
            Learner->>Learner: Run math evaluation
            Learner->>Learner: Aggregate and log metrics
        end
    end
```

Sources: [train_spiral.py:958-976](), [train_spiral.py:983-1009]()

## Game State Management

The system uses the `GameState` class to maintain comprehensive game history and trajectory data:

```mermaid
graph TD
    GameState["GameState<br/>Game state manager"]
    
    subgraph "Data Storage"
        history["history[]<br/>Basic game interactions"]
        long_history["long_history[]<br/>Detailed interactions + thinking"]
        players_data["players_data{}<br/>Player-specific trajectories"]
    end
    
    subgraph "Key Methods"
        add_interaction["add_interaction()<br/>Record game turns"]
        add_trajectory_data["add_trajectory_data()<br/>Store trajectory info"]
        get_player_trajectories["get_player_trajectories()<br/>Retrieve player data"]
        is_truncated["is_truncated()<br/>Check turn limits"]
    end
    
    GameState --> history
    GameState --> long_history
    GameState --> players_data
    
    GameState --> add_interaction
    GameState --> add_trajectory_data
    GameState --> get_player_trajectories
    GameState --> is_truncated
```

### Trajectory Data Structure

Each trajectory contains comprehensive information for training:

| Field | Description | Usage |
|---|---|---|
| `prompt` | Game observation | Input to model |
| `action` | Model's action | Output from model |
| `player_id` | Player identifier | Role tracking |
| `turn` | Turn number | Temporal ordering |
| `response` | Full model response | Debugging and analysis |
| `action_is_valid` | Action validity | Training filtering |

Sources: [spiral/utils.py:35-81]()

## Trajectory Processing and Rewards

The actor implements sophisticated trajectory processing to convert game outcomes into training data:

```mermaid
graph LR
    game_outcome["Game Outcome<br/>Final rewards"] --> prepare_trajectories["prepare_trajectories()"]
    
    subgraph "Reward Processing"
        role_baseline["Role Baseline<br/>EMA tracking"]
        reward_scaling["Reward Scaling<br/>Configurable multiplier"]
        intermediate_rewards["Intermediate Rewards<br/>Temporal discounting"]
    end
    
    prepare_trajectories --> role_baseline
    prepare_trajectories --> reward_scaling
    prepare_trajectories --> intermediate_rewards
    
    subgraph "Token-Level Rewards"
        compute_token_rewards["compute_token_level_rewards()"]
        dense_rewards["Dense Rewards<br/>Per-token rewards"]
    end
    
    intermediate_rewards --> compute_token_rewards
    compute_token_rewards --> dense_rewards
    
    dense_rewards --> TrajectoryData["TrajectoryData<br/>Final training data"]
```

### Reward Shaping Features

- **Role Baseline**: Uses EMA to track role-specific performance and reduce variance
- **Intermediate Rewards**: Applies temporal discounting to encourage early good moves
- **Token-Level Distribution**: Assigns rewards to the final token of each response
- **Zero Advantage Filtering**: Optionally filters trajectories with zero advantages

Sources: [train_spiral.py:462-554]()

---

# Page: Game Environments

# Game Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spiral/agents/utils.py](spiral/agents/utils.py)
- [spiral/envs/KuhnPoker/env.py](spiral/envs/KuhnPoker/env.py)
- [spiral/envs/LiarsDice/env.py](spiral/envs/LiarsDice/env.py)
- [spiral/envs/__init__.py](spiral/envs/__init__.py)

</details>



This document covers the game environments used in the SPIRAL self-play reinforcement learning training system. These environments provide the interactive contexts where agents learn strategic reasoning through self-play. The environments are built on the TextArena framework and include implementations of strategic games like Kuhn Poker and Liar's Dice.

For information about the broader SPIRAL training system that uses these environments, see [Self-Play Components](#2.1). For evaluation of models on these games, see [Game Evaluation](#3.2).

## Environment Architecture Overview

The SPIRAL game environments are structured as TextArena-based implementations that provide standardized interfaces for multi-agent interaction. Each environment handles game state management, action validation, and player communication through text-based observations.

### Environment System Architecture

```mermaid
graph TD
    subgraph "Environment Registration"
        INIT["spiral/envs/__init__.py"] --> REGISTER["ta.register()"]
        REGISTER --> ENV_REGISTRY["TextArena Registry"]
    end
    
    subgraph "Environment Implementations"
        KUHN_ENV["KuhnPokerEnv"] --> TA_ENV["ta.Env"]
        LIARS_ENV["LiarsDiceEnv"] --> TA_ENV
        SIMPLE_NEG["SimpleNegotiationEnv"] --> TA_ENV
        TRUTH_DEC["TruthAndDeceptionEnv"] --> TA_ENV
        PIG_DICE["PigDiceEnv"] --> TA_ENV
    end
    
    subgraph "Environment Factory"
        MAKE_ENV["make_env()"] --> TA_MAKE["ta.make()"]
        MAKE_VEC_ENV["make_vec_env()"] --> MAKE_ENV
        TA_MAKE --> ENV_REGISTRY
    end
    
    subgraph "Wrappers"
        LLM_WRAPPER["LLMObservationWrapper"] --> MAKE_ENV
        FIRST_LAST_WRAPPER["FirstLastObservationWrapper"] --> MAKE_ENV
    end
    
    subgraph "Action Utilities"
        VALID_ACTION_PARSER["get_valid_action_parser()"] --> KUHN_PARSER["kuhn_poker_parse_available_actions()"]
        VALID_ACTION_PARSER --> TTT_PARSER["tic_tac_toe_parse_available_moves()"]
    end
```

Sources: [spiral/envs/__init__.py:1-70](), [spiral/agents/utils.py:1-56]()

## Environment Registration System

All game environments are registered through the TextArena registration system in the main environment initialization module. This provides a centralized registry for environment creation and configuration.

### Registered Environments

| Environment ID | Entry Point | Key Parameters |
|---|---|---|
| `KuhnPoker-v1` | `spiral.envs.KuhnPoker.env:KuhnPokerEnv` | `ante=1`, `max_rounds=5` |
| `LiarsDice-v1` | `spiral.envs.LiarsDice.env:LiarsDiceEnv` | - |
| `SimpleNegotiation-v1` | `spiral.envs.SimpleNegotiation.env:SimpleNegotiationEnv` | `max_turns=10` |
| `TruthAndDeception-v1` | `spiral.envs.TruthAndDeception.env:TruthAndDeceptionEnv` | `max_turns=6` |
| `PigDice-v1` | `spiral.envs.PigDice.env:PigDiceEnv` | `winning_score=50`, `max_turns=50` |

The registration process uses the `register()` function from TextArena to associate environment IDs with their implementation classes and default parameters.

Sources: [spiral/envs/__init__.py:20-54]()

## KuhnPoker Environment

The `KuhnPokerEnv` class implements a simplified two-player poker variant using a 3-card deck (Jack, Queen, King). This environment serves as a fundamental strategic reasoning testbed for the SPIRAL training system.

### KuhnPoker Game Flow

```mermaid
graph TD
    subgraph "Game Initialization"
        RESET["reset()"] --> INIT_ROUND["_init_round()"]
        INIT_ROUND --> SHUFFLE["random.shuffle(deck)"]
        SHUFFLE --> DEAL["assign player_cards"]
        DEAL --> ANTE["deduct ante from chips"]
    end
    
    subgraph "Action Processing"
        STEP["step(action)"] --> PARSE["action_pattern.search()"]
        PARSE --> VALIDATE["validate against legal_action_tree"]
        VALIDATE --> EXECUTE["update legal_action_tree"]
    end
    
    subgraph "Game Resolution"
        EXECUTE --> CHECK_END{"check game end condition"}
        CHECK_END -->|"loser"| SET_ROUND_WINNER["_set_round_winner()"]
        CHECK_END -->|"showdown"| HANDLE_SHOWDOWN["_handle_showdown()"]
        CHECK_END -->|"continue"| NEXT_PLAYER["switch to next player"]
    end
    
    subgraph "Round Management"
        SET_ROUND_WINNER --> CHECK_FINAL{"final round?"}
        HANDLE_SHOWDOWN --> CHECK_FINAL
        CHECK_FINAL -->|"yes"| SET_WINNERS["state.set_winners()"]
        CHECK_FINAL -->|"no"| MARK_ROUND_END["mark round_ended=True"]
    end
```

Sources: [spiral/envs/KuhnPoker/env.py:27-296]()

### KuhnPoker Implementation Details

The `KuhnPokerEnv` class extends `ta.Env` and implements the core game mechanics:

- **Card System**: Uses numeric ranks (0=Jack, 1=Queen, 2=King) stored in `self.deck`
- **Action Validation**: Uses `legal_action_tree` to track valid moves and game state progression
- **Action Parsing**: Regular expression `action_pattern` extracts actions from player responses
- **Multi-Round Support**: Configurable `max_rounds` with chip counting for final winner determination

Key methods:
- `reset()`: Initializes game state and starts first round
- `step()`: Processes player actions and updates game state
- `_init_round()`: Sets up new round with shuffled cards and reset betting
- `_handle_showdown()`: Compares cards and determines round winner
- `_generate_player_prompt()`: Creates instructional text for players

Sources: [spiral/envs/KuhnPoker/env.py:44-296]()

## LiarsDice Environment

The `LiarsDiceEnv` class implements an N-player bluffing game where players bid on dice face values across all players' hidden dice. Players lose dice when unsuccessful calls are made, with the last remaining player winning.

### LiarsDice Game Flow

```mermaid
graph TD
    subgraph "Game Setup"
        RESET_LIARS["reset()"] --> INIT_DICE["initialize remaining_dice"]
        INIT_DICE --> ROLL_INITIAL["roll initial dice_rolls"]
        ROLL_INITIAL --> SET_ACTIVE["set active_players list"]
    end
    
    subgraph "Turn Processing"
        STEP_LIARS["step(action)"] --> PARSE_ACTION{"parse action"}
        PARSE_ACTION -->|"bid_pattern"| VALIDATE_BID["_is_valid_bid()"]
        PARSE_ACTION -->|"call_pattern"| PROCESS_CALL["process call"]
        VALIDATE_BID --> UPDATE_BID["update current_bid"]
        UPDATE_BID --> NEXT_ACTIVE["_ensure_active_player()"]
    end
    
    subgraph "Call Resolution"
        PROCESS_CALL --> COUNT_DICE["count matching dice"]
        COUNT_DICE --> DETERMINE_LOSER{"bid accurate?"}
        DETERMINE_LOSER -->|"yes"| CALLER_LOSES["caller loses die"]
        DETERMINE_LOSER -->|"no"| BIDDER_LOSES["bidder loses die"]
        CALLER_LOSES --> APPLY_LOSS["_apply_die_loss()"]
        BIDDER_LOSES --> APPLY_LOSS
    end
    
    subgraph "Round Management"
        APPLY_LOSS --> CHECK_ELIMINATION{"player eliminated?"}
        CHECK_ELIMINATION -->|"yes"| REMOVE_ACTIVE["remove from active_players"]
        CHECK_ELIMINATION -->|"no"| CHECK_WINNER{"one player left?"}
        REMOVE_ACTIVE --> CHECK_WINNER
        CHECK_WINNER -->|"yes"| SET_WINNER["state.set_winners()"]
        CHECK_WINNER -->|"no"| ROLL_NEW["_roll_new_dice()"]
    end
```

Sources: [spiral/envs/LiarsDice/env.py:9-334]()

### LiarsDice Implementation Details

The `LiarsDiceEnv` class manages complex multi-player state with elimination mechanics:

- **Player Tracking**: Maintains `active_players` list and `remaining_dice` counts
- **Bid Validation**: `_is_valid_bid()` ensures bids are strictly higher than current bid
- **Action Parsing**: Uses `bid_pattern` and `call_pattern` to extract structured actions
- **Elimination Logic**: `_apply_die_loss()` handles player elimination and winner determination
- **Round Management**: `_roll_new_dice()` starts new rounds with updated dice counts

Key data structures:
- `remaining_dice`: Maps player IDs to current die counts
- `dice_rolls`: Maps player IDs to their private dice values
- `active_players`: List of non-eliminated player IDs
- `current_bid`: Dictionary with `quantity` and `face_value` keys

Sources: [spiral/envs/LiarsDice/env.py:16-334]()

## Environment Factory and Utilities

The SPIRAL system provides factory functions and utilities for creating and managing game environments consistently across the training pipeline.

### Environment Factory Functions

```mermaid
graph TD
    subgraph "Environment Creation"
        MAKE_ENV["make_env(env_id, use_llm_obs_wrapper)"] --> TA_MAKE_CALL["ta.make(env_id)"]
        TA_MAKE_CALL --> WRAPPER_CHOICE{"use_llm_obs_wrapper?"}
        WRAPPER_CHOICE -->|"true"| LLM_WRAP["LLMObservationWrapper"]
        WRAPPER_CHOICE -->|"false"| FIRST_LAST_WRAP["FirstLastObservationWrapper"]
    end
    
    subgraph "Vectorized Environments"
        MAKE_VEC_ENV["make_vec_env(env_id, num_envs)"] --> MAKE_ENV_LIST["list comprehension"]
        MAKE_ENV_LIST --> MAKE_ENV
    end
    
    subgraph "Action Parsing"
        GET_PARSER["get_valid_action_parser(env_id)"] --> PARSER_DICT["_VALID_ACTION_PARSER"]
        PARSER_DICT --> KUHN_PARSER_FUNC["kuhn_poker_parse_available_actions"]
        PARSER_DICT --> TTT_PARSER_FUNC["tic_tac_toe_parse_available_moves"]
    end
```

Sources: [spiral/envs/__init__.py:57-70](), [spiral/agents/utils.py:45-56]()

### Action Parsing Utilities

The system provides specialized parsers for extracting valid actions from environment observations:

- **KuhnPoker Parser**: `kuhn_poker_parse_available_actions()` extracts bracketed actions from the last line of observations
- **TicTacToe Parser**: `tic_tac_toe_parse_available_moves()` finds moves between "Available Moves:" and "Next Action:" sections
- **Parser Registry**: `_VALID_ACTION_PARSER` dictionary maps environment IDs to their respective parser functions

The `get_valid_action_parser()` function provides a centralized way to access environment-specific parsers, raising `NotImplementedError` for unsupported environments.

Sources: [spiral/agents/utils.py:18-56]()

## Integration with SPIRAL Training

The game environments integrate with the SPIRAL training system through the TextArena framework, providing standardized interfaces for agent interaction during self-play learning.

### Training Integration Points

| Integration Point | Purpose | Implementation |
|---|---|---|
| Environment Registration | Centralized environment creation | `ta.register()` calls in `__init__.py` |
| Observation Wrappers | Standardized observation formatting | `LLMObservationWrapper`, `FirstLastObservationWrapper` |
| Action Parsing | Extract valid actions for agent training | Environment-specific parser functions |
| Vectorized Environments | Parallel training across multiple instances | `make_vec_env()` factory function |

The environments support both LLM-based observation formatting for language model agents and first-last observation wrapping for more traditional RL approaches, making them suitable for the diverse agent architectures used in SPIRAL training.

Sources: [spiral/envs/__init__.py:57-70](), [spiral/agents/utils.py:45-56]()

---

# Page: Evaluation Systems

# Evaluation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/benchmarks/math-evaluation-harness/math_eval.py](evals/benchmarks/math-evaluation-harness/math_eval.py)
- [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py](evals/benchmarks/math-evaluation-harness/rm_maj_eval.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py)
- [evals/benchmarks/simple-evals/README.md](evals/benchmarks/simple-evals/README.md)
- [evals/benchmarks/simple-evals/run_multilingual_mmlu.py](evals/benchmarks/simple-evals/run_multilingual_mmlu.py)
- [evals/benchmarks/simple-evals/simple_evals.py](evals/benchmarks/simple-evals/simple_evals.py)
- [evals/game/eval.py](evals/game/eval.py)
- [evals/game/run.sh](evals/game/run.sh)
- [run.sh](run.sh)

</details>



This document covers the comprehensive evaluation infrastructure used to assess model performance across mathematical reasoning, strategic game-playing, and general benchmarking tasks. The evaluation systems provide both online evaluation during training and offline evaluation for comprehensive model assessment.

For information about the core training components, see [SPIRAL Training System](#2). For details about specific mathematical processing, see [Mathematical Evaluation](#3.1).

## Overview

The evaluation systems consist of three main components that work together to provide comprehensive model assessment:

```mermaid
graph TD
    subgraph "Mathematical Evaluation"
        MATH_HARNESS["math_eval.py<br/>Math Evaluation Harness"]
        DATASETS["Math Datasets<br/>GSM8K, MATH, ASDiv"]
        LATEX_PROC["LaTeX Processing<br/>Symbolic Math"]
        PYTHON_EXEC["PythonExecutor<br/>Code Execution"]
        
        MATH_HARNESS --> DATASETS
        MATH_HARNESS --> LATEX_PROC
        MATH_HARNESS --> PYTHON_EXEC
    end
    
    subgraph "Game Evaluation"
        GAME_EVAL["eval.py<br/>Game Orchestration"]
        VLLM_COLLECTOR["VLLMCollector<br/>Data Collection"]
        GAME_ENVS["Game Environments<br/>TicTacToe, KuhnPoker, Nim"]
        
        GAME_EVAL --> VLLM_COLLECTOR
        VLLM_COLLECTOR --> GAME_ENVS
    end
    
    subgraph "Benchmark Frameworks"
        SIMPLE_EVALS["simple_evals.py<br/>Lightweight Evaluation"]
        QWQ_EVAL["QwQ Evaluation<br/>Specialized Assessment"]
        COMMON_INFRA["Common Infrastructure<br/>Report Generation"]
        
        SIMPLE_EVALS --> COMMON_INFRA
        QWQ_EVAL --> COMMON_INFRA
    end
    
    subgraph "Infrastructure Layer"
        VLLM_SERVERS["vLLM Servers<br/>Model Serving"]
        DATA_STORAGE["Data Storage<br/>CSV, JSON, JSONL"]
        WANDB_LOGGING["Weights & Biases<br/>Experiment Tracking"]
    end
    
    MATH_HARNESS --> VLLM_SERVERS
    GAME_EVAL --> VLLM_SERVERS
    SIMPLE_EVALS --> VLLM_SERVERS
    
    VLLM_COLLECTOR --> DATA_STORAGE
    MATH_HARNESS --> DATA_STORAGE
    SIMPLE_EVALS --> DATA_STORAGE
    
    GAME_EVAL --> WANDB_LOGGING
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:1-429](), [evals/game/eval.py:1-197](), [evals/benchmarks/simple-evals/simple_evals.py:1-190]()

## Mathematical Evaluation System

The mathematical evaluation system centers around the `math_eval.py` harness, which provides comprehensive assessment of mathematical reasoning capabilities across multiple datasets and prompt types.

### Core Components

```mermaid
graph TD
    subgraph "Main Evaluation Flow"
        PARSE_ARGS["parse_args()<br/>Argument Processing"]
        SETUP["setup()<br/>Model Loading"]
        MAIN["main()<br/>Evaluation Loop"]
        PREPARE_DATA["prepare_data()<br/>Data Preparation"]
        
        PARSE_ARGS --> SETUP
        SETUP --> MAIN
        MAIN --> PREPARE_DATA
    end
    
    subgraph "Data Processing"
        LOAD_DATA["load_data()<br/>Dataset Loading"]
        PARSE_QUESTION["parse_question()<br/>Question Parsing"]
        PARSE_GT["parse_ground_truth()<br/>Answer Parsing"]
        CONSTRUCT_PROMPT["construct_prompt()<br/>Prompt Construction"]
        
        PREPARE_DATA --> LOAD_DATA
        LOAD_DATA --> PARSE_QUESTION
        PARSE_QUESTION --> PARSE_GT
        PARSE_GT --> CONSTRUCT_PROMPT
    end
    
    subgraph "Execution Pipeline"
        PYTHON_EXECUTOR["PythonExecutor<br/>Code Execution"]
        GENERATE_COMPLETIONS["generate_completions()<br/>Model Inference"]
        EXTRACT_PROGRAM["extract_program()<br/>Code Extraction"]
        EVALUATE["evaluate()<br/>Answer Grading"]
        
        CONSTRUCT_PROMPT --> GENERATE_COMPLETIONS
        GENERATE_COMPLETIONS --> EXTRACT_PROGRAM
        EXTRACT_PROGRAM --> PYTHON_EXECUTOR
        PYTHON_EXECUTOR --> EVALUATE
    end
    
    subgraph "Model Interfaces"
        VLLM_LLM["vLLM.LLM<br/>vLLM Interface"]
        HF_MODEL["load_hf_lm_and_tokenizer()<br/>HuggingFace Interface"]
        SAMPLING_PARAMS["SamplingParams<br/>Generation Config"]
        
        GENERATE_COMPLETIONS --> VLLM_LLM
        GENERATE_COMPLETIONS --> HF_MODEL
        VLLM_LLM --> SAMPLING_PARAMS
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:19-56](), [evals/benchmarks/math-evaluation-harness/math_eval.py:106-166](), [evals/benchmarks/math-evaluation-harness/math_eval.py:175-422]()

### Evaluation Configuration

The system supports multiple evaluation configurations through command-line arguments:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `data_names` | Datasets to evaluate | `"gsm8k,math"` |
| `model_name_or_path` | Model identifier | `"gpt-4"` |
| `prompt_type` | Prompting strategy | `"tool-integrated"` |
| `num_test_sample` | Sample size | `-1` (full dataset) |
| `temperature` | Generation temperature | `0` |
| `n_sampling` | Number of samples | `1` |
| `use_vllm` | Use vLLM backend | `False` |

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:20-56]()

### Prompt Types and Execution

The evaluation system supports multiple prompt types with different execution strategies:

```mermaid
graph TD
    subgraph "Prompt Types"
        COT["Chain-of-Thought<br/>cot"]
        PAL["Program-Aided Language<br/>pal"]
        TOOL_INT["Tool-Integrated<br/>tool-integrated"]
        JIUZHANG["Jiuzhang TORA<br/>jiuzhang_tora"]
    end
    
    subgraph "Execution Strategies"
        DIRECT["Direct Answer<br/>No Execution"]
        CODE_EXEC["Code Execution<br/>Python Interpreter"]
        MULTI_TURN["Multi-Turn<br/>Function Calls"]
    end
    
    subgraph "Stop Conditions"
        STOP_WORDS["Stop Words<br/>Context-Specific"]
        MAX_FUNC_CALL["Max Function Calls<br/>max_func_call=4"]
        TOKEN_LIMIT["Token Limit<br/>max_tokens_per_call"]
    end
    
    COT --> DIRECT
    PAL --> CODE_EXEC
    TOOL_INT --> MULTI_TURN
    JIUZHANG --> MULTI_TURN
    
    CODE_EXEC --> STOP_WORDS
    MULTI_TURN --> MAX_FUNC_CALL
    DIRECT --> TOKEN_LIMIT
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:253-268](), [evals/benchmarks/math-evaluation-harness/math_eval.py:322-351]()

## Game Evaluation System

The game evaluation system orchestrates competitive evaluation between models across multiple strategic reasoning environments using the `VLLMCollector` for data collection.

### Game Evaluation Architecture

```mermaid
graph TD
    subgraph "Evaluation Orchestration"
        EVAL_PY["eval.py<br/>Main Orchestrator"]
        PARSE_ARGS["parse_args()<br/>Configuration"]
        COLLECT_DATA["collect_data()<br/>Data Collection"]
        ANALYZE_DATA["analyze_data()<br/>Analysis & Logging"]
        
        EVAL_PY --> PARSE_ARGS
        PARSE_ARGS --> COLLECT_DATA
        COLLECT_DATA --> ANALYZE_DATA
    end
    
    subgraph "Data Collection Infrastructure"
        VLLM_COLLECTOR["VLLMCollector<br/>Core Collector"]
        CHECKPOINT_PATHS["checkpoint_paths<br/>Model Management"]
        OPENROUTER_IDS["get_openrouter_model_ids()<br/>External Models"]
        
        COLLECT_DATA --> VLLM_COLLECTOR
        VLLM_COLLECTOR --> CHECKPOINT_PATHS
        VLLM_COLLECTOR --> OPENROUTER_IDS
    end
    
    subgraph "Game Environments"
        TICTACTOE["TicTacToe-v0<br/>Spatial Reasoning"]
        KUHNPOKER["KuhnPoker-v1<br/>Strategic Reasoning"]
        NIM["Nim-v0<br/>Mathematical Strategy"]
        LIARS_DICE["LiarsDice-v1<br/>Deception & Probability"]
        
        VLLM_COLLECTOR --> TICTACTOE
        VLLM_COLLECTOR --> KUHNPOKER
        VLLM_COLLECTOR --> NIM
        VLLM_COLLECTOR --> LIARS_DICE
    end
    
    subgraph "Analysis & Logging"
        WANDB_SUMMARY["analyze()<br/>Wandb Summary"]
        CSV_DATA["CSV Data<br/>Episode Logging"]
        METRICS["Win Rate Metrics<br/>Performance Analysis"]
        
        ANALYZE_DATA --> WANDB_SUMMARY
        WANDB_SUMMARY --> CSV_DATA
        CSV_DATA --> METRICS
    end
```

**Sources:** [evals/game/eval.py:8-119](), [evals/game/eval.py:122-170](), [evals/game/eval.py:171-196]()

### Game Evaluation Configuration

The evaluation system supports extensive configuration through command-line arguments:

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `model_path` | Primary model path | Required |
| `opponents` | Opponent model list | `None` |
| `env_ids` | Environment identifiers | Required |
| `episodes` | Number of episodes | Required |
| `max_seq_len` | Maximum sequence length | Required |
| `tensor_parallel_size` | GPU parallelization | `1` |
| `vllm_max_num_seq` | vLLM batch size | `64` |
| `max_workers` | Parallel environments | `512` |

**Sources:** [evals/game/eval.py:8-119](), [evals/game/run.sh:1-124]()

### VLLMCollector Integration

The `VLLMCollector` serves as the core data collection component, managing model serving, environment interactions, and episode logging:

```mermaid
graph TD
    subgraph "VLLMCollector Context"
        INIT["__init__()<br/>Initialization"]
        ENTER["__enter__()<br/>Setup"]
        EXIT["__exit__()<br/>Cleanup"]
        EVALUATE["evaluate()<br/>Main Collection"]
        
        INIT --> ENTER
        ENTER --> EVALUATE
        EVALUATE --> EXIT
    end
    
    subgraph "Model Management"
        CHECKPOINT_PATHS["checkpoint_paths<br/>Local Models"]
        OPENROUTER["OpenRouter Models<br/>External APIs"]
        VLLM_SERVERS["vLLM Servers<br/>Model Serving"]
        
        EVALUATE --> CHECKPOINT_PATHS
        EVALUATE --> OPENROUTER
        CHECKPOINT_PATHS --> VLLM_SERVERS
    end
    
    subgraph "Environment Execution"
        ENV_IDS["env_ids<br/>Environment List"]
        NUM_EPISODES["num_episodes<br/>Episode Count"]
        MODEL_OPPONENT["model_name, opponent_names<br/>Player Configuration"]
        
        EVALUATE --> ENV_IDS
        EVALUATE --> NUM_EPISODES
        EVALUATE --> MODEL_OPPONENT
    end
    
    subgraph "Data Output"
        OUTPUT_DIR["output_dir<br/>Data Storage"]
        CSV_LOGGING["CSV Logging<br/>Episode Data"]
        WANDB_INTEGRATION["Wandb Integration<br/>Experiment Tracking"]
        
        EVALUATE --> OUTPUT_DIR
        OUTPUT_DIR --> CSV_LOGGING
        CSV_LOGGING --> WANDB_INTEGRATION
    end
```

**Sources:** [evals/game/eval.py:151-169](), [evals/game/eval.py:4-5]()

## Benchmarking Frameworks

The repository includes multiple benchmarking frameworks for different evaluation scenarios, with `simple_evals.py` providing the primary lightweight evaluation interface.

### Simple Evaluations Framework

```mermaid
graph TD
    subgraph "Simple Evals Main Flow"
        MAIN["main()<br/>Entry Point"]
        PARSE_ARGS["ArgumentParser<br/>CLI Configuration"]
        GET_EVALS["get_evals()<br/>Eval Factory"]
        MODELS_SETUP["Model Setup<br/>Sampler Creation"]
        
        MAIN --> PARSE_ARGS
        PARSE_ARGS --> MODELS_SETUP
        MODELS_SETUP --> GET_EVALS
    end
    
    subgraph "Evaluation Types"
        MMLU_PRO["MMLUProEval<br/>Advanced MMLU"]
        MATH_EVAL["MathEval<br/>Mathematical Reasoning"]
        GPQA_EVAL["GPQAEval<br/>Graduate Physics"]
        HUMANEVAL["HumanEval<br/>Code Generation"]
        MGSM_EVAL["MGSMEval<br/>Multilingual Math"]
        DROP_EVAL["DropEval<br/>Reading Comprehension"]
        SIMPLEQA["SimpleQAEval<br/>Question Answering"]
        KNOWLOGIC["KnowLogicEval<br/>Knowledge & Logic"]
        
        GET_EVALS --> MMLU_PRO
        GET_EVALS --> MATH_EVAL
        GET_EVALS --> GPQA_EVAL
        GET_EVALS --> HUMANEVAL
        GET_EVALS --> MGSM_EVAL
        GET_EVALS --> DROP_EVAL
        GET_EVALS --> SIMPLEQA
        GET_EVALS --> KNOWLOGIC
    end
    
    subgraph "Sampler Infrastructure"
        CHAT_COMPLETION["ChatCompletionSampler<br/>Primary Interface"]
        GRADING_SAMPLER["Grading Sampler<br/>GPT-4o"]
        EQUALITY_CHECKER["Equality Checker<br/>GPT-4-turbo"]
        
        MODELS_SETUP --> CHAT_COMPLETION
        SIMPLEQA --> GRADING_SAMPLER
        MATH_EVAL --> EQUALITY_CHECKER
    end
    
    subgraph "Output Generation"
        RESULTS["Results Collection<br/>Metrics & Scores"]
        REPORTS["HTML Reports<br/>Detailed Analysis"]
        CSV_OUTPUT["CSV Output<br/>Structured Data"]
        
        GET_EVALS --> RESULTS
        RESULTS --> REPORTS
        RESULTS --> CSV_OUTPUT
    end
```

**Sources:** [evals/benchmarks/simple-evals/simple_evals.py:19-166](), [evals/benchmarks/simple-evals/simple_evals.py:67-104]()

### Configuration and Model Support

The simple evaluations framework supports flexible model configuration:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `model_name_or_path` | Model identifier | `"gpt-4o"` |
| `base_url` | Custom API endpoint | `"http://localhost:8000"` |
| `max_tokens` | Generation limit | `2048` |
| `tasks` | Evaluation tasks | `["math", "gpqa"]` |
| `examples` | Sample size override | `10` |
| `debug` | Debug mode | `True/False` |

**Sources:** [evals/benchmarks/simple-evals/simple_evals.py:23-38](), [evals/benchmarks/simple-evals/simple_evals.py:42-62]()

## Infrastructure Components

### Model Serving Infrastructure

The evaluation systems rely on robust model serving infrastructure that supports both local and external model access:

```mermaid
graph TD
    subgraph "vLLM Integration"
        VLLM_LLM["vLLM.LLM<br/>Local Model Serving"]
        SAMPLING_PARAMS["SamplingParams<br/>Generation Config"]
        TENSOR_PARALLEL["tensor_parallel_size<br/>GPU Parallelization"]
        PIPELINE_PARALLEL["pipeline_parallel_size<br/>Pipeline Parallelization"]
        
        VLLM_LLM --> SAMPLING_PARAMS
        VLLM_LLM --> TENSOR_PARALLEL
        VLLM_LLM --> PIPELINE_PARALLEL
    end
    
    subgraph "External Model Access"
        OPENROUTER["OpenRouter API<br/>External Models"]
        OPENAI_API["OpenAI API<br/>GPT Models"]
        CHAT_COMPLETION["ChatCompletionSampler<br/>Unified Interface"]
        
        OPENROUTER --> CHAT_COMPLETION
        OPENAI_API --> CHAT_COMPLETION
    end
    
    subgraph "Data Management"
        JSONL_FILES["JSONL Files<br/>Structured Data"]
        CSV_MANAGER["CSV Manager<br/>Episode Logging"]
        WANDB_LOGGING["Weights & Biases<br/>Experiment Tracking"]
        
        JSONL_FILES --> CSV_MANAGER
        CSV_MANAGER --> WANDB_LOGGING
    end
    
    subgraph "Execution Environment"
        PYTHON_EXECUTOR["PythonExecutor<br/>Code Execution"]
        TIMEOUT_DECORATOR["timeout_decorator<br/>Execution Safety"]
        GET_ANSWER_EXPR["get_answer_expr<br/>Result Extraction"]
        
        PYTHON_EXECUTOR --> TIMEOUT_DECORATOR
        PYTHON_EXECUTOR --> GET_ANSWER_EXPR
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:129-147](), [evals/benchmarks/simple-evals/simple_evals.py:45-49](), [evals/benchmarks/math-evaluation-harness/math_eval.py:182-186]()

### Data Processing Pipeline

The evaluation systems implement comprehensive data processing pipelines for handling diverse input formats and generating structured outputs:

```mermaid
graph TD
    subgraph "Input Processing"
        LOAD_JSONL["load_jsonl()<br/>Data Loading"]
        PARSE_QUESTION["parse_question()<br/>Question Processing"]
        PARSE_GT["parse_ground_truth()<br/>Answer Processing"]
        CONSTRUCT_PROMPT["construct_prompt()<br/>Prompt Generation"]
        
        LOAD_JSONL --> PARSE_QUESTION
        PARSE_QUESTION --> PARSE_GT
        PARSE_GT --> CONSTRUCT_PROMPT
    end
    
    subgraph "Execution Pipeline"
        GENERATE_COMPLETIONS["generate_completions()<br/>Model Inference"]
        EXTRACT_PROGRAM["extract_program()<br/>Code Extraction"]
        BATCH_APPLY["batch_apply()<br/>Batch Processing"]
        RUN_EXECUTE["run_execute()<br/>Result Processing"]
        
        CONSTRUCT_PROMPT --> GENERATE_COMPLETIONS
        GENERATE_COMPLETIONS --> EXTRACT_PROGRAM
        EXTRACT_PROGRAM --> BATCH_APPLY
        BATCH_APPLY --> RUN_EXECUTE
    end
    
    subgraph "Output Generation"
        SAVE_JSONL["save_jsonl()<br/>Data Persistence"]
        EVALUATE_FUNC["evaluate()<br/>Scoring"]
        METRICS_JSON["Metrics JSON<br/>Result Summary"]
        
        RUN_EXECUTE --> SAVE_JSONL
        SAVE_JSONL --> EVALUATE_FUNC
        EVALUATE_FUNC --> METRICS_JSON
    end
    
    subgraph "Quality Control"
        CHOICE_ANSWER_CLEAN["choice_answer_clean()<br/>Answer Normalization"]
        IS_MULTI_CHOICE["is_multi_choice()<br/>Format Validation"]
        STRIP_STRING["strip_string()<br/>Text Cleaning"]
        
        RUN_EXECUTE --> CHOICE_ANSWER_CLEAN
        CHOICE_ANSWER_CLEAN --> IS_MULTI_CHOICE
        IS_MULTI_CHOICE --> STRIP_STRING
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/math_eval.py:371-373](), [evals/benchmarks/math-evaluation-harness/math_eval.py:384-396](), [evals/benchmarks/math-evaluation-harness/math_eval.py:404-409]()

## System Integration

The evaluation systems integrate seamlessly with the broader SPIRAL training infrastructure, providing both online and offline evaluation capabilities:

```mermaid
graph LR
    subgraph "Training Integration"
        SPIRAL_TRAIN["SPIRAL Training<br/>train_spiral.py"]
        EVAL_STEPS["--eval_steps<br/>Evaluation Frequency"]
        EVAL_GAMES["--eval_games<br/>Game Episodes"]
        
        SPIRAL_TRAIN --> EVAL_STEPS
        EVAL_STEPS --> EVAL_GAMES
    end
    
    subgraph "Online Evaluation"
        GAME_EVAL_ONLINE["Game Evaluation<br/>Training Opponents"]
        MATH_EVAL_ONLINE["Math Evaluation<br/>Benchmark Tracking"]
        
        EVAL_GAMES --> GAME_EVAL_ONLINE
        EVAL_GAMES --> MATH_EVAL_ONLINE
    end
    
    subgraph "Offline Evaluation"
        BATCH_GAME["batch_run.sh<br/>Game Evaluation"]
        BATCH_BENCH["batch_run.sh<br/>Benchmark Evaluation"]
        
        GAME_EVAL_ONLINE --> BATCH_GAME
        MATH_EVAL_ONLINE --> BATCH_BENCH
    end
    
    subgraph "Evaluation Outputs"
        WANDB_METRICS["Wandb Metrics<br/>Training Curves"]
        CSV_RESULTS["CSV Results<br/>Structured Data"]
        HTML_REPORTS["HTML Reports<br/>Detailed Analysis"]
        
        BATCH_GAME --> WANDB_METRICS
        BATCH_BENCH --> CSV_RESULTS
        CSV_RESULTS --> HTML_REPORTS
    end
```

**Sources:** [run.sh:58-63](), [evals/game/run.sh:110-124](), [evals/benchmarks/simple-evals/simple_evals.py:120-129]()

---

# Page: Mathematical Evaluation

# Mathematical Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/evaluate.py](evals/benchmarks/math-evaluation-harness/evaluate.py)
- [evals/benchmarks/math-evaluation-harness/math_eval.py](evals/benchmarks/math-evaluation-harness/math_eval.py)
- [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py](evals/benchmarks/math-evaluation-harness/rm_maj_eval.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py)
- [evals/benchmarks/simple-evals/knowlogic_eval.py](evals/benchmarks/simple-evals/knowlogic_eval.py)
- [evals/benchmarks/simple-evals/math_eval.py](evals/benchmarks/simple-evals/math_eval.py)
- [evals/benchmarks/simple-evals/mgsm_eval.py](evals/benchmarks/simple-evals/mgsm_eval.py)

</details>



The Mathematical Evaluation system provides comprehensive infrastructure for assessing mathematical reasoning capabilities of language models across diverse datasets and evaluation methodologies. This system supports multiple evaluation frameworks, dataset formats, and scoring mechanisms to enable thorough benchmarking of mathematical problem-solving performance.

For information about specific LaTeX processing capabilities, see [LaTeX Processing System](#3.1.1). For details about individual mathematical datasets, see [Math Datasets](#3.1.3). For the complete evaluation pipeline implementation, see [Math Evaluation Pipeline](#3.1.4).

## System Architecture

The mathematical evaluation system consists of three primary frameworks: the Math Evaluation Harness, Simple Evaluations, and specialized evaluation utilities. Each framework serves different evaluation needs and integrates with the broader SPIRAL training system.

### Math Evaluation Harness Architecture

```mermaid
graph TB
    subgraph "Math Evaluation Harness"
        MAIN["main()"]
        PARSE_ARGS["parse_args()"]
        SETUP["setup()"]
        PREPARE_DATA["prepare_data()"]
        
        PARSE_ARGS --> MAIN
        SETUP --> MAIN
        PREPARE_DATA --> MAIN
    end
    
    subgraph "Data Processing"
        LOAD_DATA["load_data()"]
        PARSE_QUESTION["parse_question()"]
        PARSE_GT["parse_ground_truth()"]
        CONSTRUCT_PROMPT["construct_prompt()"]
        
        PREPARE_DATA --> LOAD_DATA
        MAIN --> PARSE_QUESTION
        MAIN --> PARSE_GT
        MAIN --> CONSTRUCT_PROMPT
    end
    
    subgraph "Model Inference"
        VLLM_LLM["LLM (vLLM)"]
        HF_MODEL["load_hf_lm_and_tokenizer()"]
        SAMPLING_PARAMS["SamplingParams"]
        
        SETUP --> VLLM_LLM
        SETUP --> HF_MODEL
        VLLM_LLM --> SAMPLING_PARAMS
    end
    
    subgraph "Code Execution"
        PYTHON_EXECUTOR["PythonExecutor"]
        EXTRACT_PROGRAM["extract_program()"]
        BATCH_APPLY["batch_apply()"]
        
        MAIN --> PYTHON_EXECUTOR
        MAIN --> EXTRACT_PROGRAM
        PYTHON_EXECUTOR --> BATCH_APPLY
    end
    
    subgraph "Evaluation"
        EVALUATE_FUNC["evaluate()"]
        MATH_EQUAL_PROCESS["math_equal_process()"]
        PROCESS_POOL["ProcessPool"]
        
        MAIN --> EVALUATE_FUNC
        EVALUATE_FUNC --> MATH_EQUAL_PROCESS
        EVALUATE_FUNC --> PROCESS_POOL
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:19-428](), [evals/benchmarks/math-evaluation-harness/evaluate.py:12-107]()

### Simple Evaluations Framework

```mermaid
graph TB
    subgraph "Simple Evals Framework"
        MATH_EVAL["MathEval"]
        MGSM_EVAL["MGSMEval"]
        KNOWLOGIC_EVAL["KnowLogicEval"]
    end
    
    subgraph "Common Infrastructure"
        SAMPLER_BASE["SamplerBase"]
        EVAL_RESULT["EvalResult"]
        SINGLE_EVAL_RESULT["SingleEvalResult"]
        MAP_WITH_PROGRESS["map_with_progress()"]
        AGGREGATE_RESULTS["aggregate_results()"]
    end
    
    subgraph "Answer Processing"
        ANSWER_PATTERN["ANSWER_PATTERN"]
        CHECK_EQUALITY["check_equality()"]
        PARSE_ANSWER["parse_answer()"]
        SCORE_MGSM["score_mgsm()"]
    end
    
    MATH_EVAL --> SAMPLER_BASE
    MGSM_EVAL --> SAMPLER_BASE
    KNOWLOGIC_EVAL --> SAMPLER_BASE
    
    MATH_EVAL --> CHECK_EQUALITY
    MGSM_EVAL --> PARSE_ANSWER
    MGSM_EVAL --> SCORE_MGSM
    
    MATH_EVAL --> MAP_WITH_PROGRESS
    MGSM_EVAL --> MAP_WITH_PROGRESS
    KNOWLOGIC_EVAL --> MAP_WITH_PROGRESS
    
    MAP_WITH_PROGRESS --> AGGREGATE_RESULTS
    AGGREGATE_RESULTS --> EVAL_RESULT
```

Sources: [evals/benchmarks/simple-evals/math_eval.py:26-67](), [evals/benchmarks/simple-evals/mgsm_eval.py:129-191](), [evals/benchmarks/simple-evals/knowlogic_eval.py:17-76]()

## Data Flow Pipeline

The mathematical evaluation system processes problems through a multi-stage pipeline that handles data loading, model inference, answer extraction, and scoring.

### Evaluation Pipeline Data Flow

```mermaid
graph LR
    subgraph "Input Stage"
        DATASET["Dataset Files"]
        EXAMPLES["examples[]"]
        DATASET --> EXAMPLES
    end
    
    subgraph "Preprocessing"
        PARSE_Q["parse_question()"]
        PARSE_GT["parse_ground_truth()"]
        CONSTRUCT_P["construct_prompt()"]
        
        EXAMPLES --> PARSE_Q
        EXAMPLES --> PARSE_GT
        PARSE_Q --> CONSTRUCT_P
    end
    
    subgraph "Inference Loop"
        PROMPTS["input_prompts[]"]
        GENERATE["llm.generate()"]
        OUTPUTS["outputs[]"]
        
        CONSTRUCT_P --> PROMPTS
        PROMPTS --> GENERATE
        GENERATE --> OUTPUTS
    end
    
    subgraph "Code Execution"
        EXTRACT_PROG["extract_program()"]
        EXECUTOR["PythonExecutor"]
        EXEC_RESULTS["execution_results[]"]
        
        OUTPUTS --> EXTRACT_PROG
        EXTRACT_PROG --> EXECUTOR
        EXECUTOR --> EXEC_RESULTS
    end
    
    subgraph "Scoring"
        RUN_EXECUTE["run_execute()"]
        MATH_EQUAL["math_equal_process()"]
        SCORES["scores[]"]
        
        EXEC_RESULTS --> RUN_EXECUTE
        RUN_EXECUTE --> MATH_EQUAL
        MATH_EQUAL --> SCORES
    end
    
    subgraph "Results"
        SAMPLES["samples[]"]
        RESULT_JSON["result_json"]
        
        SCORES --> SAMPLES
        SAMPLES --> RESULT_JSON
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:175-422](), [evals/benchmarks/math-evaluation-harness/evaluate.py:36-107]()

## Core Components

### Mathematical Answer Grading

The system employs sophisticated answer comparison mechanisms to handle various mathematical representations and formats.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `math_equal_process()` | Compares predicted vs ground truth answers | Uses symbolic math comparison |
| `PythonExecutor` | Executes generated code solutions | Sandboxed Python execution |
| `ProcessPool` | Parallel processing for evaluation | Concurrent answer grading |
| `strip_string()` | Normalizes answer formats | Text preprocessing |

### Prompt Type Support

The evaluation harness supports multiple prompting strategies:

| Prompt Type | Description | Stop Words | Execution |
|-------------|-------------|------------|-----------|
| `cot` | Chain-of-thought reasoning | `\n\nQuestion:` | Direct answer extraction |
| `pal` | Program-aided language models | `\n\n---`, `\`\`\`output` | Python code execution |
| `tool-integrated` | Tool-augmented reasoning | `\n\n---`, `\`\`\`output` | Mixed execution |
| `jiuzhang_tora` | Specialized math format | `\n\n---`, `\`\`\`output` | Python execution |

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:253-268]()

### Model Interface Integration

```mermaid
graph TB
    subgraph "Model Interfaces"
        VLLM_INTERFACE["use_vllm=True"]
        HF_INTERFACE["use_vllm=False"]
    end
    
    subgraph "vLLM Implementation"
        LLM_CLASS["LLM"]
        SAMPLING_PARAMS["SamplingParams"]
        GENERATE_METHOD["llm.generate()"]
        
        VLLM_INTERFACE --> LLM_CLASS
        LLM_CLASS --> SAMPLING_PARAMS
        LLM_CLASS --> GENERATE_METHOD
    end
    
    subgraph "HuggingFace Implementation"
        LOAD_HF_MODEL["load_hf_lm_and_tokenizer()"]
        GENERATE_COMPLETIONS["generate_completions()"]
        
        HF_INTERFACE --> LOAD_HF_MODEL
        LOAD_HF_MODEL --> GENERATE_COMPLETIONS
    end
    
    subgraph "Chat Template Support"
        APPLY_CHAT_TEMPLATE["apply_chat_template"]
        TOKENIZER["AutoTokenizer"]
        
        VLLM_INTERFACE --> APPLY_CHAT_TEMPLATE
        APPLY_CHAT_TEMPLATE --> TOKENIZER
    end
    
    subgraph "Output Processing"
        STOP_WORDS["stop_words[]"]
        STOP_TOKEN_IDS["stop_token_ids"]
        
        GENERATE_METHOD --> STOP_WORDS
        GENERATE_METHOD --> STOP_TOKEN_IDS
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:129-148](), [evals/benchmarks/math-evaluation-harness/math_eval.py:283-312]()

## Advanced Evaluation Metrics

### Majority Voting and Reward Model Evaluation

The system supports sophisticated evaluation methodologies including majority voting and reward model-based selection.

```mermaid
graph TB
    subgraph "Majority Voting Pipeline"
        GROUP_PRED["group_pred()"]
        STRIP_STRING["strip_string()"]
        COUNTER["Counter"]
        MAJORITY_SELECTION["majority_selection"]
        
        GROUP_PRED --> STRIP_STRING
        STRIP_STRING --> COUNTER
        COUNTER --> MAJORITY_SELECTION
    end
    
    subgraph "Reward Model Evaluation"
        PRED_SCORE["pred_score[]"]
        RM_SCORE["rm_score[]"]
        MAX_INDEX["max_index"]
        MAX_PRED["max_pred"]
        
        PRED_SCORE --> RM_SCORE
        RM_SCORE --> MAX_INDEX
        MAX_INDEX --> MAX_PRED
    end
    
    subgraph "Metrics Computation"
        EVAL_MAJ_K["eval_maj_k_metrics()"]
        EVAL_RM_K["eval_rm_k_metrics()"]
        TASK_ACC["task_acc"]
        
        MAJORITY_SELECTION --> EVAL_MAJ_K
        MAX_PRED --> EVAL_RM_K
        EVAL_MAJ_K --> TASK_ACC
        EVAL_RM_K --> TASK_ACC
    end
    
    subgraph "Symbolic Comparison"
        MATH_EQUAL_TIMEOUT["math_equal_timeout()"]
        TIMEOUT_DECORATOR["@timeout_decorator.timeout(5)"]
        
        GROUP_PRED --> MATH_EQUAL_TIMEOUT
        TIMEOUT_DECORATOR --> MATH_EQUAL_TIMEOUT
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py:18-103]()

### Pass@k Metrics

For code-based mathematical reasoning, the system implements pass@k evaluation metrics.

```mermaid
graph TB
    subgraph "Pass@k Computation"
        ESTIMATE_PASS_AT_K["estimate_pass_at_k()"]
        ESTIMATOR["estimator()"]
        NUM_SAMPLES["num_samples"]
        NUM_CORRECT["num_correct"]
        
        ESTIMATE_PASS_AT_K --> ESTIMATOR
        NUM_SAMPLES --> ESTIMATE_PASS_AT_K
        NUM_CORRECT --> ESTIMATE_PASS_AT_K
    end
    
    subgraph "Metrics Aggregation"
        COMPUTE_METRICS["compute_metrics_from_results()"]
        TOTAL_ARRAY["total[]"]
        CORRECT_ARRAY["correct[]"]
        K_LIST["k_list"]
        
        COMPUTE_METRICS --> TOTAL_ARRAY
        COMPUTE_METRICS --> CORRECT_ARRAY
        K_LIST --> COMPUTE_METRICS
    end
    
    subgraph "Result Processing"
        DETAIL_PASS_AT_K["detail_pass_at_k"]
        PASS_AT_K["pass_at_k"]
        DETAIL_METRICS["detail_metrics"]
        
        COMPUTE_METRICS --> DETAIL_PASS_AT_K
        COMPUTE_METRICS --> PASS_AT_K
        DETAIL_PASS_AT_K --> DETAIL_METRICS
    end
```

Sources: [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py:4-66]()

## Integration with SPIRAL System

The mathematical evaluation system integrates with the broader SPIRAL training framework through shared evaluation interfaces and model serving infrastructure.

### SPIRAL Integration Points

```mermaid
graph TB
    subgraph "SPIRAL Training"
        SELF_PLAY_LEARNER["SelfPlayLearner"]
        MODEL_CHECKPOINTS["model_checkpoints"]
        TRAINING_METRICS["training_metrics"]
    end
    
    subgraph "Math Evaluation"
        MATH_EVAL_HARNESS["math_eval.py"]
        SIMPLE_EVALS["simple-evals"]
        EVALUATION_RESULTS["evaluation_results"]
    end
    
    subgraph "Shared Infrastructure"
        VLLM_SERVERS["vLLM Servers"]
        MODEL_SERVING["model_serving"]
        TOKENIZER_UTILS["tokenizer_utils"]
    end
    
    subgraph "Data Flow"
        CHECKPOINT_EXPORT["checkpoint_export"]
        EVAL_TRIGGER["eval_trigger"]
        METRICS_COLLECTION["metrics_collection"]
    end
    
    SELF_PLAY_LEARNER --> MODEL_CHECKPOINTS
    MODEL_CHECKPOINTS --> CHECKPOINT_EXPORT
    CHECKPOINT_EXPORT --> VLLM_SERVERS
    
    VLLM_SERVERS --> MATH_EVAL_HARNESS
    VLLM_SERVERS --> SIMPLE_EVALS
    
    MATH_EVAL_HARNESS --> EVALUATION_RESULTS
    SIMPLE_EVALS --> EVALUATION_RESULTS
    
    EVALUATION_RESULTS --> METRICS_COLLECTION
    METRICS_COLLECTION --> TRAINING_METRICS
```

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:129-148](), [evals/benchmarks/simple-evals/math_eval.py:26-67]()

The mathematical evaluation system serves as a comprehensive testing framework that validates the mathematical reasoning capabilities developed through SPIRAL's self-play reinforcement learning process. It provides quantitative metrics that guide training decisions and model improvements across diverse mathematical problem types and difficulty levels.

---

# Page: LaTeX Processing System

# LaTeX Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4](evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/README.md](evals/benchmarks/math-evaluation-harness/latex2sympy/README.md)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.interp](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.interp)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.tokens](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PS.tokens)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.interp](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.interp)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.tokens](evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.tokens)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py](evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_span.py](evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_span.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/matrix.py](evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/matrix.py)

</details>



## Purpose and Scope

The LaTeX Processing System provides comprehensive parsing and conversion of LaTeX mathematical expressions into SymPy symbolic mathematics objects. This system enables the mathematical evaluation framework to process LaTeX-formatted mathematical content from various datasets and convert them into computable symbolic representations.

For information about testing this system, see [LaTeX System Testing](#3.1.2). For details about the broader mathematical evaluation pipeline that uses this system, see [Math Evaluation Pipeline](#3.1.4).

## System Architecture

The LaTeX processing system is built on a multi-stage pipeline that transforms raw LaTeX strings into SymPy mathematical objects through lexical analysis, parsing, and semantic conversion.

```mermaid
graph TD
    Input["LaTeX Input String"] --> Preprocessor["LaTeX Preprocessor"]
    Preprocessor --> Lexer["PSLexer (ANTLR Generated)"]
    Lexer --> Tokens["Token Stream"]
    Tokens --> Parser["PSParser (ANTLR Generated)"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Converter["latex2sympy Converter"]
    Converter --> SymPy["SymPy Expression"]
    
    Grammar["PS.g4 Grammar"] --> ANTLR["ANTLR Generator"]
    ANTLR --> Lexer
    ANTLR --> Parser
    
    ErrorListener["MathErrorListener"] --> Lexer
    ErrorListener --> Parser
```

**System Architecture: LaTeX to SymPy Conversion Pipeline**

The system consists of several key components working together to provide robust LaTeX processing capabilities.

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:1-124](), [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:1-50]()

## Parser Generation System

The core parsing infrastructure uses ANTLR (ANother Tool for Language Recognition) to generate lexical analyzers and parsers from a formal grammar specification.

```mermaid
graph LR
    PSG4["PS.g4<br/>Grammar Definition"] --> ANTLR["ANTLR 4<br/>Parser Generator"]
    ANTLR --> PSLexer["PSLexer.py<br/>Token Recognition"]
    ANTLR --> PSParser["PSParser.py<br/>Syntax Analysis"] 
    ANTLR --> Tokens["PS.tokens<br/>Token Definitions"]
    ANTLR --> Interp["PS.interp<br/>Parser Tables"]
    
    PSLexer --> Runtime["ANTLR Python Runtime"]
    PSParser --> Runtime
    Runtime --> latex2sympy["latex2sympy2.py<br/>Semantic Actions"]
```

**Parser Generation: From Grammar to Working Parser**

The grammar file `PS.g4` defines the complete syntax for supported LaTeX constructs, which ANTLR processes to generate efficient lexer and parser implementations.

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:1-620](), [evals/benchmarks/math-evaluation-harness/latex2sympy/gen/PSLexer.interp:1-197]()

## Core Conversion Pipeline

The `latex2sympy` function orchestrates the conversion process through several distinct phases:

| Phase | Component | Purpose |
|-------|-----------|---------|
| Preprocessing | `latex2sympy()` lines 44-86 | Normalize LaTeX input, handle variants |
| Lexical Analysis | `PSLexer` | Convert input to token stream |
| Parsing | `PSParser` | Build abstract syntax tree |
| Semantic Conversion | Converter functions | Transform AST to SymPy objects |
| Post-processing | Variable substitution | Apply variable values |

```mermaid
graph TD
    Start["latex2sympy(sympy_str, variable_values)"] --> Preprocess["LaTeX Preprocessing"]
    Preprocess --> Stream["InputStream(sympy)"]
    Stream --> Lexer["PSLexer(stream)"]
    Lexer --> Tokens["CommonTokenStream(lex)"]
    Tokens --> Parser["PSParser(tokens)"]
    Parser --> MathAST["parser.math()"]
    
    MathAST --> CheckList{"math.relation_list()"}
    CheckList -->|Yes| ListConvert["Convert relation list"]
    CheckList -->|No| SingleConvert["Convert single relation"]
    
    ListConvert --> Result["List of SymPy expressions"]
    SingleConvert --> Result
    
    ErrorListener["MathErrorListener"] --> Lexer
    ErrorListener --> Parser
```

**Conversion Pipeline: From LaTeX String to SymPy Objects**

The conversion process handles both single expressions and lists of mathematical relations, with comprehensive error reporting through the `MathErrorListener` class.

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:44-124](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:126-149]()

## Supported LaTeX Constructs

The system supports a comprehensive range of LaTeX mathematical notation through dedicated conversion functions:

### Basic Operations and Symbols

```mermaid
graph LR
    Arithmetic["Arithmetic<br/>+, -, *, /, ^"] --> BasicOps["convert_add()<br/>convert_mp()"]
    Functions["Functions<br/>sin, cos, log, etc."] --> FuncOps["convert_func()"]
    Symbols["Symbols<br/>Greek letters, variables"] --> AtomOps["convert_atom()"]
    Fractions["Fractions<br/>\\frac{a}{b}"] --> FracOps["convert_frac()"]
    
    BasicOps --> SymPy["SymPy.Add<br/>SymPy.Mul<br/>SymPy.Pow"]
    FuncOps --> SymPy
    AtomOps --> SymPy
    FracOps --> SymPy
```

**Basic LaTeX Constructs: Conversion Mapping**

### Advanced Mathematical Structures

| LaTeX Construct | Grammar Rule | Converter Function | SymPy Output |
|----------------|--------------|-------------------|--------------|
| `\frac{a}{b}` | `frac` | `convert_frac()` | `Mul(a, Pow(b, -1))` |
| `\binom{n}{k}` | `binom` | `convert_binom()` | `binomial(n, k)` |
| `\sqrt[n]{x}` | `func` | `convert_func()` | `Pow(x, Rational(1, n))` |
| `\int f dx` | `func` | `convert_func()` | `Integral(f, x)` |
| `\sum_{i=1}^n` | `func` | `convert_func()` | `Sum(expr, (i, 1, n))` |
| `\lim_{x \to a}` | `func` | `convert_func()` | `Limit(expr, x, a)` |

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:542-620](), [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:542-620]()

## Matrix Processing System

The system provides sophisticated support for matrix operations and transformations:

```mermaid
graph TD
    MatrixInput["Matrix LaTeX Input"] --> MatrixType{"Matrix Type"}
    MatrixType -->|matrix| BasicMatrix["\\begin{matrix}...\\end{matrix}"]
    MatrixType -->|pmatrix| ParenMatrix["\\begin{pmatrix}...\\end{pmatrix}"]
    MatrixType -->|bmatrix| BracketMatrix["\\begin{bmatrix}...\\end{bmatrix}"]
    MatrixType -->|vmatrix| DetMatrix["\\begin{vmatrix}...\\end{vmatrix}"]
    
    BasicMatrix --> Converter["convert_matrix()"]
    ParenMatrix --> Converter
    BracketMatrix --> Converter
    DetMatrix --> DetConverter["convert_det()"]
    
    Converter --> Transform{"Matrix Transformations?"}
    Transform -->|Yes| ElemTransform["convert_elementary_transform()"]
    Transform -->|No| SymPyMatrix["SymPy.Matrix"]
    
    ElemTransform --> Operations["Row/Column Operations<br/>Scale, Swap, Add"]
    Operations --> SymPyMatrix
    
    DetConverter --> SymPyDet["SymPy Determinant"]
```

**Matrix Processing: LaTeX Matrix Types and Transformations**

### Elementary Matrix Operations

The system supports matrix elementary transformations using the `\xrightarrow` notation:

| Operation | LaTeX Syntax | Function | Description |
|-----------|-------------|----------|-------------|
| Row scaling | `\xrightarrow{kr_i}` | `elementary_row_op("n->kn")` | Multiply row i by scalar k |
| Row swap | `\xrightarrow{r_i \leftrightarrow r_j}` | `elementary_row_op("n<->m")` | Swap rows i and j |
| Row addition | `\xrightarrow{r_i + kr_j}` | `elementary_row_op("n->n+km")` | Add k times row j to row i |

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:213-282](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:285-313]()

## Variable Management and Assignment

The system includes sophisticated variable handling for mathematical expressions:

```mermaid
graph LR
    GlobalVars["Global Variables<br/>variances = {}<br/>var = {}"] --> VarOps["Variable Operations"]
    
    VarOps --> Assignment["Assignment<br/>x = value"]
    VarOps --> Substitution["Substitution<br/>expr.subs(var, val)"]
    VarOps --> Solving["Equation Solving<br/>sympy.solve()"]
    
    Assignment --> UpdateGlobal["Update variances dict"]
    Substitution --> ApplyValues["Apply VARIABLE_VALUES"]
    Solving --> MultiSolutions["Generate solution list"]
    
    UpdateGlobal --> SymPyExpr["SymPy Expression"]
    ApplyValues --> SymPyExpr
    MultiSolutions --> SymPyExpr
```

**Variable Management: Assignment and Substitution System**

The variable system supports:
- Global variable storage in `variances` dictionary
- Automatic equation solving for assignments
- Matrix symbol definitions with dimension specification
- Variable substitution in expressions

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:24-42](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:152-206]()

## Error Handling and Diagnostics

The system provides comprehensive error reporting through the `MathErrorListener` class:

```mermaid
graph TD
    ParseError["Parsing Error"] --> ErrorType{"Error Type"}
    ErrorType -->|missing| MissingToken["Missing Token Error"]
    ErrorType -->|no viable| NoViable["No Viable Alternative"]
    ErrorType -->|mismatched| Mismatched["Mismatched Input"]
    ErrorType -->|other| GenericError["Generic Syntax Error"]
    
    MissingToken --> FormatMsg["Format error message"]
    NoViable --> FormatMsg
    Mismatched --> ExpectedTokens["Extract expected tokens"]
    GenericError --> FormatMsg
    
    ExpectedTokens --> FormatMsg
    FormatMsg --> ErrorMarker["Generate position marker"]
    ErrorMarker --> Exception["Raise detailed exception"]
```

**Error Handling: Comprehensive Parse Error Reporting**

The error system provides:
- Precise error location with line and column information
- Context-aware error messages
- Expected token suggestions for syntax errors
- Source code highlighting at error position

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:126-149]()

## Function and Operator Support

The grammar defines extensive support for mathematical functions and operators:

| Category | LaTeX Commands | Grammar Rules |
|----------|----------------|---------------|
| Trigonometric | `\sin`, `\cos`, `\tan`, `\csc`, `\sec`, `\cot` | `func_normal_functions_single_arg` |
| Inverse Trig | `\arcsin`, `\arccos`, `\arctan` | `func_normal_functions_single_arg` |
| Hyperbolic | `\sinh`, `\cosh`, `\tanh` | `func_normal_functions_single_arg` |
| Logarithmic | `\log`, `\ln`, `\exp` | `func_normal_functions_single_arg` |
| Aggregation | `\max`, `\min`, `\gcd`, `\lcm` | `func_normal_functions_multi_arg` |
| Matrix Functions | `\det`, `rank`, `trace`, `nullspace` | `func_operator_names_single_arg` |

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:554-578](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:618-750]()

## Usage Examples and Testing

The system includes comprehensive examples demonstrating various LaTeX constructs:

```mermaid
graph LR
    Examples["Usage Examples"] --> Basic["Basic Arithmetic<br/>sandbox/"]
    Examples --> Matrix["Matrix Operations<br/>matrix.py"]
    Examples --> LinAlg["Linear Algebra<br/>linalg_span.py"]
    
    Basic --> TestArith["x^3, fractions, derivatives"]
    Matrix --> TestMatrix["Matrix types, operations"]
    LinAlg --> TestVectors["Vector spaces, spans"]
    
    TestArith --> Validation["Result Validation"]
    TestMatrix --> Validation
    TestVectors --> Validation
```

**Testing Framework: Example Coverage and Validation**

The sandbox examples demonstrate:
- Basic arithmetic and algebraic expressions
- Matrix construction and elementary operations
- Vector operations and linear algebra constructs
- Integration with SymPy's computational capabilities

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/matrix.py:1-51](), [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_span.py:1-22]()

---

# Page: LaTeX System Testing

# LaTeX System Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py](evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py)

</details>



This document covers the comprehensive testing framework for the LaTeX to SymPy conversion system within the mathematical evaluation harness. The testing infrastructure validates the accuracy and robustness of LaTeX mathematical expression parsing and conversion to SymPy symbolic representations.

For information about the LaTeX processing system implementation, see [LaTeX Processing System](#3.1.1). For details about the broader math evaluation pipeline, see [Math Evaluation Pipeline](#3.1.4).

## Test Framework Architecture

The LaTeX system testing is organized into specialized test modules that validate different aspects of the conversion process:

### Test File Structure

```mermaid
graph TB
    subgraph "Test Suite Organization"
        ALL_GOOD["all_good_test.py<br/>Comprehensive Expression Testing"]
        ATOM_EXPR["atom_expr_test.py<br/>Atomic Expression Testing"]
        VARIABLE["variable_test.py<br/>Variable System Testing"]
        CONTEXT["context.py<br/>Test Utilities & Helpers"]
    end
    
    subgraph "Test Execution Flow"
        PYTEST["pytest Framework"]
        PARAM["pytest_generate_tests()<br/>Parametrized Test Generation"]
        ASSERT["assert_equal()<br/>Assertion Helper"]
        COMPARE["compare()<br/>Comparison Logic"]
    end
    
    subgraph "Test Data Sources"
        GOOD_PAIRS["GOOD_PAIRS<br/>328 Test Cases"]
        SYMBOL_TESTS["Symbol Test Matrix<br/>Subscript/Superscript Combinations"]
        VARIABLE_TESTS["Variable Test Cases<br/>Hash-Based Variable Testing"]
    end
    
    ALL_GOOD --> PYTEST
    ATOM_EXPR --> PYTEST
    VARIABLE --> PYTEST
    
    CONTEXT --> ASSERT
    ASSERT --> COMPARE
    PYTEST --> PARAM
    PARAM --> GOOD_PAIRS
    PARAM --> SYMBOL_TESTS
    PARAM --> VARIABLE_TESTS
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:1-332](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py:1-66](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:1-190](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py:1-98]()

## Test Case Categories

The testing framework validates multiple categories of LaTeX expressions through systematic test case organization:

### Comprehensive Expression Testing

The `TestAllGood` class in `all_good_test.py` contains 328 test cases covering:

| Category | Examples | Test Cases |
|----------|----------|------------|
| Basic Arithmetic | `"0"`, `"1"`, `"5-3"` | 6 cases |
| Fractions | `"\\frac{a}{b}"`, `"\\frac{7}{3}"` | 8 cases |
| Trigonometric | `"\\sin \\theta"`, `"\\cos^2(x)"` | 28 cases |
| Logarithmic | `"\\ln x"`, `"\\log_{2} x"` | 12 cases |
| Calculus | `"\\int x dx"`, `"\\lim_{x \\to 3} a"` | 35 cases |
| Symbols & Variables | `"x_0"`, `"h_\\theta"` | 18 cases |
| Matrices | `"\\begin{matrix}1&2\\\\3&4\\end{matrix}"` | 15 cases |
| Special Values | `"\\infty"`, `"\\pi"`, `"\\$1,000.00"` | 12 cases |

### Atomic Expression Testing

The `atom_expr_test.py` module validates symbol parsing with subscripts and superscripts:

```mermaid
graph TD
    subgraph "Symbol Base Types"
        LETTER["Letter Symbols<br/>x, y, z"]
        GREEK["Greek Letters<br/>\\lambda, \\alpha"]
        ACCENTED["Accented Letters<br/>\\overline{x}"]
    end
    
    subgraph "Subscript Variations"
        SUB_SIMPLE["Simple: _2, _i"]
        SUB_BRACED["Braced: _{23}, _{ij}"]
        SUB_COMPLEX["Complex: _{i,j}, _{x^2}"]
    end
    
    subgraph "Test Matrix Generation"
        PARAMETRIZE["@pytest.mark.parametrize<br/>Cartesian Product Testing"]
        COMBINATIONS["84 Test Combinations<br/>4 Symbol Types × 7 Subscript Types × 3 Expression Types"]
    end
    
    LETTER --> PARAMETRIZE
    GREEK --> PARAMETRIZE
    ACCENTED --> PARAMETRIZE
    SUB_SIMPLE --> PARAMETRIZE
    SUB_BRACED --> PARAMETRIZE
    SUB_COMPLEX --> PARAMETRIZE
    PARAMETRIZE --> COMBINATIONS
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py:7-19](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/atom_expr_test.py:22-66]()

### Variable System Testing

The `variable_test.py` module validates the `\variable{}` LaTeX command functionality:

```mermaid
graph TB
    subgraph "Variable Test Categories"
        BASIC["Basic Variables<br/>\\variable{x}, \\variable{1}"]
        SUBSCRIPT["Subscripted Variables<br/>\\variable{x_y}, \\variable{x_1}"]
        COMPLEX["Complex Variables<br/>\\variable{x\\beta 10_{y\\alpha 20}}"]
        ERROR["Error Cases<br/>\\variable{x_}, \\variable{_x}"]
    end
    
    subgraph "Hash-Based Naming"
        MD5["hashlib.md5()<br/>Content-Based Hashing"]
        UNIQUE["Unique Symbol Names<br/>varname + hash"]
        COLLISION["Collision Prevention<br/>Same Content = Same Hash"]
    end
    
    subgraph "Integration Testing"
        EXPR["Expression Integration<br/>4\\cdot\\variable{x}"]
        FUNC["Function Integration<br/>\\floor(\\variable{x})"]
        MULTI["Multi-Argument Functions<br/>\\gcd(\\variable{x}, \\variable{y})"]
    end
    
    BASIC --> MD5
    SUBSCRIPT --> MD5
    COMPLEX --> MD5
    MD5 --> UNIQUE
    UNIQUE --> COLLISION
    
    BASIC --> EXPR
    SUBSCRIPT --> FUNC
    COMPLEX --> MULTI
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:13-43](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:67-124](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/variable_test.py:144-190]()

## Test Utilities and Helpers

The `context.py` module provides essential testing infrastructure:

### Core Testing Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `assert_equal()` | Main assertion helper | Calls `process_sympy()` and `compare()` |
| `compare()` | Expression comparison logic | Handles symbolic vs literal comparison |
| `process_sympy()` | LaTeX to SymPy conversion | Imported from `latex2sympy.latex2sympy2` |

### Expression Comparison Logic

```mermaid
graph TD
    subgraph "Comparison Strategy"
        SYMBOLIC["Symbolic Comparison<br/>symbolically=True"]
        LITERAL["Literal Comparison<br/>symbolically=False"]
        DECISION["comparison_type"]
    end
    
    subgraph "Symbolic Path"
        SIMPLIFY["simplify(actual - expected) == 0"]
        SYM_PASS["Symbolic Match"]
        SYM_FAIL["Symbolic Mismatch"]
    end
    
    subgraph "Literal Path"
        SREPR["srepr() Tree Comparison"]
        TREE_MATCH["Tree Match"]
        NUMERIC["Numeric Fallback"]
        NUM_MATCH["Numeric Match"]
        LIT_FAIL["Literal Mismatch"]
    end
    
    DECISION --> SYMBOLIC
    DECISION --> LITERAL
    SYMBOLIC --> SIMPLIFY
    SIMPLIFY --> SYM_PASS
    SIMPLIFY --> SYM_FAIL
    
    LITERAL --> SREPR
    SREPR --> TREE_MATCH
    SREPR --> NUMERIC
    NUMERIC --> NUM_MATCH
    NUMERIC --> LIT_FAIL
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py:67-98](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/context.py:4-5]()

## Comprehensive Test Coverage

The testing framework ensures comprehensive coverage across mathematical expression types:

### Expression Type Distribution

```mermaid
graph TB
    subgraph "Basic Operations (15%)"
        ARITHMETIC["Arithmetic<br/>Addition, Subtraction, Multiplication"]
        FRACTIONS["Fractions<br/>\\frac{a}{b}, Mixed Fractions"]
        POWERS["Powers<br/>x^2, x^{3+1}"]
    end
    
    subgraph "Functions (35%)"
        TRIG["Trigonometric<br/>sin, cos, tan, sec, csc"]
        INVERSE["Inverse Functions<br/>arcsin, sinh^{-1}"]
        LOG["Logarithmic<br/>ln, log, log_base"]
        SPECIAL["Special Functions<br/>gcd, lcm, floor, ceil"]
    end
    
    subgraph "Advanced (25%)"
        CALCULUS["Calculus<br/>∫, ∂/∂x, lim, Σ, ∏"]
        MATRICES["Matrices<br/>matrix, pmatrix, bmatrix"]
        RELATIONS["Relations<br/>=, ≠, <, ≤, >, ≥"]
    end
    
    subgraph "Specialized (25%)"
        SYMBOLS["Symbol Systems<br/>Subscripts, Superscripts"]
        VARIABLES["Variables<br/>\\variable{} Command"]
        FORMATTING["Formatting<br/>Currencies, Percentages"]
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:44-328]()

## Parametrized Testing System

The testing framework uses pytest's parametrization for efficient test case management:

### Test Generation Mechanism

```python
def pytest_generate_tests(metafunc):
    metafunc.parametrize("s, eq", metafunc.cls.GOOD_PAIRS)
```

This function automatically generates individual test methods for each test case in the `GOOD_PAIRS` list, enabling:

- **Isolated Test Execution**: Each LaTeX expression is tested independently
- **Detailed Failure Reporting**: Failed cases are identified by specific LaTeX input
- **Parallel Test Execution**: Tests can run concurrently for faster execution
- **Selective Test Running**: Individual cases can be run using pytest filtering

### Test Case Structure

Each test case in `GOOD_PAIRS` follows the pattern:
```python
("latex_string", expected_sympy_expression)
```

For example:
- `("x^2", x**2)` - Basic power notation
- `("\\frac{a}{b}", a / b)` - Fraction notation  
- `("\\sin \\theta", sin(theta))` - Trigonometric function

Sources: [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:38-40](), [evals/benchmarks/math-evaluation-harness/latex2sympy/tests/all_good_test.py:330-332]()

The comprehensive testing framework ensures the LaTeX to SymPy conversion system maintains high accuracy across the full spectrum of mathematical expressions encountered in evaluation tasks.

---

# Page: Math Datasets

# Math Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl](evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gaokao2024_mix/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gaokao2024_mix/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gaokao_math_cloze/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gaokao_math_cloze/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gaokao_math_qa/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gaokao_math_qa/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl](evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/addsub.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/addsub.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/multiarith.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/multiarith.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/singleop.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/singleop.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl](evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/mmlu_stem/test.jsonl](evals/benchmarks/math-evaluation-harness/data/mmlu_stem/test.jsonl)
- [evals/benchmarks/math-evaluation-harness/data/sat_math/test.jsonl](evals/benchmarks/math-evaluation-harness/data/sat_math/test.jsonl)

</details>



This document covers the mathematical datasets used within the SPIRAL evaluation framework for assessing mathematical reasoning capabilities. These datasets span elementary arithmetic through advanced mathematical concepts and are primarily located in the math evaluation harness component.

For information about the evaluation pipeline that processes these datasets, see [Math Evaluation Pipeline](#3.1.4). For details about the LaTeX processing system used with some datasets, see [LaTeX Processing System](#3.1.1).

## Dataset Categories and Organization

The math datasets are organized into several categories based on difficulty level, problem type, and source:

```mermaid
graph TB
    subgraph "Elementary Mathematics"
        MAWPS["MAWPS<br/>Word Problems"]
        ASDiv["ASDiv<br/>Diverse Arithmetic"]
        GSM8K["GSM8K<br/>Grade School Math"]
    end
    
    subgraph "Advanced Mathematics"
        MMLU["MMLU STEM<br/>College Level"]
        MATH_DS["MATH Dataset<br/>Competition Problems"]
    end
    
    subgraph "International Assessments"
        GAOKAO_QA["Gaokao QA<br/>Multiple Choice"]
        GAOKAO_CLOZE["Gaokao Cloze<br/>Fill-in-Blank"]
        GAOKAO_MIX["Gaokao 2024<br/>Mixed Format"]
    end
    
    subgraph "Data Location"
        DATA_DIR["evals/benchmarks/math-evaluation-harness/data/"]
    end
    
    DATA_DIR --> MAWPS
    DATA_DIR --> ASDiv
    DATA_DIR --> GSM8K
    DATA_DIR --> MMLU
    DATA_DIR --> GAOKAO_QA
    DATA_DIR --> GAOKAO_CLOZE
    DATA_DIR --> GAOKAO_MIX
```

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl:1-10](), [evals/benchmarks/math-evaluation-harness/data/asdiv/test.jsonl:1-10](), [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-10]()

## Dataset Schemas and Formats

Different datasets use varying JSON schema formats to represent mathematical problems:

```mermaid
graph LR
    subgraph "Schema Types"
        WORD_PROB["Word Problem Schema<br/>{input, target}"]
        STEP_SOLVE["Step Solution Schema<br/>{question, answer}"]
        MULTI_CHOICE["Multiple Choice Schema<br/>{question, options, label}"]
        MIXED_FORMAT["Mixed Format Schema<br/>{question, answer, choice_answer}"]
    end
    
    subgraph "Datasets"
        MAWPS_DS["MAWPS Variants"]
        GSM8K_DS["GSM8K"]
        MMLU_DS["MMLU STEM"]
        GAOKAO_DS["Gaokao Datasets"]
    end
    
    WORD_PROB --> MAWPS_DS
    STEP_SOLVE --> GSM8K_DS
    MULTI_CHOICE --> MMLU_DS
    MIXED_FORMAT --> GAOKAO_DS
```

### MAWPS Dataset Family

The MAWPS (Math Word Problems) collection includes multiple sub-datasets with different problem complexities:

| Dataset File | Problem Type | Schema Fields | Example Count |
|--------------|--------------|---------------|---------------|
| `singleeq.jsonl` | Single equation | `input`, `target` | 508 |
| `addsub.jsonl` | Addition/subtraction | `input`, `target` | 395 |
| `multiarith.jsonl` | Multi-step arithmetic | `input`, `target` | 600 |
| `singleop.jsonl` | Single operation | `input`, `target` | 562 |

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl:1-50](), [evals/benchmarks/math-evaluation-harness/data/mawps/singleeq.jsonl:1-20]()

### GSM8K Dataset

GSM8K contains grade school math problems with detailed step-by-step solutions:

```json
{
  "question": "Janet's ducks lay 16 eggs per day...",
  "answer": "Janet sells 16 - 3 - 4 = <<16-3-4=9>>9 duck eggs a day.\nShe makes 9 * 2 = $<<9*2=18>>18 every day...",
  "idx": 0
}
```

The `answer` field contains both the reasoning steps and arithmetic calculations with verification markers (`<<calculation>>`).

Sources: [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-10]()

### International Assessment Datasets

The Gaokao datasets represent Chinese national college entrance exam problems:

```mermaid
graph TD
    subgraph "Gaokao Dataset Types"
        QA["gaokao_math_qa<br/>Multiple Choice"]
        CLOZE["gaokao_math_cloze<br/>Fill-in-Blank"]
        MIX2024["gaokao2024_mix<br/>Mixed Format"]
    end
    
    subgraph "Content Features"
        LATEX["LaTeX Mathematical<br/>Expressions"]
        CHINESE["Chinese Language<br/>Text"]
        IMAGES["Image References<br/>(Some Problems)"]
    end
    
    QA --> LATEX
    CLOZE --> LATEX
    MIX2024 --> LATEX
    QA --> CHINESE
    CLOZE --> CHINESE
    MIX2024 --> CHINESE
    MIX2024 --> IMAGES
```

Sources: [evals/benchmarks/math-evaluation-harness/data/gaokao_math_qa/test.jsonl:1-20](), [evals/benchmarks/math-evaluation-harness/data/gaokao_math_cloze/test.jsonl:1-10]()

## Dataset Integration Points

The datasets integrate with the evaluation system through standardized loading and processing:

```mermaid
graph LR
    subgraph "Data Files"
        JSONL_FILES["*.jsonl Files"]
    end
    
    subgraph "Processing Pipeline"
        LOADER["Dataset Loader"]
        PARSER["Answer Parser"]
        EXECUTOR["Code Executor"]
    end
    
    subgraph "Evaluation Components"
        HARNESS["Math Evaluation<br/>Harness"]
        GRADER["Answer Grading<br/>System"]
    end
    
    JSONL_FILES --> LOADER
    LOADER --> PARSER
    PARSER --> EXECUTOR
    EXECUTOR --> HARNESS
    HARNESS --> GRADER
```

### Answer Format Variations

Different datasets require different answer extraction and validation approaches:

| Dataset Type | Answer Format | Validation Method |
|--------------|---------------|-------------------|
| MAWPS | Numeric (`43.0`) | Direct comparison |
| GSM8K | Step-by-step with final number | Extract final number |
| MMLU | Multiple choice index | Index matching |
| Gaokao Cloze | LaTeX expressions | Symbolic comparison |

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/test.jsonl:1-5](), [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-5]()

## Problem Complexity Distribution

The datasets cover a wide range of mathematical complexity:

```mermaid
graph TB
    subgraph "Elementary Level"
        SINGLE_OP["Single Operations<br/>2 + 3 = ?"]
        WORD_BASIC["Basic Word Problems<br/>Simple arithmetic"]
    end
    
    subgraph "Intermediate Level"
        MULTI_STEP["Multi-step Problems<br/>GSM8K style"]
        ALGEBRA["Basic Algebra<br/>Equation solving"]
    end
    
    subgraph "Advanced Level"
        COMPETITION["Competition Math<br/>MATH dataset"]
        COLLEGE["College Level<br/>MMLU STEM"]
        GAOKAO_ADV["Advanced Gaokao<br/>Complex reasoning"]
    end
    
    SINGLE_OP --> MULTI_STEP
    WORD_BASIC --> MULTI_STEP
    MULTI_STEP --> COMPETITION
    ALGEBRA --> COLLEGE
    COMPETITION --> GAOKAO_ADV
    COLLEGE --> GAOKAO_ADV
```

Sources: [evals/benchmarks/math-evaluation-harness/data/mawps/singleop.jsonl:1-10](), [evals/benchmarks/math-evaluation-harness/data/gsm8k/test.jsonl:1-5](), [evals/benchmarks/math-evaluation-harness/data/mmlu_stem/test.jsonl:1-10]()

---

# Page: Math Evaluation Pipeline

# Math Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/math_eval.py](evals/benchmarks/math-evaluation-harness/math_eval.py)
- [evals/benchmarks/math-evaluation-harness/parser.py](evals/benchmarks/math-evaluation-harness/parser.py)
- [evals/benchmarks/math-evaluation-harness/python_executor.py](evals/benchmarks/math-evaluation-harness/python_executor.py)
- [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py](evals/benchmarks/math-evaluation-harness/rm_maj_eval.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/pass_k_utils.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/testing_util.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/testing_util.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource_utils/parser.py](evals/benchmarks/qwq-eval/eval/math_opensource_utils/parser.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource_utils/python_executor.py](evals/benchmarks/qwq-eval/eval/math_opensource_utils/python_executor.py)

</details>



This document covers the comprehensive mathematical reasoning evaluation system that processes model outputs, executes code, and computes accuracy metrics across multiple mathematical datasets. The pipeline handles everything from raw model responses to final evaluation scores.

For information about the LaTeX processing system that converts mathematical expressions to symbolic form, see [LaTeX Processing System](#3.1.1). For details about the mathematical datasets used in evaluation, see [Math Datasets](#3.1.3).

## Overview

The Math Evaluation Pipeline is a multi-stage system that evaluates language models on mathematical reasoning tasks. It supports various prompt types (chain-of-thought, program-aided language modeling, tool-integrated), multiple datasets (GSM8K, MATH, etc.), and different model interfaces (vLLM, HuggingFace, OpenAI).

## Pipeline Architecture

### High-Level Evaluation Flow

```mermaid
graph TD
    INPUT["Input: Math Problems<br/>Dataset Examples"]
    PROMPT["construct_prompt()<br/>Prompt Construction"]
    MODEL["Model Generation<br/>vLLM/HuggingFace"]
    PARSE["parse_question()<br/>extract_answer()<br/>Answer Parsing"]
    EXECUTE["PythonExecutor<br/>Code Execution"]
    GRADE["evaluate()<br/>Grading & Metrics"]
    OUTPUT["Output: Accuracy<br/>Detailed Results"]
    
    INPUT --> PROMPT
    PROMPT --> MODEL
    MODEL --> PARSE
    PARSE --> EXECUTE
    EXECUTE --> GRADE
    GRADE --> OUTPUT
    
    subgraph "Core Components"
        PARSER["parser.py<br/>Answer Extraction"]
        EXECUTOR["python_executor.py<br/>Safe Code Execution"]
        EVALUATOR["evaluate.py<br/>Metric Computation"]
    end
```

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:175-422]()

### Answer Processing Pipeline

```mermaid
graph TD
    RAW["Raw Model Output<br/>Text Response"]
    EXTRACT["extract_answer()<br/>Pattern Matching"]
    CLEAN["strip_string()<br/>Normalization"]
    PARSE["Mathematical<br/>Expression Parsing"]
    EXECUTE["Code Execution<br/>if applicable"]
    RESULT["Final Answer<br/>Normalized Form"]
    
    RAW --> EXTRACT
    EXTRACT --> CLEAN
    CLEAN --> PARSE
    PARSE --> EXECUTE
    EXECUTE --> RESULT
    
    subgraph "Parsing Functions"
        BOXED["find_box()<br/>\\boxed{} extraction"]
        CHOICE["choice_answer_clean()<br/>Multiple choice"]
        NUMERIC["Numeric extraction<br/>Regex patterns"]
    end
    
    EXTRACT --> BOXED
    EXTRACT --> CHOICE
    EXTRACT --> NUMERIC
```

Sources: [evals/benchmarks/math-evaluation-harness/parser.py:499-574]()

## Core Components

### Math Evaluation Orchestrator

The `math_eval.py` script serves as the main orchestrator that coordinates the entire evaluation process:

| Component | Function | Purpose |
|-----------|----------|---------|
| `parse_args()` | Argument parsing | Configure evaluation parameters |
| `setup()` | Model initialization | Load and configure language models |
| `main()` | Evaluation execution | Process dataset and compute metrics |
| `prepare_data()` | Data preprocessing | Load and filter evaluation samples |

The main evaluation loop processes each example through multiple stages:
1. Question parsing and prompt construction
2. Model generation with configured parameters
3. Multi-turn interaction for tool-integrated prompts
4. Answer extraction and code execution
5. Metric computation and result aggregation

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:175-422]()

### Answer Parsing System

The parsing system handles diverse mathematical expression formats and model output patterns:

```mermaid
graph TD
    OUTPUT["Model Output<br/>Raw Text"]
    CLASSIFY["Pattern Classification"]
    BOXED["Boxed Answer<br/>\\boxed{answer}"]
    FINAL["Final Answer<br/>final answer is X"]
    NUMERIC["Last Number<br/>Regex extraction"]
    CHOICE["Multiple Choice<br/>A, B, C, D, E"]
    
    OUTPUT --> CLASSIFY
    CLASSIFY --> BOXED
    CLASSIFY --> FINAL
    CLASSIFY --> NUMERIC
    CLASSIFY --> CHOICE
    
    subgraph "Processing Functions"
        STRIP["strip_string()<br/>Normalization"]
        CLEAN["clean_units()<br/>Unit removal"]
        CONVERT["convert_word_number()<br/>Text to number"]
    end
    
    BOXED --> STRIP
    FINAL --> STRIP
    NUMERIC --> STRIP
    CHOICE --> CLEAN
    STRIP --> CONVERT
```

The `extract_answer()` function implements a hierarchical approach:
- First checks for specific patterns like "boxed" or "final answer is"
- Falls back to extracting the last number in the response
- Handles multiple choice questions with letter extraction
- Normalizes mathematical expressions using `strip_string()`

Sources: [evals/benchmarks/math-evaluation-harness/parser.py:499-574]()

### Safe Code Execution

The `PythonExecutor` class provides secure execution of model-generated Python code:

```mermaid
graph TD
    CODE["Python Code<br/>Generated by Model"]
    RUNTIME["GenericRuntime<br/>Execution Environment"]
    TIMEOUT["Timeout Control<br/>Signal handling"]
    CAPTURE["Output Capture<br/>stdout/result"]
    RESULT["Execution Result<br/>Success/Error"]
    
    CODE --> RUNTIME
    RUNTIME --> TIMEOUT
    TIMEOUT --> CAPTURE
    CAPTURE --> RESULT
    
    subgraph "Safety Measures"
        SANDBOX["Process Isolation<br/>ProcessPool"]
        RESTRICT["Input Restrictions<br/>Regex filtering"]
        LIMIT["Resource Limits<br/>Memory/Time"]
    end
    
    RUNTIME --> SANDBOX
    RUNTIME --> RESTRICT
    RUNTIME --> LIMIT
```

The executor supports multiple execution modes:
- **stdout capture**: For programs that print results
- **expression evaluation**: For single expressions  
- **symbol extraction**: For accessing specific variables
- **auto mode**: Automatically determines execution strategy

Sources: [evals/benchmarks/math-evaluation-harness/python_executor.py:78-203]()

### Ground Truth Processing

The system handles diverse dataset formats through unified parsing:

```mermaid
graph TD
    DATASET["Dataset Example<br/>Various formats"]
    PARSE["parse_ground_truth()<br/>Format detection"]
    
    GSM8K["GSM8K<br/>answer.split('####')"]
    MATH["MATH<br/>solution extraction"]
    ASDIV["ASDiv<br/>formula processing"]
    MMLU["MMLU<br/>choice mapping"]
    
    DATASET --> PARSE
    PARSE --> GSM8K
    PARSE --> MATH
    PARSE --> ASDIV
    PARSE --> MMLU
    
    subgraph "Normalization"
        STRIP["strip_string()<br/>Text cleaning"]
        EXTRACT["extract_answer()<br/>Answer extraction"]
    end
    
    GSM8K --> STRIP
    MATH --> EXTRACT
    ASDIV --> STRIP
    MMLU --> STRIP
```

The `parse_ground_truth()` function handles dataset-specific formats:
- **GSM8K**: Splits on "####" separator
- **MATH**: Extracts from solution field
- **Multiple choice**: Maps indices to letters
- **Tabular**: Handles table-based questions

Sources: [evals/benchmarks/math-evaluation-harness/parser.py:579-657]()

## Evaluation Metrics

### Basic Accuracy Computation

The system computes accuracy by comparing normalized predictions with ground truth:

```mermaid
graph TD
    PRED["Model Prediction<br/>Normalized"]
    GT["Ground Truth<br/>Normalized"]
    COMPARE["Comparison<br/>Exact/Symbolic"]
    ACCURACY["Accuracy Score<br/>Percentage"]
    
    PRED --> COMPARE
    GT --> COMPARE
    COMPARE --> ACCURACY
    
    subgraph "Comparison Methods"
        EXACT["Exact Match<br/>String equality"]
        SYMBOLIC["Symbolic Match<br/>Mathematical equality"]
        NUMERIC["Numeric Match<br/>Floating point"]
    end
    
    COMPARE --> EXACT
    COMPARE --> SYMBOLIC
    COMPARE --> NUMERIC
```

Sources: [evals/benchmarks/math-evaluation-harness/evaluate.py]()

### Advanced Metrics

For multi-sample evaluation, the system supports:

| Metric | Description | Implementation |
|--------|-------------|----------------|
| `maj@k` | Majority voting across k samples | `eval_maj_k_metrics()` |
| `rm@k` | Reward model ranking | `eval_rm_k_metrics()` |
| `pass@k` | Pass rate estimation | `estimate_pass_at_k()` |

The majority voting system groups semantically equivalent answers:
- Groups answers by exact string match or symbolic equivalence
- Selects the most frequent answer as the final prediction
- Handles tie-breaking through deterministic ordering

Sources: [evals/benchmarks/math-evaluation-harness/rm_maj_eval.py:77-103]()

## Code Testing Framework

For programming-based evaluations, the system includes comprehensive testing utilities:

```mermaid
graph TD
    SOLUTION["Generated Code<br/>Function/Script"]
    CLASSIFY["Code Classification<br/>call_based vs stdio"]
    COMPILE["compile_code()<br/>Safe compilation"]
    EXECUTE["Test Execution<br/>Input/Output"]
    GRADE["Grading<br/>Correctness"]
    
    SOLUTION --> CLASSIFY
    CLASSIFY --> COMPILE
    COMPILE --> EXECUTE
    EXECUTE --> GRADE
    
    subgraph "Testing Types"
        CALL["grade_call_based()<br/>Function calls"]
        STDIO["grade_stdio()<br/>Standard I/O"]
    end
    
    CLASSIFY --> CALL
    CLASSIFY --> STDIO
    
    subgraph "Safety"
        TIMEOUT["Timeout Control<br/>Signal handling"]
        SANDBOX["Process Isolation<br/>Resource limits"]
        GUARD["reliability_guard()<br/>System protection"]
    end
    
    EXECUTE --> TIMEOUT
    EXECUTE --> SANDBOX
    EXECUTE --> GUARD
```

The testing framework handles:
- **Function-based solutions**: Direct function calls with JSON inputs
- **Script-based solutions**: Standard input/output interaction
- **Floating point comparison**: Decimal precision handling
- **Timeout management**: Prevents infinite loops and resource exhaustion

Sources: [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/testing_util.py:385-464]()

## Integration Points

### Model Interface Integration

The pipeline integrates with multiple model serving systems:

```mermaid
graph TD
    INTERFACE["Model Interface<br/>Abstraction Layer"]
    VLLM["vLLM Server<br/>Local models"]
    HF["HuggingFace<br/>Transformers"]
    API["OpenAI API<br/>External models"]
    
    INTERFACE --> VLLM
    INTERFACE --> HF
    INTERFACE --> API
    
    subgraph "Configuration"
        PARAMS["SamplingParams<br/>Temperature, top_p"]
        TEMPLATE["Chat Template<br/>Conversation format"]
        BATCH["Batch Processing<br/>Parallel generation"]
    end
    
    VLLM --> PARAMS
    HF --> TEMPLATE
    API --> BATCH
```

The system supports:
- **vLLM**: High-throughput inference with tensor parallelism
- **HuggingFace**: Direct model loading and generation
- **API services**: OpenAI-compatible endpoints
- **Chat templates**: Conversation formatting for instruction-tuned models

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:129-148]()

### Dataset Loading Integration

The pipeline connects with the dataset loading system to process various mathematical benchmarks:

```mermaid
graph TD
    LOADER["load_data()<br/>Dataset Loading"]
    SAMPLES["Dataset Samples<br/>Question/Answer pairs"]
    PROCESS["Sample Processing<br/>Filtering & Shuffling"]
    EVALUATE["Evaluation Loop<br/>Batch processing"]
    
    LOADER --> SAMPLES
    SAMPLES --> PROCESS
    PROCESS --> EVALUATE
    
    subgraph "Dataset Types"
        GSM8K["GSM8K<br/>Grade school math"]
        MATH["MATH<br/>Competition problems"]
        CUSTOM["Custom datasets<br/>Various formats"]
    end
    
    LOADER --> GSM8K
    LOADER --> MATH
    LOADER --> CUSTOM
```

The integration handles:
- **Batch processing**: Configurable sample sizes and ranges
- **Shuffling**: Random ordering for unbiased evaluation
- **Filtering**: Skip already processed samples
- **Deduplication**: Remove duplicate samples by index

Sources: [evals/benchmarks/math-evaluation-harness/math_eval.py:59-104]()

---

# Page: Game Evaluation

# Game Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/game/collectors/vllm_collector.py](evals/game/collectors/vllm_collector.py)
- [evals/game/eval.py](evals/game/eval.py)
- [evals/game/inference/vllm.py](evals/game/inference/vllm.py)
- [evals/game/run.sh](evals/game/run.sh)
- [run.sh](run.sh)

</details>



## Purpose and Scope

The Game Evaluation system assesses model performance on strategic reasoning tasks by having models play competitive zero-sum games against various opponents. This system evaluates models' ability to understand game rules, develop winning strategies, and adapt to different opponents across multiple game environments.

For mathematical reasoning evaluation, see [Mathematical Evaluation](#3.1). For the core self-play training system that generates the models being evaluated, see [SPIRAL Training System](#2).

## System Architecture

The game evaluation system consists of several interconnected components that orchestrate model inference, game execution, and data collection:

### Game Evaluation Architecture

```mermaid
graph TB
    subgraph "Evaluation Orchestration"
        run_sh["run.sh<br/>Shell Script"]
        eval_py["eval.py<br/>Main Evaluation Script"]
        run_sh --> eval_py
    end
    
    subgraph "Game Infrastructure"
        vllm_collector["VLLMCollector<br/>Main Orchestrator"]
        game_envs["Game Environments<br/>TextArena Integration"]
        eval_py --> vllm_collector
        vllm_collector --> game_envs
    end
    
    subgraph "Model Serving"
        vllm_server_mgr["VLLMServerManager<br/>Server Management"]
        vllm_clients["VLLMInferenceClient[]<br/>Model Clients"]
        vllm_collector --> vllm_server_mgr
        vllm_server_mgr --> vllm_clients
    end
    
    subgraph "Game Environments"
        tictactoe["TicTacToe-v0"]
        kuhn["KuhnPoker-v1"]
        nim["Nim-v0"]
        liars["LiarsDice-v1"]
        game_envs --> tictactoe
        game_envs --> kuhn
        game_envs --> nim
        game_envs --> liars
    end
    
    subgraph "Opponent Types"
        random_agent["RandomAgent"]
        local_models["Local Models<br/>via VLLM"]
        openrouter["OpenRouter API<br/>External Models"]
        vllm_collector --> random_agent
        vllm_collector --> local_models
        vllm_collector --> openrouter
    end
    
    subgraph "Data Collection"
        csv_manager["CSVManagerData<br/>Episode Logging"]
        wandb_integration["WandB Integration<br/>Experiment Tracking"]
        vllm_collector --> csv_manager
        vllm_collector --> wandb_integration
    end
```

Sources: [evals/game/collectors/vllm_collector.py:1-328](), [evals/game/eval.py:1-197](), [evals/game/run.sh:1-124]()

### VLLM Infrastructure

```mermaid
graph TB
    subgraph "Model Server Management"
        server_mgr["VLLMServerManager<br/>start_servers()"]
        gpu_allocation["GPU Allocation<br/>tensor_parallel_size"]
        port_management["Port Management<br/>base_port + offset"]
        server_mgr --> gpu_allocation
        server_mgr --> port_management
    end
    
    subgraph "Server Processes"
        server1["VLLM Server 1<br/>Port 8000"]
        server2["VLLM Server 2<br/>Port 8100"]
        serverN["VLLM Server N<br/>Port 8000+N*100"]
        gpu_allocation --> server1
        gpu_allocation --> server2
        gpu_allocation --> serverN
    end
    
    subgraph "Client Pool"
        client1["VLLMInferenceClient<br/>localhost:8000"]
        client2["VLLMInferenceClient<br/>localhost:8100"]
        clientN["VLLMInferenceClient<br/>localhost:8000+N*100"]
        server1 --> client1
        server2 --> client2
        serverN --> clientN
    end
    
    subgraph "Load Balancing"
        episode_routing["Episode Routing<br/>episode_id % num_clients"]
        client_selection["_get_vllm_client()"]
        episode_routing --> client_selection
        client_selection --> client1
        client_selection --> client2
        client_selection --> clientN
    end
    
    subgraph "Text Generation"
        prompt_formatting["Prompt Formatting<br/>format_qwen3_observation()"]
        vllm_completion["VLLM Completion API<br/>/v1/completions"]
        answer_extraction["Answer Extraction<br/>extract_boxed_answer()"]
        prompt_formatting --> vllm_completion
        vllm_completion --> answer_extraction
    end
    
    client_selection --> prompt_formatting
```

Sources: [evals/game/inference/vllm.py:145-347](), [evals/game/collectors/vllm_collector.py:110-161]()

## Game Environments

The system supports multiple game environments, each with specific configuration requirements:

| Environment | LLM Wrapper | Chat Format | Description |
|-------------|-------------|-------------|-------------|
| `TicTacToe-v0` | False | False | Grid-based strategy game |
| `KuhnPoker-v1` | True | False | Simplified poker variant |
| `Nim-v0` | False | False | Mathematical strategy game |
| `LiarsDice-v1` | True | False | Bluffing and deduction game |
| `DontSayIt-v1` | True | True | Communication restriction game |
| `TwentyQuestions-v0` | True | True | Question-answer guessing game |

The `USE_LLM_WRAPPER` and `IS_CHAT` dictionaries in `VLLMCollector` configure how each environment integrates with language models.

Sources: [evals/game/collectors/vllm_collector.py:22-50]()

### Environment Integration

```mermaid
graph TB
    subgraph "Environment Creation"
        make_env["make_env(env_id)<br/>spiral.envs"]
        llm_wrapper["LLM Observation Wrapper<br/>USE_LLM_WRAPPER[env_id]"]
        textarena_env["TextArena Environment<br/>ta.Env"]
        make_env --> llm_wrapper
        llm_wrapper --> textarena_env
    end
    
    subgraph "Game Loop"
        env_reset["env.reset(num_players=2)"]
        get_obs["env.get_observation()"]
        model_inference["Model Inference<br/>generate_text()"]
        env_step["env.step(action)"]
        env_close["env.close()"]
        env_reset --> get_obs
        get_obs --> model_inference
        model_inference --> env_step
        env_step --> get_obs
        env_step --> env_close
    end
    
    subgraph "Player Assignment"
        random_assignment["Random Role Assignment<br/>agent_idx = random() < 0.5"]
        agent_mapping["Agent Mapping<br/>agents[agent_idx] = target_client"]
        model_mapping["Model Mapping<br/>models[agent_idx] = model_name"]
        random_assignment --> agent_mapping
        random_assignment --> model_mapping
    end
    
    textarena_env --> env_reset
    agent_mapping --> model_inference
```

Sources: [evals/game/collectors/vllm_collector.py:105-108](), [evals/game/collectors/vllm_collector.py:196-253]()

## Model Infrastructure

### Model Types and Routing

The system supports three types of model agents:

1. **Local Models**: Served via VLLM servers, identified by checkpoint paths
2. **External Models**: Accessed via OpenRouter API 
3. **Random Agents**: Baseline agents for comparison

```mermaid
graph TB
    subgraph "Model Type Detection"
        openrouter_check["get_openrouter_model_ids()<br/>OpenRouter API"]
        model_classification["Model Classification"]
        openrouter_check --> model_classification
    end
    
    subgraph "Agent Creation"
        local_model["Local Model<br/>checkpoint_path in paths"]
        external_model["External Model<br/>OpenRouterAgent"]
        random_model["Random Model<br/>RandomAgent"]
        model_classification --> local_model
        model_classification --> external_model
        model_classification --> random_model
    end
    
    subgraph "Client Selection"
        vllm_client["VLLMInferenceClient<br/>_get_vllm_client()"]
        openrouter_client["OpenRouterAgent<br/>ta.agents"]
        random_client["RandomAgent<br/>spiral.agents"]
        local_model --> vllm_client
        external_model --> openrouter_client
        random_model --> random_client
    end
    
    subgraph "Inference Routing"
        inference_type["Inference Type Check<br/>isinstance(model, VLLMInferenceClient)"]
        vllm_generation["VLLM Generation<br/>generate_text()"]
        direct_call["Direct Call<br/>model(observation)"]
        inference_type --> vllm_generation
        inference_type --> direct_call
    end
    
    vllm_client --> inference_type
    openrouter_client --> inference_type
    random_client --> inference_type
```

Sources: [evals/game/collectors/vllm_collector.py:53-56](), [evals/game/collectors/vllm_collector.py:180-230]()

### Prompt Formatting

Different model architectures require specific prompt formatting:

```mermaid
graph TB
    subgraph "Model Detection"
        model_check["Model Name Check<br/>'qwen3' in model_name.lower()"]
        chat_check["Chat Format Check<br/>IS_CHAT[env_id]"]
        model_check --> chat_check
    end
    
    subgraph "Qwen3 Formatting"
        qwen3_base["format_qwen3_observation()<br/>Game instructions + reasoning"]
        qwen3_chat["format_qwen3_chat_observation()<br/>Chat format + privacy note"]
        chat_check --> qwen3_base
        chat_check --> qwen3_chat
    end
    
    subgraph "Generic Formatting"
        generic_format["format_observation()<br/>Standard game prompt"]
        model_check --> generic_format
    end
    
    subgraph "Common Elements"
        system_prompt["System Prompt<br/>STANDARD_GAME_PROMPT"]
        boxed_format["Boxed Answer Format<br/>\\boxed{answer}"]
        reasoning_instruction["Step-by-step Reasoning<br/>Please reason step by step"]
        system_prompt --> qwen3_base
        system_prompt --> qwen3_chat
        system_prompt --> generic_format
        boxed_format --> qwen3_base
        boxed_format --> qwen3_chat
        reasoning_instruction --> qwen3_base
        reasoning_instruction --> qwen3_chat
    end
```

Sources: [evals/game/inference/vllm.py:48-69](), [evals/game/inference/vllm.py:80-86]()

## Data Collection and Analysis

### Episode Data Structure

Each game episode generates comprehensive data for analysis:

```mermaid
graph TB
    subgraph "Episode Execution"
        episode_start["Episode Start<br/>t0 = time.time()"]
        step_loop["Game Step Loop<br/>while not done"]
        episode_end["Episode End<br/>t1 = time.time()"]
        episode_start --> step_loop
        step_loop --> episode_end
    end
    
    subgraph "Step Data Collection"
        step_data["Step Data Dictionary"]
        episode_id["episode_id"]
        env_id["env_id"]
        model_name["model_name"]
        player_id["player_id"]
        observation["observation"]
        formatted_obs["formatted_observation"]
        reasoning["reasoning"]
        action["action"]
        step_count["step"]
        
        step_data --> episode_id
        step_data --> env_id
        step_data --> model_name
        step_data --> player_id
        step_data --> observation
        step_data --> formatted_obs
        step_data --> reasoning
        step_data --> action
        step_data --> step_count
    end
    
    subgraph "Episode Summary"
        rewards["Game Rewards<br/>env.close()"]
        outcome["Model Outcome<br/>win/loss/draw"]
        completion["Completion Status<br/>complete/invalid"]
        duration["Episode Duration<br/>t1 - t0"]
        rewards --> outcome
        rewards --> completion
        episode_end --> duration
    end
    
    subgraph "Data Storage"
        csv_manager["CSVManagerData<br/>add_episode()"]
        wandb_logging["WandB Logging<br/>experiment tracking"]
        step_data --> csv_manager
        outcome --> csv_manager
        completion --> csv_manager
        duration --> csv_manager
        csv_manager --> wandb_logging
    end
    
    step_loop --> step_data
    episode_end --> rewards
```

Sources: [evals/game/collectors/vllm_collector.py:232-304]()

### Parallel Execution

The system uses concurrent execution to maximize throughput:

```mermaid
graph TB
    subgraph "Parallel Configuration"
        thread_pool["ThreadPoolExecutor<br/>max_workers=512"]
        episode_distribution["Episode Distribution<br/>per env_id x opponent"]
        thread_pool --> episode_distribution
    end
    
    subgraph "Episode Scheduling"
        futures_creation["Future Creation<br/>executor.submit(run_episode)"]
        progress_tracking["Progress Tracking<br/>tqdm progress bar"]
        futures_creation --> progress_tracking
    end
    
    subgraph "Load Balancing"
        client_rotation["Client Rotation<br/>episode_id % num_clients"]
        gpu_distribution["GPU Distribution<br/>across VLLM servers"]
        client_rotation --> gpu_distribution
    end
    
    subgraph "Resource Management"
        context_manager["Context Manager<br/>with VLLMCollector"]
        server_lifecycle["Server Lifecycle<br/>__enter__ / __exit__"]
        cleanup["Resource Cleanup<br/>stop_servers()"]
        context_manager --> server_lifecycle
        server_lifecycle --> cleanup
    end
    
    episode_distribution --> futures_creation
    client_rotation --> thread_pool
    context_manager --> thread_pool
```

Sources: [evals/game/collectors/vllm_collector.py:309-327](), [evals/game/collectors/vllm_collector.py:110-154]()

## Usage and Configuration

### Command Line Interface

The evaluation system is primarily accessed through shell scripts and command-line arguments:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to model checkpoint or HF model name | Required |
| `--opponents` | List of opponent models | `["google/gemini-2.0-flash-001"]` |
| `--env-ids` | Game environments to evaluate | Required |
| `--episodes` | Number of episodes per environment/opponent | Required |
| `--gpus` | GPU indices for VLLM servers | `"0,1"` |
| `--temperature` | Generation temperature | `0.7` |
| `--top-p` | Generation top-p | `0.9` |
| `--max-workers` | Parallel episode workers | `512` |

### Configuration Files

The system uses configuration dictionaries for environment-specific settings:

- `USE_LLM_WRAPPER`: Determines whether to use LLM observation wrappers
- `IS_CHAT`: Specifies whether the environment uses chat format
- Environment-specific prompt templates and formatting rules

### Integration with Training

The game evaluation system integrates with the main SPIRAL training pipeline through shared environment definitions and evaluation callbacks during training.

Sources: [evals/game/eval.py:8-119](), [evals/game/run.sh:14-51](), [run.sh:25-68]()

---

# Page: Game Evaluation Infrastructure

# Game Evaluation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/game/__init__.py](evals/game/__init__.py)
- [evals/game/collectors/__init__.py](evals/game/collectors/__init__.py)
- [evals/game/collectors/vllm_collector.py](evals/game/collectors/vllm_collector.py)
- [evals/game/inference/__init__.py](evals/game/inference/__init__.py)
- [evals/game/inference/vllm.py](evals/game/inference/vllm.py)
- [evals/game/utils/__init__.py](evals/game/utils/__init__.py)
- [evals/game/utils/csv_manager.py](evals/game/utils/csv_manager.py)

</details>



## Purpose and Scope

This document covers the infrastructure for evaluating language models through strategic game-playing scenarios. The Game Evaluation Infrastructure orchestrates multi-agent games, manages model inference through VLLM servers, and collects comprehensive episode data for analysis. 

For information about the mathematical evaluation systems, see [Mathematical Evaluation](#3.1). For broader evaluation framework integration, see [Benchmarking Frameworks](#3.3).

## Architecture Overview

The game evaluation infrastructure consists of three primary components that work together to facilitate automated game-playing between AI agents:

### Core Components Overview

```mermaid
graph TD
    subgraph "Game Evaluation Infrastructure"
        VLLMCollector["VLLMCollector<br/>Main Orchestrator"]
        VLLMServerManager["VLLMServerManager<br/>Server Management"]
        VLLMInferenceClient["VLLMInferenceClient<br/>Model Interface"]
        CSVManagerData["CSVManagerData<br/>Data Collection"]
    end
    
    subgraph "Game Environments"
        KuhnPoker["KuhnPoker-v1"]
        LiarsDice["LiarsDice-v1"] 
        TicTacToe["TicTacToe-v0"]
        Nim["Nim-v0"]
    end
    
    subgraph "Model Sources"
        LocalModels["Local VLLM Models"]
        OpenRouter["OpenRouter API"]
        RandomAgent["RandomAgent"]
    end
    
    subgraph "Data Output"
        EpisodeCSV["Episode Data CSV"]
        InfoCSV["Episode Info CSV"]
        WandBLogs["Weights & Biases"]
    end
    
    VLLMCollector --> VLLMServerManager
    VLLMCollector --> VLLMInferenceClient
    VLLMCollector --> CSVManagerData
    
    VLLMCollector --> KuhnPoker
    VLLMCollector --> LiarsDice
    VLLMCollector --> TicTacToe
    VLLMCollector --> Nim
    
    VLLMInferenceClient --> LocalModels
    VLLMCollector --> OpenRouter
    VLLMCollector --> RandomAgent
    
    CSVManagerData --> EpisodeCSV
    CSVManagerData --> InfoCSV
    VLLMCollector --> WandBLogs
```

Sources: [evals/game/collectors/vllm_collector.py:1-328](), [evals/game/inference/vllm.py:1-347](), [evals/game/utils/csv_manager.py:1-130]()

## VLLMCollector

The `VLLMCollector` class serves as the main orchestrator for game evaluation campaigns. It manages the entire evaluation pipeline from server startup to data collection.

### Initialization and Configuration

The collector supports extensive configuration for distributed evaluation:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `env_ids` | `List[str]` | Game environments to evaluate |
| `checkpoint_paths` | `List[str]` | Model checkpoints to serve |
| `output_dir` | `str` | Directory for CSV output |
| `max_workers` | `int` | Parallel episode execution |
| `tensor_parallel_size` | `int` | GPU parallelism per model |
| `vllm_max_num_seq` | `int` | Maximum concurrent sequences |

### Game Environment Configuration

The collector maintains configuration dictionaries for different game types:

```mermaid
graph LR
    subgraph "Game Configuration"
        USE_LLM_WRAPPER["USE_LLM_WRAPPER<br/>Dict[str, bool]"]
        IS_CHAT["IS_CHAT<br/>Dict[str, bool]"]
    end
    
    subgraph "Supported Games"
        KuhnPoker["KuhnPoker-v1<br/>LLM: True, Chat: False"]
        LiarsDice["LiarsDice-v1<br/>LLM: True, Chat: False"]
        TicTacToe["TicTacToe-v0<br/>LLM: False, Chat: False"]
        TwentyQuestions["TwentyQuestions-v0<br/>LLM: True, Chat: True"]
        SimpleNegotiation["SimpleNegotiation-v1<br/>LLM: True, Chat: True"]
    end
    
    USE_LLM_WRAPPER --> KuhnPoker
    USE_LLM_WRAPPER --> LiarsDice
    USE_LLM_WRAPPER --> TicTacToe
    USE_LLM_WRAPPER --> TwentyQuestions
    USE_LLM_WRAPPER --> SimpleNegotiation
    
    IS_CHAT --> KuhnPoker
    IS_CHAT --> LiarsDice
    IS_CHAT --> TicTacToe
    IS_CHAT --> TwentyQuestions
    IS_CHAT --> SimpleNegotiation
```

Sources: [evals/game/collectors/vllm_collector.py:22-50]()

### Context Management and Server Lifecycle

The collector implements context manager protocols for automatic resource management:

```mermaid
sequenceDiagram
    participant Client as "VLLMCollector"
    participant ServerMgr as "VLLMServerManager"
    participant VLLMServer as "VLLM Server Process"
    
    Client->>+ServerMgr: __enter__() - Start servers
    ServerMgr->>+VLLMServer: Launch server processes
    VLLMServer-->>ServerMgr: Health check ready
    ServerMgr-->>Client: Clients initialized
    
    Client->>Client: evaluate() - Run episodes
    
    Client->>+ServerMgr: __exit__() - Cleanup
    ServerMgr->>VLLMServer: Terminate processes
    VLLMServer-->>ServerMgr: Process stopped
    ServerMgr-->>-Client: Cleanup complete
```

Sources: [evals/game/collectors/vllm_collector.py:110-154]()

## VLLMServerManager

The `VLLMServerManager` handles the lifecycle and configuration of distributed VLLM server processes across multiple GPUs.

### Server Distribution Strategy

The server manager implements intelligent GPU allocation for multiple model checkpoints:

```mermaid
graph TD
    subgraph "GPU Allocation Strategy"
        GPUPool["Available GPUs<br/>[0,1,2,3,4,5,6,7]"]
        TensorParallel["tensor_parallel_size=2"]
        ModelCount["2 Models"]
    end
    
    subgraph "Server Assignment"
        Model1["Model 1<br/>GPUs: [0,1,2,3]<br/>Servers: 2"]
        Model2["Model 2<br/>GPUs: [4,5,6,7]<br/>Servers: 2"]
    end
    
    subgraph "Server Processes"
        Server1["Server 1<br/>Port: 8000<br/>GPUs: [0,1]"]
        Server2["Server 2<br/>Port: 8001<br/>GPUs: [2,3]"]
        Server3["Server 3<br/>Port: 8100<br/>GPUs: [4,5]"]
        Server4["Server 4<br/>Port: 8101<br/>GPUs: [6,7]"]
    end
    
    GPUPool --> Model1
    GPUPool --> Model2
    
    Model1 --> Server1
    Model1 --> Server2
    Model2 --> Server3
    Model2 --> Server4
```

Sources: [evals/game/inference/vllm.py:169-181](), [evals/game/collectors/vllm_collector.py:113-147]()

### Server Startup and Verification

The manager uses concurrent server startup with health checking:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant ThreadPool as "ThreadPoolExecutor"
    participant Server as "Server Process"
    participant Health as "Health Check"
    
    Main->>ThreadPool: Submit server start tasks
    
    par Server 1
        ThreadPool->>Server: Start vllm serve process
        Server->>Health: Health endpoint ready
    and Server 2
        ThreadPool->>Server: Start vllm serve process  
        Server->>Health: Health endpoint ready
    and Server N
        ThreadPool->>Server: Start vllm serve process
        Server->>Health: Health endpoint ready
    end
    
    Health-->>ThreadPool: All servers healthy
    ThreadPool-->>Main: Server startup complete
```

Sources: [evals/game/inference/vllm.py:173-280](), [evals/game/inference/vllm.py:281-305]()

## VLLMInferenceClient

The `VLLMInferenceClient` provides a unified interface for model inference, handling prompt formatting and response parsing.

### Prompt Formatting Strategies

The client supports different prompt formatting approaches based on model architecture:

| Model Type | Formatting Method | Chat Support |
|------------|------------------|--------------|
| Default | `format_observation()` | No |
| Qwen3 | `format_qwen3_observation()` | Yes |
| Qwen3 Chat | `format_qwen3_chat_observation()` | Yes |

### Response Processing Pipeline

```mermaid
graph LR
    subgraph "Response Processing"
        RawResponse["Raw Model Response"]
        ThinkExtraction["Extract <think> tags"]
        AnswerExtraction["Extract <answer> tags"]
        BoxedExtraction["Extract \\boxed{} content"]
        FinalAnswer["Final Action"]
    end
    
    RawResponse --> ThinkExtraction
    RawResponse --> AnswerExtraction
    RawResponse --> BoxedExtraction
    
    ThinkExtraction --> FinalAnswer
    AnswerExtraction --> FinalAnswer
    BoxedExtraction --> FinalAnswer
```

Sources: [evals/game/inference/vllm.py:118-142]()

## CSVManagerData

The `CSVManagerData` class provides thread-safe data collection and storage for game episodes using producer-consumer pattern.

### Thread-Safe Data Collection Architecture

```mermaid
graph TD
    subgraph "Data Collection Architecture"
        MainThreads["Episode Collection Threads"]
        EpisodeQueue["Episode Data Queue"]
        InfoQueue["Episode Info Queue"]
        WriterThread1["CSV Writer Thread"]
        WriterThread2["Info Writer Thread"]
        
        MainThreads --> EpisodeQueue
        MainThreads --> InfoQueue
        EpisodeQueue --> WriterThread1
        InfoQueue --> WriterThread2
        
        WriterThread1 --> EpisodeCSV["episode_data.csv"]
        WriterThread2 --> InfoCSV["episode_info.csv"]
    end
    
    subgraph "CSV Schema"
        EpisodeSchema["episode_id, env_id, model_name,<br/>player_id, observation,<br/>formatted_observation, reasoning,<br/>action, step, full_length, final_reward"]
        InfoSchema["env_type, episode_id, env_id,<br/>model_name, opponent_name,<br/>t0, t1, t_delta, num_turns,<br/>model_reward, opponent_reward,<br/>completion_status, model_outcome"]
    end
    
    EpisodeCSV --> EpisodeSchema
    InfoCSV --> InfoSchema
```

Sources: [evals/game/utils/csv_manager.py:9-130]()

### Context Manager Implementation

The CSV manager uses context manager protocols for automatic thread lifecycle management:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant CSVMgr as "CSVManagerData"
    participant Writer1 as "Episode Writer Thread"
    participant Writer2 as "Info Writer Thread"
    participant Queue as "Thread-Safe Queues"
    
    Main->>CSVMgr: __enter__()
    CSVMgr->>Writer1: Start daemon thread
    CSVMgr->>Writer2: Start daemon thread
    
    loop Episode Collection
        Main->>Queue: add_episode()
        Main->>Queue: add_episode_information()
        Queue->>Writer1: Process episode data
        Queue->>Writer2: Process info data
    end
    
    Main->>CSVMgr: __exit__()
    CSVMgr->>Writer1: Signal stop & join
    CSVMgr->>Writer2: Signal stop & join
```

Sources: [evals/game/utils/csv_manager.py:78-96](), [evals/game/utils/csv_manager.py:98-129]()

## Episode Execution Pipeline

The complete episode execution pipeline coordinates all components for automated game evaluation:

### Episode Execution Flow

```mermaid
graph TD
    subgraph "Episode Execution Pipeline"
        StartEpisode["Start Episode"]
        SetupAgents["Setup Target & Opponent Agents"]
        InitEnv["Initialize Game Environment"]
        GameLoop["Game Loop"]
        CollectStep["Collect Step Data"]
        CheckDone["Check Game Done"]
        ProcessRewards["Process Final Rewards"]
        WriteData["Write to CSV"]
        
        StartEpisode --> SetupAgents
        SetupAgents --> InitEnv
        InitEnv --> GameLoop
        GameLoop --> CollectStep
        CollectStep --> CheckDone
        CheckDone -->|Not Done| GameLoop
        CheckDone -->|Done| ProcessRewards
        ProcessRewards --> WriteData
    end
    
    subgraph "Agent Types"
        VLLMAgent["VLLM Inference Client"]
        OpenRouterAgent["OpenRouter API Agent"]
        RandomAgent["Random Agent"]
    end
    
    subgraph "Data Collection"
        StepData["Step-by-step observations,<br/>actions, reasoning"]
        EpisodeInfo["Episode metadata,<br/>rewards, outcomes"]
    end
    
    SetupAgents --> VLLMAgent
    SetupAgents --> OpenRouterAgent  
    SetupAgents --> RandomAgent
    
    CollectStep --> StepData
    ProcessRewards --> EpisodeInfo
```

Sources: [evals/game/collectors/vllm_collector.py:162-327]()

### Parallel Episode Execution

The system supports massive parallel execution using `ThreadPoolExecutor`:

```mermaid
graph TD
    subgraph "Parallel Execution Strategy"
        MainThread["Main Thread"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers configurable"]
        
        EpisodeTask1["Episode Task 1<br/>env_id + opponent + episode_id"]
        EpisodeTask2["Episode Task 2<br/>env_id + opponent + episode_id"]
        EpisodeTaskN["Episode Task N<br/>env_id + opponent + episode_id"]
        
        ProgressBar["Progress Bar<br/>tqdm tracking"]
    end
    
    MainThread --> ThreadPool
    ThreadPool --> EpisodeTask1
    ThreadPool --> EpisodeTask2
    ThreadPool --> EpisodeTaskN
    
    EpisodeTask1 --> ProgressBar
    EpisodeTask2 --> ProgressBar
    EpisodeTaskN --> ProgressBar
```

Sources: [evals/game/collectors/vllm_collector.py:308-327]()

## Integration Points

The game evaluation infrastructure integrates with several external systems:

### External System Integration

```mermaid
graph LR
    subgraph "Game Evaluation Infrastructure"
        VLLMCollector_Main["VLLMCollector"]
    end
    
    subgraph "TextArena Framework"
        EnvMaker["make_env()"]
        OpenRouterAgent["ta.agents.OpenRouterAgent"]
    end
    
    subgraph "SPIRAL Framework"
        RandomAgent_SPIRAL["spiral.agents.random.RandomAgent"]
        ExtractBoxed["spiral.utils.extract_boxed_answer"]
    end
    
    subgraph "External APIs"
        OpenRouter["OpenRouter API"]
        VLLMServers["Local VLLM Servers"]
    end
    
    subgraph "Data Storage"
        LocalFiles["Local CSV Files"]
        WandB["Weights & Biases"]
    end
    
    VLLMCollector_Main --> EnvMaker
    VLLMCollector_Main --> OpenRouterAgent
    VLLMCollector_Main --> RandomAgent_SPIRAL
    VLLMCollector_Main --> ExtractBoxed
    
    VLLMCollector_Main --> OpenRouter
    VLLMCollector_Main --> VLLMServers
    
    VLLMCollector_Main --> LocalFiles
    VLLMCollector_Main --> WandB
```

Sources: [evals/game/collectors/vllm_collector.py:12-20](), [evals/game/inference/vllm.py:12]()

---

# Page: Benchmarking Frameworks

# Benchmarking Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/simple-evals/README.md](evals/benchmarks/simple-evals/README.md)
- [evals/benchmarks/simple-evals/common.py](evals/benchmarks/simple-evals/common.py)
- [evals/benchmarks/simple-evals/drop_eval.py](evals/benchmarks/simple-evals/drop_eval.py)
- [evals/benchmarks/simple-evals/gpqa_eval.py](evals/benchmarks/simple-evals/gpqa_eval.py)
- [evals/benchmarks/simple-evals/run_multilingual_mmlu.py](evals/benchmarks/simple-evals/run_multilingual_mmlu.py)
- [evals/benchmarks/simple-evals/simple_evals.py](evals/benchmarks/simple-evals/simple_evals.py)
- [evals/benchmarks/simple-evals/simpleqa_eval.py](evals/benchmarks/simple-evals/simpleqa_eval.py)

</details>



This document covers the benchmarking frameworks used in the SPIRAL repository for evaluating model performance across different domains. The frameworks provide standardized evaluation pipelines for assessing mathematical reasoning, language understanding, and other capabilities.

For detailed information about the Simple Evaluations Framework implementation, see [Simple Evaluations Framework](#3.3.1). For the QwQ evaluation system, see [QwQ Evaluation System](#3.3.2). For mathematical evaluation specifics, see [Mathematical Evaluation](#3.1).

## Framework Overview

The SPIRAL repository includes two primary benchmarking frameworks that provide comprehensive evaluation capabilities:

1. **Simple Evaluations Framework** (`simple-evals`) - A lightweight library for evaluating language models across multiple benchmarks including MMLU, MATH, GPQA, DROP, HumanEval, and SimpleQA
2. **QwQ Evaluation System** (`qwq-eval`) - A specialized evaluation pipeline for advanced model assessment

Both frameworks integrate with the broader evaluation ecosystem, including the Math Evaluation Harness and game evaluation systems.

## Architecture Overview

```mermaid
graph TB
    subgraph "Benchmarking Frameworks"
        SimpleEvals["simple-evals<br/>simple_evals.py"]
        QwQEval["qwq-eval<br/>QwQ Evaluation System"]
    end
    
    subgraph "Evaluation Components"
        MMLUEval["MMLUEval<br/>mmlu_eval.py"]
        MathEval["MathEval<br/>math_eval.py"]
        GPQAEval["GPQAEval<br/>gpqa_eval.py"]
        DropEval["DropEval<br/>drop_eval.py"]
        HumanEval["HumanEval<br/>humaneval_eval.py"]
        SimpleQAEval["SimpleQAEval<br/>simpleqa_eval.py"]
    end
    
    subgraph "Model Interfaces"
        ChatCompletionSampler["ChatCompletionSampler<br/>chat_completion_sampler.py"]
        OChatCompletionSampler["OChatCompletionSampler<br/>o_chat_completion_sampler.py"]
    end
    
    subgraph "Evaluation Infrastructure"
        MathHarness["Math Evaluation Harness<br/>math-evaluation-harness"]
        VLLMServers["vLLM Servers"]
        CommonUtils["common.py<br/>Utilities & Templates"]
    end
    
    SimpleEvals --> MMLUEval
    SimpleEvals --> MathEval
    SimpleEvals --> GPQAEval
    SimpleEvals --> DropEval
    SimpleEvals --> HumanEval
    SimpleEvals --> SimpleQAEval
    
    QwQEval --> MathHarness
    SimpleEvals --> MathHarness
    
    MMLUEval --> ChatCompletionSampler
    MathEval --> ChatCompletionSampler
    GPQAEval --> ChatCompletionSampler
    DropEval --> ChatCompletionSampler
    HumanEval --> ChatCompletionSampler
    SimpleQAEval --> ChatCompletionSampler
    
    ChatCompletionSampler --> VLLMServers
    OChatCompletionSampler --> VLLMServers
    
    MMLUEval --> CommonUtils
    MathEval --> CommonUtils
    GPQAEval --> CommonUtils
    DropEval --> CommonUtils
    HumanEval --> CommonUtils
    SimpleQAEval --> CommonUtils
```

**Sources**: [evals/benchmarks/simple-evals/simple_evals.py:1-190](), [evals/benchmarks/simple-evals/common.py:1-538](), [evals/benchmarks/simple-evals/README.md:1-122]()

## Evaluation Pipeline

The benchmarking frameworks follow a standardized evaluation pipeline that processes examples through samplers and aggregates results:

```mermaid
graph LR
    subgraph "Input Processing"
        Examples["Examples<br/>Dataset Samples"]
        Samplers["Samplers<br/>ChatCompletionSampler"]
    end
    
    subgraph "Evaluation Execution"
        EvalLoop["Evaluation Loop<br/>fn(row: dict)"]
        ModelQuery["Model Query<br/>sampler(prompt_messages)"]
        AnswerExtraction["Answer Extraction<br/>regex patterns"]
    end
    
    subgraph "Result Processing"
        SingleResult["SingleEvalResult<br/>html, score, convo, metrics"]
        Aggregation["aggregate_results<br/>common.py"]
        FinalResult["EvalResult<br/>score, metrics, htmls"]
    end
    
    subgraph "Output Generation"
        HTMLReport["HTML Report<br/>make_report"]
        JSONMetrics["JSON Metrics<br/>result.json"]
        CSVOutput["CSV Output<br/>metrics.csv"]
    end
    
    Examples --> EvalLoop
    Samplers --> ModelQuery
    EvalLoop --> ModelQuery
    ModelQuery --> AnswerExtraction
    AnswerExtraction --> SingleResult
    SingleResult --> Aggregation
    Aggregation --> FinalResult
    FinalResult --> HTMLReport
    FinalResult --> JSONMetrics
    FinalResult --> CSVOutput
```

**Sources**: [evals/benchmarks/simple-evals/simple_evals.py:115-165](), [evals/benchmarks/simple-evals/common.py:329-359](), [evals/benchmarks/simple-evals/common.py:471-488]()

## Framework Integration

The benchmarking frameworks integrate with the broader SPIRAL evaluation ecosystem through several key interfaces:

| Component | Interface | Purpose |
|-----------|-----------|---------|
| `simple_evals.py` | Main evaluation orchestrator | Coordinates multiple benchmark evaluations |
| `ChatCompletionSampler` | Model interface | Handles API calls to language models |
| `aggregate_results` | Result processing | Combines individual evaluation results |
| `make_report` | Output generation | Creates HTML reports for evaluation results |
| Math Evaluation Harness | External integration | Provides specialized math evaluation capabilities |

## Evaluation Types

The frameworks support multiple evaluation types, each with specific implementations:

```mermaid
graph TB
    subgraph "Multiple Choice Evaluations"
        MMLU["MMLU<br/>MMLUEval"]
        GPQA["GPQA<br/>GPQAEval"]
        MMLUPro["MMLU Pro<br/>MMLUProEval"]
    end
    
    subgraph "Mathematical Reasoning"
        MATH["MATH<br/>MathEval"]
        MGSM["MGSM<br/>MGSMEval"]
    end
    
    subgraph "Reading Comprehension"
        DROP["DROP<br/>DropEval"]
    end
    
    subgraph "Code Generation"
        HumanEval["HumanEval<br/>HumanEval"]
    end
    
    subgraph "Factual Knowledge"
        SimpleQA["SimpleQA<br/>SimpleQAEval"]
    end
    
    subgraph "Logical Reasoning"
        KnowLogic["KnowLogic<br/>KnowLogicEval"]
    end
    
    subgraph "Common Processing"
        Templates["Query Templates<br/>QUERY_TEMPLATE_*"]
        Patterns["Answer Patterns<br/>ANSWER_PATTERN_*"]
        Grading["Grading Logic<br/>check_equality"]
    end
    
    MMLU --> Templates
    GPQA --> Templates
    MMLUPro --> Templates
    MATH --> Templates
    MGSM --> Templates
    DROP --> Templates
    HumanEval --> Templates
    SimpleQA --> Templates
    KnowLogic --> Templates
    
    MMLU --> Patterns
    GPQA --> Patterns
    MMLUPro --> Patterns
    MATH --> Patterns
    MGSM --> Patterns
    DROP --> Patterns
    HumanEval --> Patterns
    SimpleQA --> Patterns
    KnowLogic --> Patterns
    
    MATH --> Grading
    SimpleQA --> Grading
```

**Sources**: [evals/benchmarks/simple-evals/simple_evals.py:67-110](), [evals/benchmarks/simple-evals/common.py:14-158](), [evals/benchmarks/simple-evals/common.py:310-313]()

## Configuration and Execution

The frameworks provide flexible configuration options for different evaluation scenarios:

### Command Line Interface

The `simple_evals.py` module supports command-line execution with various parameters:

```bash
python -m simple-evals.simple_evals \
    --model_name_or_path <model_path> \
    --base_url <api_url> \
    --max_tokens <token_limit> \
    --tasks <task_list> \
    --output_path <output_file>
```

### Model Configuration

The frameworks support multiple model types through the sampler interface:

| Sampler Type | Usage | Configuration |
|--------------|-------|---------------|
| `ChatCompletionSampler` | Standard API models | `model`, `base_url`, `max_tokens` |
| `OChatCompletionSampler` | OpenAI O-series models | `model`, `reasoning_effort` |

### Evaluation Parameters

Key configuration parameters include:

- `num_examples`: Number of examples to evaluate (None for full dataset)
- `debug`: Enable debug mode with reduced examples
- `n_repeats`: Number of repetitions for statistical reliability
- `train_samples_per_prompt`: Few-shot examples for context

**Sources**: [evals/benchmarks/simple-evals/simple_evals.py:19-50](), [evals/benchmarks/simple-evals/run_multilingual_mmlu.py:13-44]()

## Result Processing and Reporting

The frameworks provide comprehensive result processing and reporting capabilities:

### Metrics Aggregation

The `aggregate_results` function processes evaluation results:

- Computes statistical measures (mean, std, min, max)
- Generates HTML reports with detailed breakdowns
- Exports metrics to JSON and CSV formats
- Creates conversation logs for analysis

### Output Formats

| Format | Purpose | Content |
|--------|---------|---------|
| HTML Report | Visual inspection | Prompt-response pairs, scores, metrics |
| JSON Metrics | Programmatic access | Structured evaluation results |
| CSV Output | Data analysis | Tabular metrics for comparison |

**Sources**: [evals/benchmarks/simple-evals/simple_evals.py:120-189](), [evals/benchmarks/simple-evals/common.py:471-488](), [evals/benchmarks/simple-evals/common.py:168-186]()

---

# Page: Simple Evaluations Framework

# Simple Evaluations Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/simple-evals/README.md](evals/benchmarks/simple-evals/README.md)
- [evals/benchmarks/simple-evals/common.py](evals/benchmarks/simple-evals/common.py)
- [evals/benchmarks/simple-evals/drop_eval.py](evals/benchmarks/simple-evals/drop_eval.py)
- [evals/benchmarks/simple-evals/gpqa_eval.py](evals/benchmarks/simple-evals/gpqa_eval.py)
- [evals/benchmarks/simple-evals/run_multilingual_mmlu.py](evals/benchmarks/simple-evals/run_multilingual_mmlu.py)
- [evals/benchmarks/simple-evals/simple_evals.py](evals/benchmarks/simple-evals/simple_evals.py)
- [evals/benchmarks/simple-evals/simpleqa_eval.py](evals/benchmarks/simple-evals/simpleqa_eval.py)

</details>



## Purpose and Scope

The Simple Evaluations Framework is a lightweight library for evaluating language models across multiple benchmarks. It provides a standardized interface for running evaluations on various tasks including mathematical reasoning, reading comprehension, code generation, and factual question answering. The framework emphasizes zero-shot, chain-of-thought evaluation with simple instructions rather than few-shot or role-playing prompts.

For mathematical evaluation harnesses that provide more specialized math processing, see [Math Evaluation Pipeline](#3.1.4). For game-based evaluation infrastructure, see [Game Evaluation Infrastructure](#3.2.1).

## Architecture Overview

The Simple Evaluations Framework follows a modular architecture with clear separation between evaluation logic, model sampling, and result processing.

### Core System Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        SimpleEvals["simple_evals.py<br/>main()"]
        MultilingualMMLU["run_multilingual_mmlu.py<br/>main()"]
    end
    
    subgraph "Evaluation Implementations"
        MathEval["MathEval"]
        GPQAEval["GPQAEval"]
        DropEval["DropEval"]
        SimpleQAEval["SimpleQAEval"]
        MMLUEval["MMLUEval"]
        HumanEval["HumanEval"]
        MGSMEval["MGSMEval"]
        KnowLogicEval["KnowLogicEval"]
    end
    
    subgraph "Sampling Layer"
        ChatCompletionSampler["ChatCompletionSampler"]
        OChatCompletionSampler["OChatCompletionSampler"]
        SamplerBase["SamplerBase"]
    end
    
    subgraph "Common Infrastructure"
        CommonUtils["common.py<br/>Templates & Utils"]
        AggregateResults["aggregate_results()"]
        MakeReport["make_report()"]
    end
    
    SimpleEvals --> MathEval
    SimpleEvals --> GPQAEval
    SimpleEvals --> DropEval
    SimpleEvals --> SimpleQAEval
    SimpleEvals --> MMLUEval
    SimpleEvals --> HumanEval
    SimpleEvals --> MGSMEval
    SimpleEvals --> KnowLogicEval
    
    MultilingualMMLU --> MMLUEval
    
    MathEval --> ChatCompletionSampler
    GPQAEval --> ChatCompletionSampler
    DropEval --> ChatCompletionSampler
    SimpleQAEval --> ChatCompletionSampler
    MMLUEval --> ChatCompletionSampler
    HumanEval --> ChatCompletionSampler
    MGSMEval --> ChatCompletionSampler
    KnowLogicEval --> ChatCompletionSampler
    
    ChatCompletionSampler --> SamplerBase
    OChatCompletionSampler --> SamplerBase
    
    MathEval --> CommonUtils
    GPQAEval --> CommonUtils
    DropEval --> CommonUtils
    SimpleQAEval --> CommonUtils
    MMLUEval --> CommonUtils
    HumanEval --> CommonUtils
    MGSMEval --> CommonUtils
    KnowLogicEval --> CommonUtils
    
    CommonUtils --> AggregateResults
    CommonUtils --> MakeReport
```

Sources: [evals/benchmarks/simple-evals/simple_evals.py:1-190](), [evals/benchmarks/simple-evals/run_multilingual_mmlu.py:1-143](), [evals/benchmarks/simple-evals/common.py:1-538]()

## Core Components

### Main Runner and Evaluation Orchestration

The `simple_evals.py` module serves as the primary entry point, providing command-line interface and evaluation orchestration through the `main()` function.

```mermaid
graph TD
    subgraph "Command Line Interface"
        ArgParser["ArgumentParser"]
        ListModels["--list-models"]
        ModelSelection["--model"]
        TaskSelection["--tasks"]
        OutputPath["--output_path"]
    end
    
    subgraph "Model Configuration"
        ModelDict["models dict"]
        ChatCompletionSampler["ChatCompletionSampler"]
        GradingSampler["grading_sampler"]
        EqualityChecker["equality_checker"]
    end
    
    subgraph "Evaluation Pipeline"
        GetEvals["get_evals()"]
        EvalLoop["for eval_name, eval_obj in evals.items()"]
        ResultGeneration["result = eval_obj(sampler)"]
        ReportGeneration["common.make_report(result)"]
        MetricsWrite["write_to_csv()"]
    end
    
    ArgParser --> ModelDict
    ModelDict --> ChatCompletionSampler
    ModelDict --> GradingSampler
    ModelDict --> EqualityChecker
    
    GetEvals --> EvalLoop
    EvalLoop --> ResultGeneration
    ResultGeneration --> ReportGeneration
    ResultGeneration --> MetricsWrite
    
    ChatCompletionSampler --> ResultGeneration
    GradingSampler --> ResultGeneration
    EqualityChecker --> ResultGeneration
```

Sources: [evals/benchmarks/simple-evals/simple_evals.py:19-189]()

### Evaluation Base Classes and Implementation

Each evaluation inherits from the `Eval` base class and implements the `__call__` method that takes a `SamplerBase` and returns an `EvalResult`.

| Evaluation Class | Purpose | Key Methods |
|------------------|---------|-------------|
| `MathEval` | Mathematical reasoning evaluation | Uses `equality_checker` for answer validation |
| `GPQAEval` | Graduate-level science questions | Implements multiple choice processing |
| `DropEval` | Reading comprehension with reasoning | Uses DROP F1 scoring metric |
| `SimpleQAEval` | Factual question answering | Uses `grader_model` for response grading |
| `MMLUEval` | Multitask language understanding | Supports multilingual evaluation |
| `HumanEval` | Code generation evaluation | Python code execution validation |
| `MGSMEval` | Multilingual grade school math | Multi-language math problems |
| `KnowLogicEval` | Knowledge and logic reasoning | Multi-answer choice questions |

Sources: [evals/benchmarks/simple-evals/gpqa_eval.py:20-118](), [evals/benchmarks/simple-evals/drop_eval.py:243-327](), [evals/benchmarks/simple-evals/simpleqa_eval.py:102-224]()

## Evaluation Process Flow

The evaluation process follows a standardized pipeline across all evaluation types:

### Standard Evaluation Pipeline

```mermaid
graph TD
    subgraph "Input Processing"
        ExampleLoad["Load examples from dataset"]
        ExampleProcess["Process examples (permutation, formatting)"]
        PromptGeneration["Generate prompt messages"]
    end
    
    subgraph "Model Interaction"
        SamplerCall["sampler(prompt_messages)"]
        ResponseText["response_text"]
        AnswerExtraction["Extract answer using regex patterns"]
    end
    
    subgraph "Scoring and Validation"
        AnswerValidation["Validate extracted answer"]
        ScoreCalculation["Calculate score (exact match, F1, etc.)"]
        MetricsCollection["Collect metrics (chars, invalid_count)"]
    end
    
    subgraph "Result Generation"
        HTMLGeneration["Generate HTML report"]
        ConvoCreation["Create conversation record"]
        SingleEvalResult["SingleEvalResult"]
    end
    
    subgraph "Aggregation"
        MapWithProgress["common.map_with_progress(fn, examples)"]
        AggregateResults["common.aggregate_results(results)"]
        FinalEvalResult["EvalResult"]
    end
    
    ExampleLoad --> ExampleProcess
    ExampleProcess --> PromptGeneration
    PromptGeneration --> SamplerCall
    SamplerCall --> ResponseText
    ResponseText --> AnswerExtraction
    AnswerExtraction --> AnswerValidation
    AnswerValidation --> ScoreCalculation
    ScoreCalculation --> MetricsCollection
    MetricsCollection --> HTMLGeneration
    HTMLGeneration --> ConvoCreation
    ConvoCreation --> SingleEvalResult
    SingleEvalResult --> MapWithProgress
    MapWithProgress --> AggregateResults
    AggregateResults --> FinalEvalResult
```

Sources: [evals/benchmarks/simple-evals/gpqa_eval.py:87-117](), [evals/benchmarks/simple-evals/common.py:329-359]()

## Key Evaluation Types

### Multiple Choice Evaluations

Multiple choice evaluations use standardized templates and answer extraction patterns:

- **Template**: `QUERY_TEMPLATE_MULTICHOICE_SELF_PLAY` formats questions with `\boxed{}` answer format
- **Pattern**: `ANSWER_PATTERN_MULTICHOICE_SELF_PLAY` extracts answers using regex `r"(?i)\\boxed{([A-D])}"`
- **Processing**: `format_multichoice_question()` handles question formatting and few-shot examples

### Mathematical Evaluations

Mathematical evaluations require specialized answer comparison:

- **Equality Checking**: `check_equality()` function uses `EQUALITY_TEMPLATE` for semantic comparison
- **Answer Normalization**: `normalize_response()` removes LaTeX and markdown formatting
- **Fuzzy Matching**: Supports approximate numerical comparisons

### Text-Based Evaluations

Text-based evaluations use different scoring approaches:

- **DROP F1**: `get_drop_metrics()` calculates F1 score for reading comprehension
- **Exact Match**: String-based exact matching with normalization
- **Graded Responses**: `SimpleQAEval` uses separate grader model for response evaluation

Sources: [evals/benchmarks/simple-evals/common.py:14-84](), [evals/benchmarks/simple-evals/common.py:161-219](), [evals/benchmarks/simple-evals/drop_eval.py:153-178]()

## Command-Line Interface

The framework provides a comprehensive command-line interface through `simple_evals.py`:

### Basic Usage

```bash
python -m simple-evals.simple_evals --model <model_name> --tasks <task_list>
```

### Available Arguments

| Argument | Purpose | Example |
|----------|---------|---------|
| `--list-models` | List available models | `--list-models` |
| `--model` | Select model by name | `--model gpt-4o` |
| `--model_name_or_path` | Custom model path | `--model_name_or_path /path/to/model` |
| `--base_url` | Custom API base URL | `--base_url http://localhost:8000` |
| `--tasks` | Evaluation tasks to run | `--tasks math gpqa drop` |
| `--debug` | Run in debug mode | `--debug` |
| `--examples` | Number of examples | `--examples 100` |
| `--output_path` | Output CSV path | `--output_path results.csv` |

### Task Selection

The `get_evals()` function supports the following task names:

- `mmlu_pro`: MMLU Professional questions
- `math`: MATH dataset with equality checking
- `gpqa`: Graduate-level science questions
- `mgsm`: Multilingual grade school math
- `drop`: Reading comprehension with reasoning
- `humaneval`: Code generation evaluation
- `simpleqa`: Factual question answering
- `knowlogic`: Knowledge and logic reasoning

Sources: [evals/benchmarks/simple-evals/simple_evals.py:20-38](), [evals/benchmarks/simple-evals/simple_evals.py:67-110]()

## Output and Reporting

The framework generates comprehensive output in multiple formats:

### Report Generation

- **HTML Reports**: `common.make_report()` creates standalone HTML files with conversation examples
- **JSON Metrics**: Individual evaluation results saved as JSON files
- **CSV Summary**: Aggregated metrics in CSV format via `write_to_csv()`

### Metrics Collection

The `aggregate_results()` function collects various metrics:

- **Primary Score**: Main evaluation metric (accuracy, F1, etc.)
- **Secondary Metrics**: Character count, invalid responses, task-specific metrics
- **Statistical Measures**: Mean, standard deviation, min, max values

### File Output Structure

```
/tmp/
├── {eval_name}_{model_name}.html     # HTML report
├── {eval_name}_{model_name}.json     # JSON metrics
└── {output_path}                     # CSV summary
```

Sources: [evals/benchmarks/simple-evals/common.py:471-489](), [evals/benchmarks/simple-evals/simple_evals.py:168-186](), [evals/benchmarks/simple-evals/simple_evals.py:114-130]()

---

# Page: QwQ Evaluation System

# QwQ Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/README.md](evals/benchmarks/math-evaluation-harness/README.md)
- [evals/benchmarks/qwq-eval/README.md](evals/benchmarks/qwq-eval/README.md)
- [evals/benchmarks/qwq-eval/eval/eval.py](evals/benchmarks/qwq-eval/eval/eval.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/compute_code_generation_metrics.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/compute_code_generation_metrics.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource.py](evals/benchmarks/qwq-eval/eval/math_opensource.py)
- [evals/benchmarks/qwq-eval/run.sh](evals/benchmarks/qwq-eval/run.sh)
- [evals/benchmarks/simple-evals/humaneval_eval.py](evals/benchmarks/simple-evals/humaneval_eval.py)

</details>



The QwQ Evaluation System is a specialized benchmarking framework designed to evaluate the QwQ reasoning model across multiple domains including mathematical problem-solving, code generation, and instruction following. This system provides automated evaluation pipelines for AIME mathematical competitions, LiveCodeBench coding challenges, and IFeval instruction-following tasks.

For general mathematical evaluation frameworks, see [Mathematical Evaluation](#3.1). For broader evaluation systems, see [Benchmarking Frameworks](#3.3).

## System Overview

The QwQ evaluation system is structured as a modular pipeline that orchestrates model inference, answer extraction, and domain-specific scoring. It supports both local vLLM server deployment and external API endpoints for model serving.

### QwQ Evaluation Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        RUN_SH["run.sh<br/>Main Script"]
        EVAL_PY["eval/eval.py<br/>Task Router"]
    end
    
    subgraph "Infrastructure Layer"
        VLLM_SERVER["vLLM Server<br/>Model Serving"]
        INFER_MULTI["infer_multithread.py<br/>Parallel Inference"]
        PROCESS_DATA["process_data.py<br/>Data Processing"]
    end
    
    subgraph "Task Evaluators"
        MATH_EVAL["math_opensource.py<br/>Math Problem Solver"]
        CODE_EVAL["livecodebench_v5.py<br/>Code Generation"]
        IFEVAL["ifeval.py<br/>Instruction Following"]
    end
    
    subgraph "Results Collection"
        COLLECT_RESULTS["collect_results.py<br/>Metrics Aggregation"]
        METRICS_CSV["metrics.csv<br/>Final Results"]
    end
    
    RUN_SH --> VLLM_SERVER
    RUN_SH --> INFER_MULTI
    RUN_SH --> PROCESS_DATA
    RUN_SH --> EVAL_PY
    RUN_SH --> COLLECT_RESULTS
    
    EVAL_PY --> MATH_EVAL
    EVAL_PY --> CODE_EVAL
    EVAL_PY --> IFEVAL
    
    INFER_MULTI --> VLLM_SERVER
    COLLECT_RESULTS --> METRICS_CSV
    
    MATH_EVAL --> COLLECT_RESULTS
    CODE_EVAL --> COLLECT_RESULTS
    IFEVAL --> COLLECT_RESULTS
```

Sources: [evals/benchmarks/qwq-eval/run.sh:1-89](), [evals/benchmarks/qwq-eval/eval/eval.py:1-64]()

## Evaluation Pipeline

The QwQ evaluation pipeline follows a standardized workflow that handles model serving, inference generation, and task-specific evaluation.

### Pipeline Execution Flow

```mermaid
graph TD
    subgraph "Model Serving"
        START["run.sh execution"]
        CHECK_URL["Check BASE_URL parameter"]
        START_VLLM["Start vLLM server<br/>Port 8050"]
        VALIDATE_SERVER["Validate server accessibility"]
    end
    
    subgraph "Inference Generation"
        INFER_AIME24["Generate AIME24 responses<br/>64 samples per task"]
        INFER_AIME25["Generate AIME25 responses<br/>64 samples per task"]
        INFER_LIVECODE["Generate LiveCodeBench responses<br/>1 sample per task"]
        INFER_IFEVAL["Generate IFeval responses<br/>1 sample per task"]
    end
    
    subgraph "Evaluation Processing"
        PROCESS_DATA_STEP["process_data.py<br/>Download test cases"]
        EVAL_LIVECODE["Evaluate LiveCodeBench<br/>Code execution"]
        EVAL_IFEVAL["Evaluate IFeval<br/>Instruction compliance"]
        COLLECT_METRICS["collect_results.py<br/>Aggregate metrics"]
    end
    
    START --> CHECK_URL
    CHECK_URL --> START_VLLM
    CHECK_URL --> VALIDATE_SERVER
    START_VLLM --> VALIDATE_SERVER
    
    VALIDATE_SERVER --> INFER_AIME24
    VALIDATE_SERVER --> INFER_AIME25
    VALIDATE_SERVER --> INFER_LIVECODE
    VALIDATE_SERVER --> INFER_IFEVAL
    
    INFER_LIVECODE --> PROCESS_DATA_STEP
    PROCESS_DATA_STEP --> EVAL_LIVECODE
    INFER_IFEVAL --> EVAL_IFEVAL
    EVAL_LIVECODE --> COLLECT_METRICS
    EVAL_IFEVAL --> COLLECT_METRICS
```

Sources: [evals/benchmarks/qwq-eval/run.sh:4-89](), [evals/benchmarks/qwq-eval/eval/eval.py:18-61]()

## Task-Specific Evaluators

The system includes specialized evaluators for different benchmark domains, each implementing domain-specific answer extraction and scoring logic.

### Mathematical Evaluation (math_opensource.py)

The mathematical evaluator handles AIME competition problems using symbolic math comparison and consensus voting mechanisms.

| Component | Function | Purpose |
|-----------|----------|---------|
| `work` | Individual problem processing | Extracts answers and compares with ground truth |
| `compute_scores` | Batch evaluation | Processes multiple problems with multiprocessing |
| `consensus` | Majority voting | Aggregates multiple samples per problem |

Key Features:
- Supports multiple choice and numerical answers
- Uses `math_equal_process` for symbolic comparison
- Implements timeout handling for complex problems
- Provides consensus scoring for repeated sampling

Sources: [evals/benchmarks/qwq-eval/eval/math_opensource.py:20-133]()

### Code Evaluation (livecodebench_v5.py)

The code evaluator executes generated code against test cases to verify functional correctness.

```mermaid
graph LR
    subgraph "Code Processing"
        EXTRACT["_extract_code()<br/>Extract code from markdown"]
        PREPROCESS["preprocess()<br/>Prepare test cases"]
    end
    
    subgraph "Execution Environment"
        CHECK_CORRECT["check_correctness()<br/>Run code against tests"]
        TEMP_RUN["_temp_run()<br/>Isolated execution"]
        TIMEOUT["Timeout handling<br/>30 seconds default"]
    end
    
    subgraph "Result Processing"
        COMPUTE_SCORES["compute_scores()<br/>Aggregate results"]
        RETRY_LOGIC["Retry timeout cases<br/>Sequential processing"]
        PASS_CALC["Calculate pass@1<br/>Success rate"]
    end
    
    EXTRACT --> PREPROCESS
    PREPROCESS --> CHECK_CORRECT
    CHECK_CORRECT --> TEMP_RUN
    TEMP_RUN --> TIMEOUT
    TIMEOUT --> COMPUTE_SCORES
    COMPUTE_SCORES --> RETRY_LOGIC
    RETRY_LOGIC --> PASS_CALC
```

Sources: [evals/benchmarks/qwq-eval/eval/livecodebench_v5.py:16-142]()

## Infrastructure Components

### vLLM Server Management

The system automatically manages vLLM server instances for model serving, with support for both local and external deployments.

Configuration Parameters:
- `tensor-parallel-size`: GPU parallelization (default: 4)
- `port`: Server port (default: 8050)
- `timeout`: Health check timeout
- `BASE_URL`: Server endpoint URL

Sources: [evals/benchmarks/qwq-eval/run.sh:6-26]()

### Multithreaded Inference

The `infer_multithread.py` module handles parallel model inference with configurable sampling parameters.

| Parameter | AIME24/25 | LiveCodeBench | IFeval |
|-----------|-----------|---------------|--------|
| `n_samples` | 64 | 1 | 1 |
| `top_p` | 0.95 | 0.95 | 0.95 |
| `temperature` | 0.6 | 0.6 | 0.6 |
| `max_tokens` | 32768 | 32768 | 32768 |

Sources: [evals/benchmarks/qwq-eval/README.md:78-81]()

## Data Flow and Processing

### Think Tag Processing

The QwQ model uses reasoning tags that are processed before evaluation.

```mermaid
graph LR
    subgraph "Response Processing"
        RAW_GEN["Raw Generation<br/>Contains ` tag delimiter.

Sources: [evals/benchmarks/qwq-eval/eval/eval.py:10-16](), [evals/benchmarks/qwq-eval/eval/eval.py:41-44]()

### Results Collection

The system aggregates evaluation results across all tasks into a unified metrics file.

```mermaid
graph TB
    subgraph "Individual Results"
        AIME24_RES["aime24_bz64_res_result.txt<br/>Math accuracy"]
        AIME25_RES["aime25_bz64_res_result.txt<br/>Math accuracy"]
        LIVECODE_RES["livecodebench_v5_bz1_res_result.txt<br/>Pass@1 rate"]
        IFEVAL_RES["ifeval_bz1_res_result.txt<br/>Strict prompt accuracy"]
    end
    
    subgraph "Aggregation"
        COLLECT_PY["collect_results.py<br/>Metrics collector"]
        METRICS_CSV["metrics.csv<br/>Final results"]
    end
    
    AIME24_RES --> COLLECT_PY
    AIME25_RES --> COLLECT_PY
    LIVECODE_RES --> COLLECT_PY
    IFEVAL_RES --> COLLECT_PY
    COLLECT_PY --> METRICS_CSV
```

Sources: [evals/benchmarks/qwq-eval/run.sh:86-89]()

## Usage and Configuration

### Command Line Interface

The system is invoked through the main shell script with model specification:

```bash
./run.sh MODEL_NAME [BASE_URL]
```

Parameters:
- `MODEL_NAME`: HuggingFace model identifier or local path
- `BASE_URL`: Optional external vLLM server URL

### Output Structure

Results are organized in the following directory structure:
- `output/${MODEL_NAME}/`: Raw model responses
- `eval_res/${MODEL_NAME}/`: Evaluation cache and results
- `metrics.csv`: Final aggregated metrics

Sources: [evals/benchmarks/qwq-eval/run.sh:28-29](), [evals/benchmarks/qwq-eval/run.sh:58]()

---

# Page: Advanced LaTeX Processing

# Advanced LaTeX Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4](evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/description.txt](evals/benchmarks/math-evaluation-harness/latex2sympy/description.txt)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py](evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py)
- [evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_equations.py](evals/benchmarks/math-evaluation-harness/latex2sympy/sandbox/linalg_equations.py)

</details>



## Purpose and Scope

This document provides a comprehensive technical deep-dive into the LaTeX to SymPy conversion system implementation within the SPIRAL evaluation framework. The system serves as a critical component for mathematical expression evaluation, enabling the conversion of LaTeX mathematical notation into executable SymPy symbolic expressions.

For basic usage and system overview, see [LaTeX Processing System](#3.1.1). For testing methodologies and validation procedures, see [LaTeX System Testing](#3.1.2).

## Core Architecture Overview

The advanced LaTeX processing system is built around a sophisticated parser-converter architecture that transforms LaTeX mathematical expressions into SymPy symbolic representations through multiple processing stages.

### System Component Architecture

```mermaid
graph TB
    subgraph "Input Processing Layer"
        LaTeX["LaTeX Input String"]
        Preprocessor["latex2sympy() Preprocessor"]
        LaTeX --> Preprocessor
    end
    
    subgraph "ANTLR Parsing Layer"
        PSLexer["PSLexer Token Generator"]
        PSParser["PSParser AST Builder"]
        Grammar["PS.g4 Grammar Rules"]
        
        Preprocessor --> PSLexer
        PSLexer --> PSParser
        Grammar --> PSLexer
        Grammar --> PSParser
    end
    
    subgraph "AST Conversion Layer"
        RelationConverter["convert_relation()"]
        ExprConverter["convert_expr()"]
        MatrixConverter["convert_matrix()"]
        FuncConverter["convert_func()"]
        
        PSParser --> RelationConverter
        RelationConverter --> ExprConverter
        ExprConverter --> MatrixConverter
        ExprConverter --> FuncConverter
    end
    
    subgraph "SymPy Output Layer"
        SymPyExpr["SymPy Expression Objects"]
        VarianceManager["Global Variance Storage"]
        
        MatrixConverter --> SymPyExpr
        FuncConverter --> SymPyExpr
        SymPyExpr --> VarianceManager
    end
    
    subgraph "Error Handling"
        MathErrorListener["MathErrorListener"]
        PSParser --> MathErrorListener
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:44-123]()

### Core Processing Pipeline

The conversion process follows a well-defined pipeline that handles preprocessing, parsing, and conversion phases:

```mermaid
flowchart TD
    Start["LaTeX String Input"] --> Preprocess["Preprocessing Stage"]
    
    subgraph "Preprocessing Operations"
        Preprocess --> FracNorm["Normalize Fraction Types"]
        FracNorm --> MatrixNorm["Normalize Matrix Notation"]
        MatrixNorm --> SymbolClean["Clean Special Symbols"]
        SymbolClean --> WhitespaceClean["Remove Whitespace/Formatting"]
    end
    
    WhitespaceClean --> Tokenize["ANTLR Tokenization"]
    Tokenize --> Parse["AST Generation"]
    Parse --> Convert["AST to SymPy Conversion"]
    
    subgraph "Conversion Dispatch"
        Convert --> RelationCheck{"Relation or Expression?"}
        RelationCheck -->|"Relation"| RelationConvert["convert_relation()"]
        RelationCheck -->|"Expression"| ExprConvert["convert_expr()"]
        RelationConvert --> SymPyOut["SymPy Expression"]
        ExprConvert --> SymPyOut
    end
    
    subgraph "Error Handling"
        Parse --> ErrorCheck{"Parse Error?"}
        ErrorCheck -->|"Yes"| ErrorHandler["MathErrorListener"]
        ErrorHandler --> Exception["Raise Exception"]
        ErrorCheck -->|"No"| Convert
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:44-87](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:152-206]()

## ANTLR Grammar System

The LaTeX parsing system relies on a comprehensive ANTLR4 grammar that defines the syntax rules for mathematical expressions.

### Grammar Structure and Key Components

| Grammar Component | Purpose | Key Rules |
|-------------------|---------|-----------|
| `math` | Root parsing rule | `relation \| relation_list` |
| `relation` | Handles equations/inequalities | `IN \| ASSIGNMENT \| EQUAL \| LT \| LTE \| GT \| GTE \| UNEQUAL` |
| `expr` | Expression parsing | `additive` |
| `additive` | Addition/subtraction | `additive (ADD \| SUB) additive \| mp` |
| `mp` | Multiplication/division | `mp (MUL \| CMD_TIMES \| CMD_CDOT \| DIV \| CMD_DIV) mp` |
| `func` | Function calls | Complex function parsing with arguments |
| `matrix` | Matrix notation | `CMD_MATRIX_START ... CMD_MATRIX_END` |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:351-397]()

### Token Classification System

The grammar defines extensive token categories for mathematical notation:

```mermaid
graph TB
    subgraph "Arithmetic Tokens"
        ADD_TOKEN["ADD: '+'"]
        SUB_TOKEN["SUB: '-'"]
        MUL_TOKEN["MUL: '*'"]
        DIV_TOKEN["DIV: '/' | '\\over'"]
    end
    
    subgraph "Function Tokens"
        FUNC_SIN["FUNC_SIN: '\\sin'"]
        FUNC_COS["FUNC_COS: '\\cos'"]
        FUNC_LOG["FUNC_LOG: '\\log'"]
        FUNC_INT["FUNC_INT: '\\int'"]
        FUNC_LIM["FUNC_LIM: '\\lim'"]
    end
    
    subgraph "Matrix Tokens"
        CMD_MATRIX_START["CMD_MATRIX_START"]
        CMD_MATRIX_END["CMD_MATRIX_END"]
        MATRIX_DEL_COL["MATRIX_DEL_COL: '&'"]
        MATRIX_DEL_ROW["MATRIX_DEL_ROW: '\\\\'"]
    end
    
    subgraph "Symbol Tokens"
        GREEK_CMD["GREEK_CMD: Greek Letters"]
        OTHER_SYMBOL_CMD["OTHER_SYMBOL_CMD: Special Symbols"]
        LETTER_NO_E["LETTER_NO_E: [a-df-zA-DF-Z]"]
        NUMBER["NUMBER: Numeric Literals"]
    end
    
    subgraph "Grouping Tokens"
        L_PAREN["L_PAREN: '('"]
        R_PAREN["R_PAREN: ')'"]
        L_BRACE["L_BRACE: '{'"]
        R_BRACE["R_BRACE: '}'"]
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:10-48](), [evals/benchmarks/math-evaluation-harness/latex2sympy/PS.g4:52-125]()

## LaTeX to SymPy Conversion Engine

The conversion engine transforms parsed AST nodes into SymPy symbolic expressions through specialized converter functions.

### Expression Conversion Architecture

```mermaid
graph TD
    subgraph "Primary Converters"
        convert_relation["convert_relation()"]
        convert_expr["convert_expr()"]
        convert_add["convert_add()"]
        convert_mp["convert_mp()"]
        convert_unary["convert_unary()"]
        convert_postfix["convert_postfix()"]
        convert_exp["convert_exp()"]
        convert_comp["convert_comp()"]
        convert_atom["convert_atom()"]
    end
    
    subgraph "Specialized Converters"
        convert_func["convert_func()"]
        convert_matrix["convert_matrix()"]
        convert_frac["convert_frac()"]
        convert_binom["convert_binom()"]
    end
    
    subgraph "Utility Functions"
        add_flat["add_flat()"]
        mul_flat["mul_flat()"]
        mat_add_flat["mat_add_flat()"]
        mat_mul_flat["mat_mul_flat()"]
    end
    
    convert_relation --> convert_expr
    convert_expr --> convert_add
    convert_add --> convert_mp
    convert_mp --> convert_unary
    convert_unary --> convert_postfix
    convert_postfix --> convert_exp
    convert_exp --> convert_comp
    convert_comp --> convert_atom
    
    convert_comp --> convert_func
    convert_comp --> convert_matrix
    convert_comp --> convert_frac
    convert_comp --> convert_binom
    
    convert_add --> add_flat
    convert_add --> mat_add_flat
    convert_mp --> mul_flat
    convert_mp --> mat_mul_flat
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:152-206](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:207-283]()

### Function Conversion System

The system handles complex function parsing with support for single and multi-argument functions:

| Function Category | Examples | Conversion Logic |
|------------------|----------|------------------|
| Trigonometric | `\sin`, `\cos`, `\tan` | `getattr(sympy.functions, name)(arg)` |
| Inverse Trigonometric | `\arcsin`, `\arccos` | Name normalization to `a + name[3:]` |
| Hyperbolic | `\sinh`, `\cosh`, `\tanh` | Direct SymPy function mapping |
| Logarithmic | `\log`, `\ln` | Base handling with subscripts |
| Calculus | `\int`, `\sum`, `\prod`, `\lim` | Specialized handlers |
| Matrix Operations | `\det`, `\operatorname{rank}` | Matrix method invocation |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:846-1024]()

## Advanced Features Implementation

### Matrix Operations and Linear Algebra

The system provides comprehensive matrix operation support through specialized conversion logic:

```mermaid
graph TB
    subgraph "Matrix Construction"
        MatrixInput["LaTeX Matrix Input"]
        MatrixParser["Matrix Row/Column Parser"]
        MatrixBuilder["SymPy Matrix Builder"]
        
        MatrixInput --> MatrixParser
        MatrixParser --> MatrixBuilder
    end
    
    subgraph "Elementary Transformations"
        TransformParser["Elementary Transform Parser"]
        TransformScale["transform_scale()"]
        TransformSwap["transform_swap()"]
        TransformAssign["transform_assignment()"]
        
        MatrixBuilder --> TransformParser
        TransformParser --> TransformScale
        TransformParser --> TransformSwap
        TransformParser --> TransformAssign
    end
    
    subgraph "Matrix Operations"
        Determinant["Determinant Calculation"]
        Transpose["Transpose Operation"]
        Inverse["Matrix Inverse"]
        ElementaryOps["Elementary Row/Col Operations"]
        
        TransformScale --> ElementaryOps
        TransformSwap --> ElementaryOps
        TransformAssign --> ElementaryOps
        MatrixBuilder --> Determinant
        MatrixBuilder --> Transpose
        MatrixBuilder --> Inverse
    end
    
    subgraph "Advanced Matrix Functions"
        Eigenvalues["Eigenvalue Computation"]
        Eigenvectors["Eigenvector Computation"]
        SVD["Singular Value Decomposition"]
        RREF["Reduced Row Echelon Form"]
        
        ElementaryOps --> Eigenvalues
        ElementaryOps --> Eigenvectors
        ElementaryOps --> SVD
        ElementaryOps --> RREF
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:213-283](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:285-314]()

### Calculus Operations

The system handles complex calculus operations including derivatives, integrals, limits, and series:

| Operation | LaTeX Syntax | Implementation |
|-----------|-------------|----------------|
| Derivatives | `\frac{d}{dx}`, `\frac{\partial}{\partial x}` | `sympy.Derivative()` with variable detection |
| Integrals | `\int f(x) dx`, `\int_a^b f(x) dx` | `sympy.Integral()` with bounds |
| Limits | `\lim_{x \to a} f(x)` | `sympy.Limit()` with direction |
| Summations | `\sum_{i=1}^n f(i)` | `sympy.Sum()` with iteration bounds |
| Products | `\prod_{i=1}^n f(i)` | `sympy.Product()` with iteration bounds |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:777-838](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:1033-1071]()

### Variable and Expression Management

The system maintains global state for variable assignments and expression evaluation:

```mermaid
graph LR
    subgraph "Variable Management"
        VarInput["Variable Assignment Input"]
        VarParser["Assignment Parser"]
        VarStorage["Global variances Dict"]
        VarAccess["var Dict Access"]
        
        VarInput --> VarParser
        VarParser --> VarStorage
        VarStorage --> VarAccess
    end
    
    subgraph "Expression Evaluation"
        ExprInput["Expression with Variables"]
        VarSubstitution["Variable Substitution"]
        SymPyEval["SymPy Evaluation"]
        Result["Final Result"]
        
        ExprInput --> VarSubstitution
        VarAccess --> VarSubstitution
        VarSubstitution --> SymPyEval
        SymPyEval --> Result
    end
    
    subgraph "Special Values"
        VariableValues["VARIABLE_VALUES Dict"]
        PercentHandling["Percentage Conversion"]
        ConstantValues["Mathematical Constants"]
        
        VariableValues --> VarSubstitution
        PercentHandling --> VarSubstitution
        ConstantValues --> VarSubstitution
    end
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:24-42](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:82-86]()

## Error Handling and Debugging

### Error Listener System

The system implements a comprehensive error handling mechanism through the `MathErrorListener` class:

```mermaid
graph TD
    subgraph "Error Detection"
        LexerError["Lexer Token Errors"]
        ParserError["Parser Syntax Errors"]
        ConversionError["Conversion Logic Errors"]
    end
    
    subgraph "Error Classification"
        MissingToken["Missing Token Errors"]
        NoViableAlternative["No Viable Alternative"]
        MismatchedToken["Mismatched Token"]
        UnknownError["Unknown Syntax Error"]
    end
    
    subgraph "Error Reporting"
        ErrorFormatter["Error Message Formatter"]
        SourceMarker["Source Position Marker"]
        ExceptionRaiser["Exception with Context"]
    end
    
    LexerError --> MissingToken
    ParserError --> NoViableAlternative
    ParserError --> MismatchedToken
    ConversionError --> UnknownError
    
    MissingToken --> ErrorFormatter
    NoViableAlternative --> ErrorFormatter
    MismatchedToken --> ErrorFormatter
    UnknownError --> ErrorFormatter
    
    ErrorFormatter --> SourceMarker
    SourceMarker --> ExceptionRaiser
```

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:126-149]()

### Debugging and Diagnostics

The system provides debugging capabilities through variable inspection and expression tracing:

| Debug Feature | Function | Purpose |
|---------------|----------|---------|
| Variable State | `variances` global dict | Track variable assignments |
| Variable Access | `var` global dict | String-based variable lookup |
| Expression Tracing | `latex2latex()` | Full conversion with simplification |
| Raw Conversion | `latex2sympy()` | Conversion without simplification |

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:1185-1196]()

## Performance Considerations

### Optimization Strategies

The system implements several performance optimizations for handling complex mathematical expressions:

1. **Lazy Evaluation**: Uses `evaluate=False` parameters to defer symbolic computation
2. **Flat Operations**: Implements `add_flat()` and `mul_flat()` for efficient expression trees
3. **Matrix Specialization**: Separate handling for matrix operations to avoid overhead
4. **Caching**: Global variable storage to avoid repeated parsing

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:316-366](), [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:353-395]()

### Memory Management

The system manages memory through careful handling of SymPy expression objects and global state cleanup mechanisms implemented in the `set_variances()` function for state reset.

**Sources:** [evals/benchmarks/math-evaluation-harness/latex2sympy/latex2sympy2.py:35-42]()