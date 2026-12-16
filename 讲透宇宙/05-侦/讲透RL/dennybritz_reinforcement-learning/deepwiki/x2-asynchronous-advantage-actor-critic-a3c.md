<!-- source: DeepWiki mcp.deepwiki.com · repo dennybritz/reinforcement-learning · extra page Asynchronous Advantage Actor-Critic (A3C) · fetched 2026-11-13 -->

# Asynchronous Advantage Actor-Critic (A3C)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PolicyGradient/a3c/README.md](PolicyGradient/a3c/README.md)
- [PolicyGradient/a3c/estimators.py](PolicyGradient/a3c/estimators.py)
- [PolicyGradient/a3c/policy_monitor.py](PolicyGradient/a3c/policy_monitor.py)
- [PolicyGradient/a3c/train.py](PolicyGradient/a3c/train.py)
- [PolicyGradient/a3c/worker.py](PolicyGradient/a3c/worker.py)

</details>



This document provides a technical overview of the Asynchronous Advantage Actor-Critic (A3C) implementation in the reinforcement learning repository. A3C is an advanced policy gradient method that uses multiple parallel actors to efficiently update a shared policy network. For more basic policy gradient methods, see [Actor-Critic Methods](#3.6.1).

## Overview of A3C

A3C is a policy gradient algorithm introduced by DeepMind in 2016 that addresses two major challenges in deep reinforcement learning: training efficiency and stability. It achieves this by:

1. Running multiple parallel agent instances (workers) that interact with their own copies of the environment
2. Using workers to asynchronously update a global policy network
3. Calculating advantage values to reduce variance in policy updates
4. Employing a shared neural network architecture with separate policy and value outputs

The asynchronous nature of the algorithm eliminates the need for experience replay, making it more memory-efficient than Deep Q-Networks while providing more stable training.

```mermaid
flowchart TD
    subgraph "A3C Architecture"
        GlobalNetworks["Global Networks"] --> Worker1["Worker 1"]
        GlobalNetworks --> Worker2["Worker 2"]
        GlobalNetworks --> WorkerN["Worker N..."]
        
        Worker1 -->|"Update"| GlobalNetworks
        Worker2 -->|"Update"| GlobalNetworks
        WorkerN -->|"Update"| GlobalNetworks
        
        subgraph "Worker Components"
            LocalPolicyNet["Local Policy Network"]
            LocalValueNet["Local Value Network"]
            Environment["Environment"]
        end
        
        GlobalNetworks -->|"Copy Parameters"| LocalPolicyNet & LocalValueNet
        LocalPolicyNet -->|"Select Actions"| Environment
        Environment -->|"States, Rewards"| LocalPolicyNet & LocalValueNet
    end
```

Sources: [PolicyGradient/a3c/README.md](), [PolicyGradient/a3c/train.py:73-103](), [PolicyGradient/a3c/worker.py:53-66]()

## Implementation Components

The A3C implementation consists of several key components:

1. **Estimators (Neural Networks)**: Policy and value function approximators
2. **Workers**: Parallel actors that collect experience and update the global networks
3. **Training Coordinator**: Manages worker threads and global step counting
4. **Policy Monitor**: Evaluates the current policy periodically

```mermaid
classDiagram
    class PolicyEstimator {
        +states
        +targets
        +actions
        +logits
        +probs
        +entropy
        +losses
        +loss
        +train_op
    }
    
    class ValueEstimator {
        +states
        +targets
        +logits
        +losses
        +loss
        +train_op
    }
    
    class Worker {
        +name
        +env
        +policy_net
        +value_net
        +global_counter
        +run(sess, coord, t_max)
        +run_n_steps(n, sess)
        +update(transitions, sess)
    }
    
    class PolicyMonitor {
        +env
        +policy_net
        +eval_once(sess)
        +continuous_eval(eval_every, sess, coord)
    }
    
    Worker --> PolicyEstimator: has local
    Worker --> ValueEstimator: has local
    Worker ..> "Global PolicyEstimator": updates
    Worker ..> "Global ValueEstimator": updates
    PolicyMonitor ..> "Global PolicyEstimator": evaluates
```

Sources: [PolicyGradient/a3c/estimators.py:36-107](), [PolicyGradient/a3c/estimators.py:109-171](), [PolicyGradient/a3c/worker.py:53-94](), [PolicyGradient/a3c/policy_monitor.py:25-43]()

## Neural Network Architecture

The implementation uses a convolutional neural network architecture suitable for processing Atari game frames:

```mermaid
flowchart TD
    Input["Input State\n(84x84x4)"] --> Normalize["Normalize\n(Divide by 255)"]
    Normalize --> SharedNetwork["Shared Network"]
    
    subgraph "SharedNetwork"
        Conv1["Conv1\n16 filters, 8x8, stride 4\nReLU"] --> 
        Conv2["Conv2\n32 filters, 4x4, stride 2\nReLU"] --> 
        FC["Fully Connected\n256 units\nReLU"]
    end
    
    SharedNetwork --> PolicyHead["Policy Head\nFully Connected Layer\nOutputs: num_actions"]
    SharedNetwork --> ValueHead["Value Head\nFully Connected Layer\nOutputs: 1"]
    
    PolicyHead --> SoftmaxOutput["Softmax\nAction Probabilities"]
    ValueHead --> ValueOutput["State Value"]
```

Sources: [PolicyGradient/a3c/estimators.py:4-34](), [PolicyGradient/a3c/estimators.py:36-107](), [PolicyGradient/a3c/estimators.py:109-171]()

## Key Classes and Functions

### PolicyEstimator

The `PolicyEstimator` class approximates the policy function by providing action probabilities for a given state.

Key components:
- Input: Game state (84x84x4 frames)
- Output: Probability distribution over valid actions
- Loss: Policy gradient loss with entropy regularization
- Optimizer: RMSProp (learning rate: 0.00025)

```
PolicyEstimator(num_outputs, reuse=False, trainable=True)
```

Sources: [PolicyGradient/a3c/estimators.py:36-107]()

### ValueEstimator

The `ValueEstimator` class approximates the value function for a given state.

Key components:
- Input: Game state (84x84x4 frames)
- Output: Estimated state value
- Loss: Mean squared error between predicted and target values
- Optimizer: RMSProp (learning rate: 0.00025)

```
ValueEstimator(reuse=False, trainable=True)
```

Sources: [PolicyGradient/a3c/estimators.py:109-171]()

### Worker

The `Worker` class represents an A3C worker thread that runs episodes locally and updates the global shared networks.

Key functions:
- `run`: Main worker loop that collects experience and updates global networks
- `run_n_steps`: Runs n steps in the environment, collecting transitions
- `update`: Updates global policy and value networks using collected experience

```
Worker(name, env, policy_net, value_net, global_counter, discount_factor=0.99, summary_writer=None, max_global_steps=None)
```

Sources: [PolicyGradient/a3c/worker.py:53-94](), [PolicyGradient/a3c/worker.py:95-117](), [PolicyGradient/a3c/worker.py:128-153](), [PolicyGradient/a3c/worker.py:155-209]()

## Training Process

The training process involves multiple workers operating in parallel, each with its own environment instance:

```mermaid
sequenceDiagram
    participant Worker
    participant LocalNets as "Local Policy/Value Nets"
    participant GlobalNets as "Global Policy/Value Nets"
    participant Env as "Environment"
    
    loop Until max_global_steps
        Worker->>GlobalNets: Copy parameters to local nets
        
        loop t_max steps or until episode ends
            Worker->>LocalNets: Get action probabilities
            Worker->>Env: Take action
            Env->>Worker: Return next_state, reward, done
            Worker->>Worker: Store transition
        end
        
        Worker->>Worker: Calculate advantages and value targets
        Worker->>GlobalNets: Apply gradients to update global nets
    end
```

The main training flow:

1. Create global policy and value networks
2. Create multiple worker threads, each with its own environment and local networks
3. Workers collect experience for `t_max` steps (or until episode end)
4. Calculate advantages and value targets for each transition
5. Update global networks with computed gradients
6. Repeat until reaching `max_global_steps`

Sources: [PolicyGradient/a3c/train.py:71-139](), [PolicyGradient/a3c/worker.py:95-117](), [PolicyGradient/a3c/worker.py:155-209]()

## Advantage Calculation and Network Updates

The A3C algorithm uses advantage estimation to reduce variance in policy updates:

1. Collect transitions (state, action, reward, next_state, done) for n steps
2. Bootstrap the value from the last state if the episode is not done
3. Calculate discounted returns (R) for each state
4. Compute advantage A = R - V(s) for each state
5. Update the policy network to maximize action probability weighted by advantage
6. Update the value network to minimize the squared error between predicted values and returns

This implementation adds entropy regularization (0.01 * entropy) to encourage exploration.

Sources: [PolicyGradient/a3c/worker.py:155-209]()

## Specific Implementation Details

### Parameter Sharing and Synchronization

The implementation uses a parameter sharing mechanism between global and local networks:

- Global networks maintain the true parameters updated by all workers
- Each worker has local policy and value networks that are copied from global networks
- Local networks collect gradients based on experience
- These gradients are applied to the global networks asynchronously
- Parameter copying is done at the beginning of each iteration

```python
# Create copy operations (from worker.py)
self.copy_params_op = make_copy_params_op(
  tf.contrib.slim.get_variables(scope="global", collection=tf.GraphKeys.TRAINABLE_VARIABLES),
  tf.contrib.slim.get_variables(scope=self.name+'/', collection=tf.GraphKeys.TRAINABLE_VARIABLES))

# Create training operations
self.vnet_train_op = make_train_op(self.value_net, self.global_value_net)
self.pnet_train_op = make_train_op(self.policy_net, self.global_policy_net)
```

Sources: [PolicyGradient/a3c/worker.py:86-91](), [PolicyGradient/a3c/worker.py:24-38](), [PolicyGradient/a3c/worker.py:39-50]()

### Parallelism Management

The implementation uses TensorFlow's threading mechanism for parallelism:

- A coordinator manages all worker threads
- The number of worker threads is set to the number of CPU cores by default
- Each worker operates independently on its own copy of the environment
- The global networks are placed on the CPU to allow easy sharing

```python
# Set the number of workers
NUM_WORKERS = multiprocessing.cpu_count()
if FLAGS.parallelism:
  NUM_WORKERS = FLAGS.parallelism

# Create worker threads
worker_threads = []
for worker in workers:
  worker_fn = lambda worker=worker: worker.run(sess, coord, FLAGS.t_max)
  t = threading.Thread(target=worker_fn)
  t.start()
  worker_threads.append(t)
```

Sources: [PolicyGradient/a3c/train.py:54-57](), [PolicyGradient/a3c/train.py:125-135]()

## Policy Evaluation

The implementation includes a `PolicyMonitor` that periodically evaluates the current policy:

- Runs complete episodes using the current policy
- Records total reward and episode length
- Saves these metrics to TensorBoard
- Optionally saves checkpoint files
- Creates videos of evaluation episodes

This allows tracking the learning progress over time.

Sources: [PolicyGradient/a3c/train.py:109-113](), [PolicyGradient/a3c/train.py:134-135](), [PolicyGradient/a3c/policy_monitor.py:67-98](), [PolicyGradient/a3c/policy_monitor.py:100-110]()

## Running the A3C Implementation

The implementation can be run with the following command:

```bash
./train.py --model_dir /tmp/a3c --env Breakout-v0 --t_max 5 --eval_every 300 --parallelism 8
```

Key parameters:
- `model_dir`: Directory to write TensorBoard summaries and videos
- `env`: Name of the Gym Atari environment
- `t_max`: Number of steps before performing a network update
- `eval_every`: Evaluate the policy every N seconds
- `parallelism`: Number of worker threads to run

Progress can be monitored using TensorBoard:

```bash
tensorboard --logdir=/tmp/a3c
```

Sources: [PolicyGradient/a3c/README.md:3-13](), [PolicyGradient/a3c/train.py:27-33]()

## Summary

The A3C implementation in this repository follows the architecture outlined in the original paper, with several key components:

1. Shared convolutional neural network for state processing
2. Separate policy and value function outputs
3. Multiple asynchronous worker threads collecting experience
4. Advantage calculation for variance reduction
5. Entropy regularization for exploration
6. Policy evaluation for monitoring progress

The implementation demonstrates how parallelism can be used to accelerate and stabilize reinforcement learning by removing the need for experience replay and allowing multiple agents to explore different parts of the environment simultaneously.

---

