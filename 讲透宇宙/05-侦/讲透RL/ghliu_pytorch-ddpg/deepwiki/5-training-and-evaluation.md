<!-- source: DeepWiki mcp.deepwiki.com · repo ghliu/pytorch-ddpg · page 5 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluator.py](evaluator.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This page documents the training and evaluation system that orchestrates the DDPG learning process. It covers the main training loop, testing workflow, and performance evaluation capabilities implemented in the repository. The training system coordinates between the DDPG agent, environment wrapper, and evaluation components to provide a complete reinforcement learning pipeline.

For detailed information about the core DDPG algorithm implementation, see [Core DDPG Components](#3). For environment interface details, see [Environment Interface](#4). For utility functions supporting the training process, see [Utilities and Helpers](#6).

## Training Workflow Overview

The training system is implemented primarily in the `train()` function within [main.py:16-75](). This function orchestrates the complete DDPG training pipeline, including warmup phase, policy updates, periodic evaluation, and model persistence.

### Training Workflow Diagram

```mermaid
flowchart TD
    START["train() function"] --> INIT["Initialize episode variables"]
    INIT --> RESET_CHECK{"observation == None?"}
    RESET_CHECK -->|Yes| ENV_RESET["env.reset()"]
    RESET_CHECK -->|No| ACTION_SELECT
    
    ENV_RESET --> AGENT_RESET["agent.reset(observation)"]
    AGENT_RESET --> ACTION_SELECT
    
    ACTION_SELECT{"step <= warmup?"}
    ACTION_SELECT -->|Yes| RANDOM_ACTION["agent.random_action()"]
    ACTION_SELECT -->|No| SELECT_ACTION["agent.select_action(observation)"]
    
    RANDOM_ACTION --> ENV_STEP
    SELECT_ACTION --> ENV_STEP
    ENV_STEP["env.step(action)"] --> OBSERVE["agent.observe(reward, observation2, done)"]
    
    OBSERVE --> UPDATE_CHECK{"step > warmup?"}
    UPDATE_CHECK -->|Yes| POLICY_UPDATE["agent.update_policy()"]
    UPDATE_CHECK -->|No| VALIDATE_CHECK
    POLICY_UPDATE --> VALIDATE_CHECK
    
    VALIDATE_CHECK{"step % validate_steps == 0?"}
    VALIDATE_CHECK -->|Yes| RUN_EVALUATE["evaluate(env, policy)"]
    VALIDATE_CHECK -->|No| SAVE_CHECK
    RUN_EVALUATE --> SAVE_CHECK
    
    SAVE_CHECK{"step % (num_iterations/3) == 0?"}
    SAVE_CHECK -->|Yes| SAVE_MODEL["agent.save_model(output)"]
    SAVE_CHECK -->|No| UPDATE_VARS
    SAVE_MODEL --> UPDATE_VARS
    
    UPDATE_VARS["Update step, episode_steps, episode_reward"] --> DONE_CHECK{"done?"}
    DONE_CHECK -->|No| CONTINUE_CHECK{"step < num_iterations?"}
    DONE_CHECK -->|Yes| EPISODE_END["Reset episode variables"]
    
    EPISODE_END --> CONTINUE_CHECK
    CONTINUE_CHECK -->|Yes| RESET_CHECK
    CONTINUE_CHECK -->|No| END["Training Complete"]
```

Sources: [main.py:16-75]()

### Key Training Components

| Component | Function/Class | Purpose |
|-----------|---------------|---------|
| Main Training Loop | `train()` | Orchestrates entire training process |
| Warmup Phase | [main.py:29-30]() | Random action sampling before policy updates |
| Policy Updates | [main.py:42-43]() | DDPG agent learning from experience |
| Validation | [main.py:46-49]() | Periodic performance evaluation |
| Model Saving | [main.py:52-53]() | Intermediate model checkpoints |

Sources: [main.py:16-75]()

## Testing Workflow

The testing system is implemented in the `test()` function within [main.py:76-86](). This function loads a trained model and evaluates its performance across multiple episodes without exploration noise.

### Testing Process Flow

```mermaid
flowchart TD
    TEST_START["test() function"] --> LOAD_MODEL["agent.load_weights(model_path)"]
    LOAD_MODEL --> SET_EVAL_MODE["agent.is_training = False; agent.eval()"]
    SET_EVAL_MODE --> CREATE_POLICY["policy = lambda x: agent.select_action(x, decay_epsilon=False)"]
    
    CREATE_POLICY --> EPISODE_LOOP["for i in range(num_episodes)"]
    EPISODE_LOOP --> RUN_EVALUATE["evaluate(env, policy, debug=debug, visualize=visualize, save=False)"]
    RUN_EVALUATE --> LOG_RESULT{"debug?"}
    LOG_RESULT -->|Yes| PRINT_REWARD["prYellow('[Evaluate] #{}: mean_reward:{}')"]
    LOG_RESULT -->|No| NEXT_EPISODE
    PRINT_REWARD --> NEXT_EPISODE
    
    NEXT_EPISODE --> MORE_EPISODES{"i < num_episodes - 1?"}
    MORE_EPISODES -->|Yes| EPISODE_LOOP
    MORE_EPISODES -->|No| TEST_END["Testing Complete"]
```

Sources: [main.py:76-86]()

### Testing Configuration

The testing process supports several key configurations:

- **Model Loading**: Uses `agent.load_weights()` to restore trained parameters
- **Evaluation Mode**: Sets `agent.is_training = False` to disable training behavior
- **Deterministic Policy**: Uses `decay_epsilon=False` to eliminate exploration noise
- **Visualization**: Optional environment rendering via `visualize=True`

Sources: [main.py:78-81]()

## Evaluation System Architecture

The evaluation system is implemented in the `Evaluator` class within [evaluator.py:8-70](). This component provides standardized performance assessment and progress tracking throughout training.

### Evaluator Class Integration

```mermaid
graph TB
    subgraph "Training Context"
        TRAIN_FUNC["train() function"]
        AGENT["DDPG agent"]
        ENV["NormalizedEnv env"]
    end
    
    subgraph "Evaluator Class"
        EVALUATOR["Evaluator.__init__()"]
        CALL_METHOD["Evaluator.__call__()"]
        SAVE_RESULTS["Evaluator.save_results()"]
        RESULTS_ARRAY["self.results numpy.array"]
    end
    
    subgraph "Output Artifacts"
        PNG_PLOT["validate_reward.png"]
        MAT_DATA["validate_reward.mat"]
    end
    
    TRAIN_FUNC --> EVALUATOR
    EVALUATOR --> CALL_METHOD
    CALL_METHOD --> AGENT
    CALL_METHOD --> ENV
    CALL_METHOD --> RESULTS_ARRAY
    CALL_METHOD --> SAVE_RESULTS
    SAVE_RESULTS --> PNG_PLOT
    SAVE_RESULTS --> MAT_DATA
```

Sources: [evaluator.py:8-70](), [main.py:136-137]()

### Evaluator Parameters

| Parameter | Type | Purpose | Source Line |
|-----------|------|---------|-------------|
| `num_episodes` | int | Episodes per evaluation run | [evaluator.py:10]() |
| `interval` | int | Training steps between evaluations | [evaluator.py:13]() |
| `save_path` | str | Directory for output files | [evaluator.py:14]() |
| `max_episode_length` | int | Episode length limit | [evaluator.py:12]() |

Sources: [evaluator.py:10-15]()

### Evaluation Process

The evaluation process is implemented in the `__call__` method and follows this sequence:

1. **Episode Loop**: Runs `self.num_episodes` evaluation episodes
2. **Policy Execution**: Uses the provided policy function for action selection  
3. **Reward Accumulation**: Tracks episode rewards in `result` array
4. **Results Storage**: Updates `self.results` with new performance data
5. **Visualization**: Generates performance plots and saves data files

Sources: [evaluator.py:17-57]()

## Performance Monitoring and Visualization

The evaluation system automatically generates performance visualizations through the `save_results()` method.

### Visualization Output

The system produces two types of output files:

- **PNG Plot**: Error bar plot showing mean reward ± standard deviation over training steps
- **MAT File**: MATLAB-compatible data file containing raw results array

### Plot Generation Process

```mermaid
flowchart LR
    RESULTS_ARRAY["self.results array"] --> COMPUTE_STATS["Calculate mean and std"]
    COMPUTE_STATS --> CREATE_X["x = training steps"]
    CREATE_X --> MATPLOTLIB["plt.errorbar(x, y, yerr=error)"]
    MATPLOTLIB --> SAVE_PNG["plt.savefig(fn+'.png')"]
    
    RESULTS_ARRAY --> SAVE_MAT["savemat(fn+'.mat', {'reward':self.results})"]
```

Sources: [evaluator.py:59-70]()

## Integration with Command Line Interface

The training and evaluation system integrates with the command line interface through several key parameters:

| Argument | Default | Purpose | Usage in Training |
|----------|---------|---------|-------------------|
| `--mode` | 'train' | Operation mode | Selects `train()` vs `test()` function |
| `--train_iter` | 200000 | Training iterations | Passed to `train()` as `num_iterations` |
| `--validate_episodes` | 20 | Episodes per evaluation | Used by `Evaluator.__init__()` |
| `--validate_steps` | 2000 | Steps between evaluations | Controls validation frequency |
| `--warmup` | 100 | Random action steps | Warmup phase duration |
| `--max_episode_length` | 500 | Episode length limit | Environment termination condition |

Sources: [main.py:92-116](), [main.py:139-145]()

## Training Progress and Model Persistence

The training system implements automatic model saving at regular intervals to ensure progress is preserved:

- **Checkpoint Frequency**: Models saved every `num_iterations/3` steps
- **Save Location**: Uses `args.output` directory structure  
- **Final Model**: Saved at training completion via `agent.save_model()`

The model persistence integrates with the utility function `get_output_folder()` to create organized directory structures for different experimental runs.

Sources: [main.py:52-53](), [main.py:121]()

---

