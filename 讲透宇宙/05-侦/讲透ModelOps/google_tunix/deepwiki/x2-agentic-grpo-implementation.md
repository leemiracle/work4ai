<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · extra page Agentic GRPO Implementation · fetched 2026-11-28 -->

# Agentic GRPO Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/deepscaler/train_deepscaler_nb.py](examples/deepscaler/train_deepscaler_nb.py)
- [examples/deepswe/train_deepswe_nb.py](examples/deepswe/train_deepswe_nb.py)
- [tests/experimental/worker/trainer_worker_test.py](tests/experimental/worker/trainer_worker_test.py)
- [tests/rl/agentic/agentic_grpo_learner_test.py](tests/rl/agentic/agentic_grpo_learner_test.py)
- [tests/rl/agentic/agentic_rl_learner_test.py](tests/rl/agentic/agentic_rl_learner_test.py)
- [tests/rl/agentic/agentic_utils_test.py](tests/rl/agentic/agentic_utils_test.py)
- [tests/rl/agentic/trajectory/trajectory_collect_engine_test.py](tests/rl/agentic/trajectory/trajectory_collect_engine_test.py)
- [tests/rl/packing_test.py](tests/rl/packing_test.py)
- [tunix/rl/agentic/agentic_grpo_learner.py](tunix/rl/agentic/agentic_grpo_learner.py)
- [tunix/rl/agentic/agentic_rl_learner.py](tunix/rl/agentic/agentic_rl_learner.py)
- [tunix/rl/agentic/agents/agent_types.py](tunix/rl/agentic/agents/agent_types.py)
- [tunix/rl/agentic/trajectory/trajectory_collect_engine.py](tunix/rl/agentic/trajectory/trajectory_collect_engine.py)
- [tunix/rl/agentic/utils.py](tunix/rl/agentic/utils.py)

</details>



This page documents the implementation of Group Relative Policy Optimization (GRPO) for agentic reinforcement learning tasks in Tunix. Agentic GRPO extends standard GRPO to support multi-turn agent-environment interactions where the model acts as an agent that can observe feedback, take sequential actions, handle policy versioning, off-policy filtering, and truncated importance sampling.

For standard (non-agentic) GRPO training on single-turn completion tasks, see [GRPO and PPO Learners](#4.2.2). For the base infrastructure components (trajectory collection, orchestration), see [Agentic RL Architecture](#4.3.1).

## Overview

Agentic GRPO implements policy optimization for multi-turn conversational tasks where:
- An LLM-based agent interacts with an environment over multiple steps
- Each step produces an observation, reward, and done signal
- Complete trajectories (episodes) are collected and used for training
- Multiple trajectories per prompt are generated to compute group-relative advantages
- Training supports truncated importance-sampling (TIS) for residual mismatch correction between the rollout sampler and the trainer's recomputed log-probabilities

Sources: [tunix/rl/agentic/agentic_grpo_learner.py:15-28]()

## Core Components

### GRPOLearner and GRPOConfig

`GRPOLearner` orchestrates generating multiple text completions per prompt, computing rewards/advantages via the GRPO algorithm, and training the actor model. `GRPOConfig` defines hyperparameters such as `num_generations`, `num_iterations`, `beta`, `epsilon`, `sampler_is`, and `sampler_is_threshold`.

```mermaid
graph TB
    subgraph "Code Entity Space: tunix/rl/agentic/agentic_grpo_learner.py"
        AgenticRLLearner["AgenticRLLearner"]
        GRPOLearner["GRPOLearner"]
        GRPOConfig["GRPOConfig"]
        
        AgenticRLLearner --> GRPOLearner
        GRPOConfig -.configures.-> GRPOLearner
    end
    
    subgraph "Natural Language Space: Algorithm Configuration"
        ConfigDesc["Defines num_generations (G),<br/>num_iterations (μ), KL beta,<br/>epsilon clipping, and TIS settings"]
        GRPOConfig -.-> ConfigDesc
    end
```

Sources: [tunix/rl/agentic/agentic_grpo_learner.py:62-152](), [tunix/rl/agentic/agentic_rl_learner.py:101-110]()

### Truncated Importance Sampling (TIS) & Force On-Policy Ratio

When training off-policy or using separate rollout engines, mismatch between the rollout sampler and trainer log-probabilities can destabilize gradient updates. `GRPOConfig` exposes parameters to mitigate this:
- `sampler_is`: Set to `"token"` to enable per-token Truncated Importance Sampling (TIS) weights. It computes detached weights $w_t = \text{clip}(\exp(\text{clip}(\text{trainer\_logp}_t - \text{sampler\_logp}_t, \pm 20)), \text{max}=\text{threshold})$.
- `force_on_policy_ratio`: Pins the surrogate ratio to $1.0$ by setting $\text{old\_logp} := \text{stop\_gradient}(\text{current\_logp})$ when `num_iterations == 1`.

Sources: [tunix/rl/agentic/agentic_grpo_learner.py:88-146]()

## Trajectory Collection and Multi-Turn Episodes

The `TrajectoryCollectEngine` facilitates asynchronous collection of rollouts by managing the interaction loop between an LLM-based agent and an environment.

```mermaid
graph TB
    subgraph "Code Entity Space: trajectory_collect_engine.py"
        TCE["TrajectoryCollectEngine"]
        Agent["ConversationAgentBase"]
        Env["BaseTaskEnv"]
        RolloutOut["base_rollout.RolloutOutput"]
        
        TCE --> Agent
        TCE --> Env
        Agent --> RolloutOut
    end
    
    subgraph "Natural Language Space: Multi-Turn Execution"
        Loop["Reset → Step Loop → Final Reward → MC Return Calculation"]
        TCE -.-> Loop
    end
```

Sources: [tunix/rl/agentic/trajectory/trajectory_collect_engine.py:43-112](), [tunix/rl/agentic/agents/base_agent.py](), [tunix/rl/agentic/environments/base_environment.py]()

## Testing and Validation

The test suite in `tests/rl/agentic/agentic_grpo_learner_test.py` validates components such as `GRPOLearner`, exception propagation, mock vocabularies, and trajectory collection mechanics.

Sources: [tests/rl/agentic/agentic_grpo_learner_test.py:1-225]()

## Sources
- [tunix/rl/agentic/agentic_grpo_learner.py]()
- [tunix/rl/agentic/trajectory/trajectory_collect_engine.py]()
- [tunix/rl/agentic/agentic_rl_learner.py]()
- [tests/rl/agentic/agentic_grpo_learner_test.py]()

---

