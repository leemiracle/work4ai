<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · page 3 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/deepqlearn.js](build/deepqlearn.js)
- [src/convnet_layers_loss.js](src/convnet_layers_loss.js)
- [src/convnet_magicnet.js](src/convnet_magicnet.js)

</details>



## Purpose and Scope

This document covers the higher-level abstractions built on top of the core ConvNetJS components. These advanced features provide automated neural network architecture search and reinforcement learning capabilities. For information about the core components of ConvNetJS (Vol, Net, Layers, Trainers), see [Core Components](#2).

ConvNetJS includes two main advanced features:
1. **MagicNet**: Automated neural network architecture search and ensemble learning
2. **Brain**: Deep Q-Learning implementation for reinforcement learning

Both of these features build upon the foundational elements of ConvNetJS but provide higher-level abstractions to address more complex tasks.

## MagicNet: Automated Architecture Search

MagicNet automates the process of neural network architecture selection and hyperparameter tuning. It employs a search-based approach to find optimal network configurations for a given dataset, removing the need for manual architecture design.

### How MagicNet Works

MagicNet creates multiple candidate neural networks with different architectures and hyperparameters, evaluates them through cross-validation, and builds an ensemble of the best-performing models for prediction.

```mermaid
flowchart TD
    subgraph "MagicNet Workflow"
        input["Input Data & Labels"] --> folds["Create K Cross-Validation Folds"]
        folds --> candidates["Sample Candidate Networks"]
        candidates --> evaluation["Evaluate Candidates on Folds"]
        evaluation --> selection["Select Best Performers"]
        selection --> ensemble["Create Ensemble for Prediction"]
        ensemble --> output["Final Predictions"]
    end
    
    subgraph "Core Components Used"
        net["Net"] --> candidates
        trainer["Trainer"] --> evaluation
        vol["Vol"] --> input
    end
    
    subgraph "Key MagicNet Methods"
        sampleFolds["sampleFolds()"] --> folds
        sampleCandidates["sampleCandidates()"] --> candidates
        step["step()"] --> evaluation
        predict["predict()"] --> output
    end
```

Sources: [src/convnet_magicnet.js:15-321]()

### Key Components of MagicNet

1. **Fold Management**: MagicNet splits data into training and validation sets to enable cross-validation.
2. **Candidate Generation**: Automatically creates neural networks with varying architectures and hyperparameters.
3. **Network Evaluation**: Tests each candidate network on validation data.
4. **Ensemble Learning**: Uses the top-performing networks to make predictions through model averaging.

#### MagicNet Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `train_ratio` | Proportion of data used for training | 0.7 |
| `num_folds` | Number of cross-validation folds | 10 |
| `num_candidates` | Number of candidate networks to evaluate | 50 |
| `num_epochs` | Number of training epochs per fold | 50 |
| `ensemble_size` | Number of top models to use for prediction | 10 |

Sources: [src/convnet_magicnet.js:23-53]()

### Network Sampling Process

MagicNet creates candidate networks by sampling:

1. **Network Architecture**: Randomly selects the number of hidden layers (0-3) and neurons per layer
2. **Activation Functions**: Samples from tanh, maxout, and ReLU
3. **Training Hyperparameters**: Batch size, learning rate, L2 regularization, and optimization method

```mermaid
flowchart LR
    subgraph "Candidate Network Generation"
        arch["Architecture Sampling"] --> layers["Layer Definition"]
        layers --> net["Net Creation"]
        param["Parameter Sampling"] --> trainer["Trainer Definition"]
        trainer --> cand["Candidate"]
    end
    
    subgraph "Parameter Ranges"
        bs["Batch Size: batch_size_min to batch_size_max"]
        lr["Learning Rate: 10^learning_rate_min to 10^learning_rate_max"]
        l2["L2 Decay: 10^l2_decay_min to 10^l2_decay_max"]
        mom["Momentum: momentum_min to momentum_max"]
        neurons["Neurons: neurons_min to neurons_max"]
    end
    
    bs --> param
    lr --> param
    l2 --> param
    mom --> param
    neurons --> arch
```

Sources: [src/convnet_magicnet.js:86-134]()

### Cross-Validation and Ensemble Learning

MagicNet evaluates each candidate network across all folds and records performance. The best-performing networks are kept for ensemble prediction, where their outputs are averaged to produce the final result.

When making predictions, MagicNet:
1. Forward-propagates the input through each network in the ensemble
2. Averages the output predictions
3. Returns the class with the highest average probability (for classification)

Sources: [src/convnet_magicnet.js:235-286]()

## Brain: Deep Q-Learning

The Brain class implements Deep Q-Learning, a reinforcement learning algorithm that combines Q-learning with deep neural networks to handle complex state spaces. This enables agents to learn optimal actions in environments with large state spaces.

### Deep Q-Learning Architecture

```mermaid
flowchart TD
    subgraph "Brain Components"
        state["State Input"] --> netinput["Network Input"]
        netinput --> qvalues["Q-Value Network"]
        qvalues --> actions["Action Selection"]
        reward["Reward Signal"] --> experience["Experience Replay"]
        experience --> learning["Temporal Difference Learning"]
        learning --> qvalues
    end
    
    subgraph "Key Brain Methods"
        forward["forward()"] --> actions
        backward["backward()"] --> learning
        policy["policy()"] --> qvalues
    end
    
    subgraph "Core Components Used"
        net["ConvNetJS.Net"] --> qvalues
        trainer["ConvNetJS.SGDTrainer"] --> learning
        vol["ConvNetJS.Vol"] --> netinput
    end
```

Sources: [build/deepqlearn.js:17-280]()

### Experience and Learning Process

The Brain class works through:

1. **Experience Collection**: As the agent interacts with the environment, it collects experiences in the form of state, action, reward, and next state tuples.
2. **Replay Memory**: These experiences are stored in a finite memory buffer.
3. **Q-Learning Updates**: Periodically, random experiences are sampled from the replay memory to update the Q-network.
4. **Temporal Difference Learning**: The network is trained to predict the expected future rewards of actions.

#### Experience Structure

```mermaid
classDiagram
    class "Experience" {
        +state0: Array
        +action0: Number
        +reward0: Number
        +state1: Array
        +constructor(state0, action0, reward0, state1)
    }
    
    class "Brain" {
        +experience: Array~Experience~
        +value_net: Net
        +tdtrainer: SGDTrainer
        +forward(input_array)
        +backward(reward)
        +policy(state)
    }
    
    Brain --> Experience: stores
```

Sources: [build/deepqlearn.js:10-15](), [build/deepqlearn.js:109]()

### Key Parameters for Deep Q-Learning

| Parameter | Description | Default |
|-----------|-------------|---------|
| `temporal_window` | Number of previous states and actions to consider | 1 |
| `experience_size` | Size of experience replay memory | 30,000 |
| `gamma` | Discount factor for future rewards | 0.8 |
| `learning_steps_total` | Total number of steps to learn | 100,000 |
| `epsilon_min` | Minimum exploration rate | 0.05 |

Sources: [build/deepqlearn.js:25-40]()

### Action Selection and Learning

The Brain class uses an epsilon-greedy policy for action selection:

1. With probability epsilon, select a random action (exploration)
2. Otherwise, select the action with the highest expected reward according to the Q-network (exploitation)

During learning, the network is trained to minimize the temporal difference error:
- The target value is the immediate reward plus the discounted maximum future reward
- Experiences are randomly sampled from the replay memory to break correlations in the observation sequence

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "Environment" as E
    participant "Brain" as B
    participant "Replay Memory" as R
    participant "Q-Network" as Q
    
    A->>E: Take action a_t
    E->>A: New state s_{t+1}, reward r_t
    A->>B: Input state s_{t+1}, reward r_t
    B->>R: Store experience (s_t, a_t, r_t, s_{t+1})
    loop Every step
        B->>R: Sample random experiences
        R->>B: Batch of experiences
        B->>Q: Update weights using TD learning
    end
    B->>A: Next action a_{t+1}
```

Sources: [build/deepqlearn.js:152-212](), [build/deepqlearn.js:213-260]()

## Integration with Core Components

Both MagicNet and Brain build upon the core components of ConvNetJS, extending their functionality to solve more complex problems.

### Core Component Integration

```mermaid
flowchart TD
    subgraph "Core Components"
        vol["Vol: Data Structure"]
        net["Net: Neural Network"]
        trainer["Trainer: Optimization"]
    end
    
    subgraph "Advanced Features"
        magicnet["MagicNet"]
        brain["Brain"]
    end
    
    vol --> net
    net --> trainer
    
    magicnet --> net
    magicnet --> trainer
    brain --> net
    brain --> trainer
    
    subgraph "Usage Patterns"
        magicuse["MagicNet Usage:
        - Automated architecture search
        - Cross-validation
        - Ensemble prediction"]
        
        brainuse["Brain Usage:
        - Reinforcement learning
        - Experience replay
        - Q-learning"]
    end
    
    magicnet --> magicuse
    brain --> brainuse
```

Sources: [src/convnet_magicnet.js:4-12](), [build/deepqlearn.js:98-106]()

### Comparison of Advanced Features

| Feature | Primary Purpose | Key Mechanism | Output |
|---------|----------------|--------------|--------|
| MagicNet | Automated architecture search | Cross-validation of candidate networks | Ensemble of top networks |
| Brain | Reinforcement learning | Experience replay with TD learning | Q-value function approximation |

Both advanced features are designed to make ConvNetJS more accessible for complex tasks by automating parts of the machine learning workflow that would otherwise require significant expertise.

---

