<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/seed_rl · page 3 Reinforcement Learning Algorithms · fetched 2026-11-24 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/r2d2/learner.py](agents/r2d2/learner.py)
- [agents/sac/learner.py](agents/sac/learner.py)
- [agents/vtrace/learner.py](agents/vtrace/learner.py)
- [atari/r2d2_main.py](atari/r2d2_main.py)
- [dmlab/vtrace_main.py](dmlab/vtrace_main.py)
- [football/vtrace_main.py](football/vtrace_main.py)

</details>



This page documents the reinforcement learning algorithms implemented in the SEED RL framework. It covers the theoretical background, implementation details, and practical usage of each algorithm. For information about the overall SEED RL architecture and how these algorithms fit into it, see [SEED RL Overview](#1) and [Architecture](#1.1).

## Overview of SEED RL Algorithms

SEED RL implements three primary reinforcement learning algorithms, each optimized for different types of learning problems:

1. **V-trace (IMPALA)**: An on-policy algorithm designed for distributed training with correction for policy lag
2. **Soft Actor-Critic (SAC)**: An off-policy algorithm optimized for continuous control tasks with maximum entropy reinforcement learning
3. **Recurrent Replay Distributed DQN (R2D2)**: An off-policy value-based algorithm extending DQN with recurrent networks for partially observable environments

Each algorithm is implemented within SEED RL's actor-learner architecture, where multiple actors collect experience in parallel while a centralized learner updates the policy.

```mermaid
flowchart LR
    subgraph "SEED RL Algorithm Framework"
        direction TB
        
        actors["Actors"]
        learner["Learner"]
        
        subgraph "Algorithms"
            vtrace["V-trace\n(On-policy)"]
            sac["Soft Actor-Critic\n(Off-policy)"]
            r2d2["R2D2\n(Off-policy)"]
        end
        
        actors -->|"Environment Interactions"| learner
        learner --> vtrace & sac & r2d2
        vtrace & sac & r2d2 -->|"Policy Updates"| actors
    end
```

Sources: [agents/vtrace/learner.py](), [agents/sac/learner.py](), [agents/r2d2/learner.py]()

## V-trace Algorithm

V-trace is an on-policy actor-critic algorithm designed for distributed reinforcement learning. It addresses the challenge of policy lag in distributed systems by using importance sampling to correct for differences between the behavior policy (used by actors) and the target policy (being learned).

### Core Components and Flow

```mermaid
flowchart TD
    subgraph "V-trace Algorithm"
        direction TB
        
        envData["Environment Data"] --> targetLogProbs["Target Action Log Probs"]
        envData --> behaviorLogProbs["Behavior Action Log Probs"]
        
        targetLogProbs & behaviorLogProbs & rewards["Rewards"] & discounts["Discounts"] & values["Values"] -->|"vtrace.from_importance_weights()"| vtraceReturns["V-trace Returns"]
        
        vtraceReturns --> policyLoss["Policy Loss\n-log_probs * pg_advantages"]
        vtraceReturns --> valueLoss["Value Function Loss\n0.5 * (vs - baseline)²"]
        
        policyLoss & valueLoss & entropyLoss["Entropy Loss"] & klLoss["KL Divergence Loss"] --> totalLoss["Total Loss"]
        
        totalLoss -->|"optimizer.apply_gradients()"| policyUpdate["Policy Update"]
    end
```

V-trace calculates target values using importance sampling ratios to correct for the off-policy data while maintaining stability. In SEED RL, the implementation follows these key steps:

1. **Calculate importance sampling ratios**: Compute the ratio between target policy probabilities and behavior policy probabilities
2. **Compute V-trace returns**: Apply truncated importance sampling to calculate advantage estimates
3. **Update the policy**: Using policy gradient with the calculated advantages
4. **Update the value function**: Using the V-trace returns as targets

### Key Implementation Details

The V-trace algorithm in SEED RL is implemented in `compute_loss()` function in the vtrace learner:

```python
# Calculate importance ratios
target_action_log_probs = parametric_action_distribution.log_prob(
    learner_outputs.policy_logits, agent_outputs.action)
behaviour_action_log_probs = parametric_action_distribution.log_prob(
    agent_outputs.policy_logits, agent_outputs.action)

# Compute V-trace returns
vtrace_returns = vtrace.from_importance_weights(
    target_action_log_probs=target_action_log_probs,
    behaviour_action_log_probs=behaviour_action_log_probs,
    discounts=discounts,
    rewards=rewards,
    values=learner_outputs.baseline,
    bootstrap_value=bootstrap_value,
    lambda_=FLAGS.lambda_)

# Policy loss based on Policy Gradients
policy_loss = -tf.reduce_mean(target_action_log_probs * 
                             tf.stop_gradient(vtrace_returns.pg_advantages))
```

Main configurable parameters include:
- `entropy_cost`: Controls exploration through entropy regularization
- `lambda_`: Controls the bias-variance tradeoff in advantage estimation
- `discounting`: Standard RL discount factor
- `baseline_cost`: Weight for the value function loss

Sources: [agents/vtrace/learner.py:73-159](), [football/vtrace_main.py](), [dmlab/vtrace_main.py]()

## Soft Actor-Critic (SAC) Algorithm

Soft Actor-Critic is an off-policy actor-critic algorithm based on the maximum entropy reinforcement learning framework. It is particularly effective for continuous control tasks, adding an entropy maximization term to the standard RL objective to encourage exploration.

### Core Components and Flow

```mermaid
flowchart TD
    subgraph "Soft Actor-Critic Algorithm"
        direction TB
        
        envOutputs["Environment Outputs"] --> actionParams["Action Parameters"]
        actionParams -->|"parametric_action_distribution.sample()"| action["Action"]
        
        action & envOutputs -->|"agent.get_Q()"| qAction["Q-Values for Action"]
        actionParams -->|"parametric_distribution.log_prob()"| logpAction["Log Prob of Action"]
        
        qAction & logpAction -->|"min_q - entropy_cost * logp_action"| actorObjective["Actor Objective"]
        
        subgraph "Critic Updates"
            rewards["Rewards"] & discounts["Discounts"] & nextV["Next State Value\n(from target network)"] -->|"rewards + discounts * next_v"| targetQ["Target Q-Values"]
            qOldAction["Current Q Prediction"] & targetQ -->|"MSE Loss"| qLoss["Q-Function Loss"]
        end
        
        subgraph "Value Updates"
            actorObjective -->|"stop_gradient"| targetV["Target V-Values"]
            v["V-Function Prediction"] & targetV -->|"MSE Loss"| vLoss["V-Function Loss"]
        end
        
        actorObjective -->|"Policy Gradients or\nReparameterization Trick"| actorLoss["Actor Loss"]
        
        qLoss & vLoss & actorLoss & entropyAdjustment["Entropy Adjustment Loss"] --> totalLoss["Total Loss"]
        
        totalLoss -->|"optimizer.apply_gradients()"| policyUpdate["Policy Update"]
    end
```

### Key Implementation Details

SAC in SEED RL supports both continuous and discrete action spaces and includes several advanced features:

1. **Twin Q-functions**: Mitigates overestimation bias common in value-based methods
2. **Automatic entropy tuning**: Adjusts the entropy weight automatically to achieve a desired entropy level
3. **Support for both reparameterizable and non-reparameterizable distributions**: Enables SAC to be used with various action spaces
4. **Flexible bootstrapping**: Can bootstrap from either Q-values or V-values
5. **Optional Hindsight Experience Replay (HER)**: Improves sample efficiency in sparse reward settings

Core SAC components in the implementation:

```python
# Actor loss calculation
min_q = tf.reduce_min(q_action, axis=-1)  # min over 2 critics
actor_objective = (min_q - tf.stop_gradient(agent.entropy_cost()) * logp_action)

if parametric_action_distribution.reparametrizable:  # DDPG-style gradient
    grad_action = tape.gradient(min_q, action)
    actor_loss = -tf.reduce_mean(tf.stop_gradient(grad_action) * action)
    actor_loss -= (tf.stop_gradient(agent.entropy_cost()) * tf.reduce_mean(entropy))
else:  # policy gradients
    advantage = tf.stop_gradient(actor_objective - v)
    advantage -= tf.reduce_mean(advantage)
    advantage /= tf.math.reduce_std(advantage) + 0.001
    actor_loss = -tf.reduce_mean(advantage * logp_action)
```

Main configurable parameters include:
- `entropy_cost`: Weight for the entropy term in the objective
- `target_entropy`: Target entropy level for automatic entropy tuning
- `bootstrap_net`: Whether to bootstrap from Q-values ('q') or V-values ('v')
- `polyak`: Coefficient for soft target network updates

Sources: [agents/sac/learner.py:110-221](), [agents/sac/learner.py:301-307]()

## Recurrent Replay Distributed DQN (R2D2) Algorithm

R2D2 is an off-policy value-based algorithm that combines several advances in deep reinforcement learning. It extends DQN with recurrent networks to handle partial observability and implements distributed training for improved efficiency.

### Core Components and Flow

```mermaid
flowchart TD
    subgraph "R2D2 Algorithm"
        direction TB
        
        envData["Environment Data"] --> burnIn["Burn-in Phase\n(Update RNN state)"]
        burnIn --> trainingOutput["Training Network\nQ-Values"]
        burnIn --> targetOutput["Target Network\nQ-Values"]
        
        trainingOutput -->|"argmax_a Q(s,a)"| bestActions["Best Actions"]
        bestActions & targetOutput -->|"Q_target(s, argmax_a Q(s,a))"| targetQ["Target Q-Values"]
        
        targetQ & rewards["Rewards"] & discounts["Discounts"] -->|"n_step_bellman_target()"| bellmanTarget["n-step Bellman Targets"]
        
        qPrediction["Q-Value Predictions"] & bellmanTarget -->|"MSE Loss"| tdErrors["TD Errors"]
        
        tdErrors -->|"eta * max(errors) + (1-eta) * mean(errors)"| priorities["Sample Priorities"]
        
        tdErrors -->|"Squared Loss"| loss["Loss Function"]
        
        loss -->|"optimizer.apply_gradients()"| networkUpdate["Network Update"]
    end
```

### Key Implementation Details

R2D2 incorporates multiple improvements over standard DQN:

1. **Double Q-learning**: Reduces overestimation by using separate networks for action selection and evaluation
2. **Dueling network architecture**: Separate estimation of state values and action advantages
3. **Prioritized replay**: Samples important transitions more frequently based on TD error
4. **Value function rescaling**: Stabilizes learning with large reward scales
5. **Recurrent state handling**: Stores and processes RNN states for handling partial observability
6. **n-step returns**: Uses multi-step targets for faster reward propagation
7. **Distributed training**: Parallelized experience collection and learning

The implementation applies value function rescaling to handle large reward scales:

```python
def value_function_rescaling(x):
  """Value function rescaling per R2D2 paper, table 2."""
  eps = FLAGS.value_function_rescaling_epsilon
  return tf.math.sign(x) * (tf.math.sqrt(tf.math.abs(x) + 1.) - 1.) + eps * x

def inverse_value_function_rescaling(x):
  """See Proposition A.2 in paper "Observe and Look Further"."""
  eps = FLAGS.value_function_rescaling_epsilon
  return tf.math.sign(x) * (
      tf.math.square(((tf.math.sqrt(
          1. + 4. * eps * (tf.math.abs(x) + 1. + eps))) - 1.) / (2. * eps)) -
      1.)
```

R2D2 also features epsilon-greedy exploration with per-environment epsilon values:

```python
def get_envs_epsilon(env_ids, num_training_envs, num_eval_envs, eval_epsilon):
  """Per-environment epsilon as in Apex and R2D2."""
  # <float32>[num_training_envs + num_eval_envs]
  epsilons = tf.concat(
      [tf.math.pow(0.4, tf.linspace(1., 8., num=num_training_envs)),
       tf.constant([eval_epsilon] * num_eval_envs)],
      axis=0)
  return tf.gather(epsilons, env_ids)
```

Main configurable parameters include:
- `n_steps`: Number of steps for n-step returns
- `burn_in`: Length of the RNN burn-in prefix
- `priority_exponent`: Used when sampling from the replay buffer
- `importance_sampling_exponent`: For correcting priority bias
- `value_function_rescaling_epsilon`: Controls rescaling of value function

Sources: [agents/r2d2/learner.py:179-193](), [agents/r2d2/learner.py:129-149](), [agents/r2d2/learner.py:195-255](), [atari/r2d2_main.py]()

## Algorithm Selection Guide

The SEED RL framework provides multiple algorithms suited for different types of environments and learning challenges. Here's a guide to help select the appropriate algorithm:

```mermaid
flowchart TD
    start["Start"] --> actionSpaceQ["What is the action space?"]
    
    actionSpaceQ -->|"Continuous"| sacRecommended["SAC Recommended"]
    actionSpaceQ -->|"Discrete"| observabilityQ["Is the environment\npartially observable?"]
    
    observabilityQ -->|"Yes"| r2d2Recommended["R2D2 Recommended"]
    observabilityQ -->|"No"| distributedQ["Is distributed\ntraining critical?"]
    
    distributedQ -->|"Yes"| vtraceRecommended["V-trace Recommended"]
    distributedQ -->|"No"| furtherConsiderations["Consider other factors:\n- Sample efficiency\n- Stability requirements\n- Exploration needs"]
    
    furtherConsiderations --> finalDecision["Final Algorithm Selection"]
```

### Algorithm Comparison Table

| Feature | V-trace | SAC | R2D2 |
|---------|---------|-----|------|
| **Type** | On-policy | Off-policy | Off-policy |
| **Action Space** | Discrete/Continuous | Primarily Continuous | Discrete |
| **Architecture** | Actor-Critic | Actor-Critic | Value-based |
| **Key Strength** | Distributed training, policy lag correction | Sample efficiency, exploration, stability | Handling partial observability |
| **Suitable Environments** | DeepMind Lab, Google Research Football | MuJoCo, continuous control tasks | Atari, sequential decision problems |
| **Experience Replay** | No | Yes | Yes (Prioritized) |
| **Recurrent Networks** | Optional | Optional | Core component |
| **Implementation File** | `agents/vtrace/learner.py` | `agents/sac/learner.py` | `agents/r2d2/learner.py` |

Sources: [agents/vtrace/learner.py](), [agents/sac/learner.py](), [agents/r2d2/learner.py]()

## Integration with SEED RL Framework

The algorithms are tightly integrated with SEED RL's distributed architecture, sharing common components while maintaining algorithm-specific logic.

```mermaid
flowchart LR
    subgraph "SEED RL Framework Integration"
        direction TB
        
        subgraph "Actor System"
            actorLoop["actor_loop()"] --> envInteractions["Environment Interactions"]
            envInteractions --> grpcClient["gRPC Client"]
        end
        
        subgraph "Common Components"
            unrollStore["UnrollStore"] 
            prioritizedReplay["PrioritizedReplay"]
            her["HER (optional)"]
            parametricDist["ParametricDistributions"]
        end
        
        subgraph "Algorithm-Specific Learners"
            vTraceLearner["agents/vtrace/learner.py\nlearner_loop()"]
            sacLearner["agents/sac/learner.py\nlearner_loop()"]
            r2d2Learner["agents/r2d2/learner.py\nlearner_loop()"]
        end
        
        grpcClient <--> vTraceLearner & sacLearner & r2d2Learner
        
        vTraceLearner & sacLearner & r2d2Learner --> parametricDist
        vTraceLearner --> unrollStore
        sacLearner --> unrollStore --> prioritizedReplay & her
        r2d2Learner --> unrollStore --> prioritizedReplay
    end
```

Sources: [agents/vtrace/learner.py:170-481](), [agents/sac/learner.py:324-650](), [agents/r2d2/learner.py:480-896]()

## Conclusion

SEED RL implements three powerful reinforcement learning algorithms (V-trace, SAC, and R2D2), each with specific strengths for different learning scenarios. The framework provides a flexible architecture that allows these algorithms to be used with various environments, from Atari games to continuous control tasks. By selecting the appropriate algorithm and configuring its parameters, users can effectively tackle a wide range of reinforcement learning problems.

For detailed information about the neural network architectures used with these algorithms, see [Neural Network Architectures](#4), and for environment-specific integrations, see [Environments](#5).

---

