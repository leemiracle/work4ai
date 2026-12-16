<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · page 2 SPIRAL Training System · fetched 2026-12-07 -->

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

