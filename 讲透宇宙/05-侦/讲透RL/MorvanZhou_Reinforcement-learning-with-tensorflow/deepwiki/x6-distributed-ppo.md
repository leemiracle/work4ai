<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page Distributed PPO · fetched 2026-11-13 -->

# Distributed PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/12_Proximal_Policy_Optimization/DPPO.py](contents/12_Proximal_Policy_Optimization/DPPO.py)
- [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py](contents/12_Proximal_Policy_Optimization/discrete_DPPO.py)
- [experiments/Robot_arm/DPPO.py](experiments/Robot_arm/DPPO.py)

</details>



## Purpose and Overview

This document describes the Distributed Proximal Policy Optimization (DPPO) implementation in this codebase. DPPO extends the standard PPO algorithm (covered in [PPO: Proximal Policy Optimization](#2.3.5)) by distributing data collection across multiple parallel workers while centralizing policy updates, improving sample efficiency and training speed. The implementation follows design principles from DeepMind's DPPO paper: "Emergence of Locomotion Behaviours in Rich Environments."

## System Architecture

DPPO uses a distributed architecture with multiple worker processes that collect experience in parallel, while a central process updates the policy. This approach helps gather diverse experiences efficiently and speeds up training.

```mermaid
graph TD
    subgraph "Global Components"
        GPPO["Global PPO Network"]
        QUEUE["Experience Queue"]
        UPDATES["Update Thread"]
    end
    
    subgraph "Synchronization"
        UE["UPDATE_EVENT"]
        RE["ROLLING_EVENT"]
        COORD["Coordinator"]
    end
    
    subgraph "Workers"
        W1["Worker 1"]
        W2["Worker 2"]
        W3["Worker 3"]
        W4["Worker 4"]
    end
    
    W1 -->|"Put data"| QUEUE
    W2 -->|"Put data"| QUEUE
    W3 -->|"Put data"| QUEUE
    W4 -->|"Put data"| QUEUE
    
    QUEUE -->|"Get batched data"| UPDATES
    UPDATES -->|"Update network"| GPPO
    
    GPPO -->|"Share policy"| W1
    GPPO -->|"Share policy"| W2
    GPPO -->|"Share policy"| W3
    GPPO -->|"Share policy"| W4
    
    UE -->|"Signal update"| UPDATES
    RE -->|"Signal collection"| W1
    RE -->|"Signal collection"| W2
    RE -->|"Signal collection"| W3
    RE -->|"Signal collection"| W4
    
    COORD -->|"Manage threads"| W1
    COORD -->|"Manage threads"| W2
    COORD -->|"Manage threads"| W3
    COORD -->|"Manage threads"| W4
    COORD -->|"Manage threads"| UPDATES
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:155-173](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:168-186]()

## Core Components

### PPO Network

The implementation maintains a global PPO network that is shared by all workers. This network has:

1. **Actor Network**: Produces action probabilities (for discrete actions) or action distribution parameters (for continuous actions)
2. **Critic Network**: Estimates the value function for advantage calculation

```mermaid
graph TD
    subgraph "PPO Network Class"
        S["State Input (tfs)"]
        
        subgraph "Actor Network"
            A1["Dense Layer (200 units)"]
            A2["Action Output"]
            PI["Policy Distribution (pi)"]
            OLDPI["Old Policy (oldpi)"]
        end
        
        subgraph "Critic Network"
            C1["Dense Layer (100 units)"]
            V["Value Output (v)"]
        end
        
        S --> A1
        S --> C1
        A1 --> A2
        A2 --> PI
        C1 --> V
        
        ADV["Advantage Calculation"]
        DR["Discounted Rewards (tfdc_r)"]
        DR --> ADV
        V --> ADV
        
        LOSS["PPO Loss Calculation"]
        PI --> LOSS
        OLDPI --> LOSS
        ADV --> LOSS
    end
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:35-100](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:38-106]()

### Worker Threads

Each worker operates independently with its own copy of the environment but shares the global policy:

1. Collects experiences by interacting with the environment
2. Computes discounted rewards and advantages
3. Puts collected data in a shared queue
4. Synchronizes with other workers via events

### Synchronization Mechanism

The implementation uses threading events to coordinate workers and updates:

- **UPDATE_EVENT**: When set, triggers the PPO update thread to start processing collected data
- **ROLLING_EVENT**: When set, allows workers to collect experience; when cleared, workers wait
- **QUEUE**: Thread-safe queue where workers deposit collected transitions
- **COORDINATOR**: TensorFlow coordinator that manages thread execution and termination

## Implementation Details

### PPO Algorithm Implementation

The PPO implementation uses the clipped surrogate objective function as described in the original PPO paper:

```
Loss = -min(ratio * advantage, clip(ratio, 1-ε, 1+ε) * advantage)
```

Where:
- `ratio` is the probability ratio between new and old policies
- `advantage` is the advantage estimation
- `ε` is the clipping parameter (default: 0.2)

For continuous action spaces, the policy is modeled using a Normal distribution:

```python
mu = 2 * tf.layers.dense(l1, A_DIM, tf.nn.tanh, trainable=trainable)
sigma = tf.layers.dense(l1, A_DIM, tf.nn.softplus, trainable=trainable)
norm_dist = tf.distributions.Normal(loc=mu, scale=sigma)
```

For discrete action spaces, the policy uses a softmax distribution:

```python
a_prob = tf.layers.dense(l_a, A_DIM, tf.nn.softmax, trainable=trainable)
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:59-71](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:61-69]()

### Distributed Data Collection

The data collection process is parallelized across multiple worker threads:

1. Each worker interacts with its own copy of the environment
2. Workers collect state, action, and reward data into local buffers
3. Once a minimum batch size is reached, data is sent to the central queue
4. The update thread processes the combined data from all workers

A global counter (`GLOBAL_UPDATE_COUNTER`) tracks the total transitions collected across all workers to determine when to trigger an update.

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:103-159](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:109-164]()

### Update Mechanism

The update thread handles policy training:

1. Waits for the `UPDATE_EVENT` to be set
2. Copies current policy to old policy
3. Collects all data from the queue
4. Calculates advantages
5. Performs multiple optimization steps on actor and critic networks
6. Signals workers to resume data collection

```python
# PPO update loop (simplified)
def update(self):
    while not COORD.should_stop():
        UPDATE_EVENT.wait()                     # wait for data
        self.sess.run(self.update_oldpi_op)     # copy pi to old pi
        data = [QUEUE.get() for _ in range(QUEUE.qsize())]  # collect data
        data = np.vstack(data)
        s, a, r = data[:, :S_DIM], data[:, S_DIM: S_DIM + A_DIM], data[:, -1:]
        adv = self.sess.run(self.advantage, {self.tfs: s, self.tfdc_r: r})
        
        # Multiple update iterations
        for _ in range(UPDATE_STEP):
            self.sess.run(self.atrain_op, {self.tfs: s, self.tfa: a, self.tfadv: adv})
            self.sess.run(self.ctrain_op, {self.tfs: s, self.tfdc_r: r})
            
        UPDATE_EVENT.clear()        # update finished
        ROLLING_EVENT.set()         # allow workers to continue
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:67-90](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:74-89]()

## Workflow Diagram

The following diagram illustrates the execution flow of DPPO:

```mermaid
sequenceDiagram
    participant Main as Main Thread
    participant Worker1 as Worker 1
    participant Worker2 as Worker 2
    participant UpdateThread as Update Thread
    participant Queue as Experience Queue
    participant PPO as Global PPO
    
    Main->>PPO: Initialize network
    Main->>Worker1: Create and start
    Main->>Worker2: Create and start
    Main->>UpdateThread: Create and start
    
    loop Until max episodes
        Worker1->>Worker1: Collect experience
        Worker2->>Worker2: Collect experience
        
        Worker1->>Queue: Put data
        Worker2->>Queue: Put data
        
        Worker1-->>UpdateThread: Signal update (if batch size reached)
        Worker2-->>UpdateThread: Signal update (if batch size reached)
        
        UpdateThread->>Queue: Get all data
        UpdateThread->>PPO: Update policy
        
        UpdateThread-->>Worker1: Signal continue collection
        UpdateThread-->>Worker2: Signal continue collection
    end
    
    Main->>Worker1: Join thread
    Main->>Worker2: Join thread
    Main->>UpdateThread: Join thread
```

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:154-183](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:167-186]()

## Configuration Parameters

The DPPO implementation includes several configurable parameters:

| Parameter | Description | Default Value | Location |
|-----------|-------------|---------------|----------|
| `EP_MAX` | Maximum number of episodes | 1000 | [DPPO.py:22]() |
| `EP_LEN` | Maximum length of each episode | 200 | [DPPO.py:23]() |
| `N_WORKER` | Number of parallel workers | 4 | [DPPO.py:24]() |
| `GAMMA` | Discount factor for future rewards | 0.9 | [DPPO.py:25]() |
| `A_LR` | Learning rate for actor network | 0.0001 | [DPPO.py:26]() |
| `C_LR` | Learning rate for critic network | 0.0002 | [DPPO.py:27]() |
| `MIN_BATCH_SIZE` | Minimum transitions before update | 64 | [DPPO.py:28]() |
| `UPDATE_STEP` | Number of optimization steps per update | 10 | [DPPO.py:29]() |
| `EPSILON` | Clipping parameter for PPO objective | 0.2 | [DPPO.py:30]() |

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:22-31](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:22-31]()

## Variants

### Continuous Action Space DPPO

The primary DPPO implementation ([DPPO.py]()) works with continuous action spaces:
- Uses Normal distribution to model policy
- Tested with the Pendulum-v0 environment
- Clips action values to specified bounds
- Normalizes rewards for stability

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py]()

### Discrete Action Space DPPO

A separate implementation ([discrete_DPPO.py]()) handles discrete action spaces:
- Uses softmax distribution to model policy
- Tested with the CartPole-v0 environment
- Includes reward shaping for the CartPole environment
- Handles episode termination conditions differently

Sources: [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py]()

### Robot Arm DPPO

An additional variant is implemented for a robot arm environment:
- Similar to the continuous action space implementation
- Modified for the custom robot arm environment
- Uses a different reward scaling approach
- Includes visualization at a specific frame rate

Sources: [experiments/Robot_arm/DPPO.py]()

## Performance Considerations

When using DPPO, consider the following performance factors:

1. **Worker Count**: Increasing `N_WORKER` can speed up data collection but increases computational resources.

2. **Batch Size**: The `MIN_BATCH_SIZE` parameter controls the minimum number of transitions before triggering an update. Larger batch sizes provide more stable updates but slower iteration.

3. **Update Steps**: `UPDATE_STEP` determines how many optimization steps to perform on each batch. More steps can extract more information from each batch but may lead to overfitting.

4. **Synchronization Overhead**: The synchronization between workers adds some overhead, which becomes more significant with more workers.

## Usage Example

To use DPPO in a new environment, you would typically:

1. Initialize the global PPO network
2. Set up events and coordination mechanisms
3. Create and start worker threads
4. Start the update thread
5. Wait for training to complete
6. Evaluate the trained policy

The implementation handles most of these steps in the main block.

Sources: [contents/12_Proximal_Policy_Optimization/DPPO.py:154-183](), [contents/12_Proximal_Policy_Optimization/discrete_DPPO.py:167-186]()

---

