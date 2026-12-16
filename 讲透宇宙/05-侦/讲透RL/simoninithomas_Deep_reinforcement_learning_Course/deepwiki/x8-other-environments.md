<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Other Environments · fetched 2026-12-07 -->

# Other Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb](Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb)
- [Policy Gradients/Cartpole/assets/catpole.png](Policy Gradients/Cartpole/assets/catpole.png)
- [Policy Gradients/Cartpole/models/checkpoint](Policy Gradients/Cartpole/models/checkpoint)
- [Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001](Policy Gradients/Cartpole/models/model.ckpt.data-00000-of-00001)
- [Policy Gradients/Cartpole/models/model.ckpt.index](Policy Gradients/Cartpole/models/model.ckpt.index)
- [Policy Gradients/Cartpole/models/model.ckpt.meta](Policy Gradients/Cartpole/models/model.ckpt.meta)
- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)

</details>



This page documents the remaining environments used in the Deep Reinforcement Learning Course repository that are not covered in the [Sonic the Hedgehog](#5.1) and [Doom](#5.2) pages. Specifically, we'll examine Cartpole, Montezuma's Revenge, and Super Mario Bros, along with their implementations and unique characteristics.

## Cartpole Environment

The Cartpole environment is a classic control problem from OpenAI Gym where a pole is attached to a cart moving along a frictionless track. The goal is to prevent the pole from falling over by moving the cart left or right.

### Environment Characteristics

- **State Space**: 4-dimensional vector (cart position, cart velocity, pole angle, pole angular velocity)
- **Action Space**: 2 discrete actions (move cart left or right)
- **Reward**: +1 for each timestep the pole remains upright
- **Episode Termination**: Pole angle exceeds 15 degrees, cart moves outside display boundaries, or episode reaches 200 steps

### Implementation with REINFORCE

The repository implements REINFORCE (Monte Carlo Policy Gradient) algorithm for solving the Cartpole environment.

```mermaid
graph TD
    subgraph "Environment Setup"
        A["CartPole-v0 from gym"] --> B["Unwrapped environment"]
        B --> C["Environment seeding (1)"]
    end
    
    subgraph "Algorithm Components"
        D["State (4-dim)"] --> E["Neural Network"]
        E --> F["Action Probability"]
        F --> G["Action Selection"]
        G --> H["Environment Step"]
        H --> I["Reward Collection"]
        I --> J["Discounting and Normalization"]
        J --> K["Policy Update"]
        K --> |"Next Episode"| D
    end
    
    subgraph "Neural Network Architecture"
        E1["Input Layer (4 neurons)"] --> E2["Hidden Layer 1 (10 neurons, ReLU)"]
        E2 --> E3["Hidden Layer 2 (action_size neurons, ReLU)"]
        E3 --> E4["Output Layer (action_size neurons)"]
        E4 --> E5["Softmax Layer"]
    end
```

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:96-103](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:143-151](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:206-244]()

### Training Process

The training process involves:

1. Collecting state, action, reward tuples over an episode
2. Computing discounted returns using discount rate γ = 0.95
3. Normalizing the returns
4. Computing the loss function using softmax cross-entropy 
5. Updating the policy network using Adam optimizer with learning rate 0.01

The model is evaluated for 300 episodes, with the best model saved when a new maximum reward is achieved.

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:148-150](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178](), [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:302-824]()

### Reward Discounting and Normalization

A key aspect of the REINFORCE algorithm is proper handling of rewards:

```mermaid
flowchart LR
    A["Raw Episode Rewards"] --> B["Apply Discounting (γ=0.95)"]
    B --> C["Calculate Mean"]
    B --> D["Calculate Standard Deviation"]
    C --> E["Normalize: (rewards - mean) / std"]
    D --> E
    E --> F["Normalized Discounted Rewards"]
```

The `discount_and_normalize_rewards` function performs this process, critical for stabilizing the training of the policy gradient method.

Sources: [Policy Gradients/Cartpole/Cartpole REINFORCE Monte Carlo Policy Gradients.ipynb:167-178]()

## Montezuma's Revenge

Montezuma's Revenge is an Atari game famous for its sparse rewards, making it extremely challenging for traditional reinforcement learning algorithms.

### Environment Challenges

- **Sparse Rewards**: The agent receives rewards very infrequently
- **Long-term Dependencies**: Actions and their consequences are separated by many time steps
- **Complex Action Sequences**: Successful strategies require precise sequences of actions

### Implementation with Random Network Distillation (RND)

The repository implements RND, a novel exploration technique particularly effective in environments with sparse rewards like Montezuma's Revenge.

```mermaid
graph TD
    subgraph "RND Implementation"
        A["Game Environment"] --> B["Observation"]
        B --> C["Target Network (Fixed)"]
        B --> D["Predictor Network (Trainable)"]
        C --> |"Features"| E["Feature Difference"]
        D --> |"Predicted Features"| E
        E --> F["Intrinsic Reward"]
        F --> G["Combined Reward"]
        H["Extrinsic Reward"] --> G
        G --> I["Policy Update"]
        I --> J["Predictor Network Update"]
    end
```

Sources: [RND Montezuma's revenge PyTorch/README.md:3-11](), [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc:43-54]()

### Training Details

The model was trained using a Tesla K80 GPU for approximately 21 hours. The implementation allows for:

1. Running the pre-trained model: `python eval.py`
2. Training a new RND agent: `python train.py`

The RND agent implementation uses the following key components:

- PPO (Proximal Policy Optimization) as the underlying RL algorithm
- Two networks: a target network and a predictor network
- Intrinsic rewards based on prediction error
- Both extrinsic (game) rewards and intrinsic (exploration) rewards

Sources: [RND Montezuma's revenge PyTorch/README.md:5-10](), [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc:1-66]()

## Super Mario Bros

Super Mario Bros is another environment used in the repository, particularly for testing exploration methods similar to those used for Montezuma's Revenge.

### Environment Characteristics

- **State Space**: Game screen pixels (processed into appropriate input format)
- **Action Space**: Discrete actions (move, jump, etc.)
- **Reward Structure**: Points for collecting items, defeating enemies, and completing levels
- **Challenge**: Requires both exploration and exploitation to achieve high scores

### Implementation with RND

Similar to Montezuma's Revenge, the Super Mario Bros environment appears to be used with the Random Network Distillation technique to encourage exploration, though specific implementation details are limited in the provided files.

## Environment Comparison

The following table compares the key characteristics of the environments covered in this page:

| Environment | Type | State Space | Action Space | Reward Structure | Key Challenge | Algorithm Used |
|-------------|------|------------|--------------|------------------|---------------|---------------|
| Cartpole | Classic Control | 4D continuous | 2 discrete | Dense (+1 each step) | Balance | REINFORCE |
| Montezuma's Revenge | Atari | Pixel-based | 18 discrete | Very sparse | Exploration | RND |
| Super Mario Bros | Platformer | Pixel-based | Discrete | Semi-sparse | Exploration & Skill | RND |

## Environment-Algorithm Mapping

The following diagram illustrates which reinforcement learning algorithms are applied to which environments across the repository:

```mermaid
graph TD
    subgraph "Environments"
        E1["Cartpole"] 
        E2["Montezuma's Revenge"]
        E3["Super Mario Bros"]
        E4["Doom"]
        E5["Sonic the Hedgehog"]
    end
    
    subgraph "Algorithms"
        A1["REINFORCE"]
        A2["RND"]
        A3["A2C"]
        A4["PPO"]
        A5["Dueling Double DQN with PER"]
    end
    
    A1 --> E1
    A2 --> E2
    A2 --> E3
    A1 --> E4
    A5 --> E4
    A3 --> E5
    A4 --> E5
```

Sources: Repository overview provided in the initial content

## Common Environment Processing

Across all environments, certain preprocessing steps are commonly applied:

```mermaid
flowchart LR
    A["Raw Environment State"] --> B["Frame Processing"]
    B --> C["State Representation"]
    C --> D["Agent Action Selection"]
    
    subgraph "Frame Processing"
        B1["Resizing"] 
        B2["Grayscale Conversion"]
        B3["Frame Stacking"]
        B4["Normalization"]
    end
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
```

This preprocessing is essential to convert raw environment observations into a format suitable for neural network input, regardless of the specific algorithm used.

Sources: Repository overview provided in the initial content

## Conclusion

The environment diversity in this repository demonstrates the application of different reinforcement learning algorithms to various challenges:

1. **Cartpole**: A simple environment with dense rewards, ideal for demonstrating basic policy gradient methods like REINFORCE
2. **Montezuma's Revenge**: A complex environment with sparse rewards, requiring advanced exploration techniques like RND
3. **Super Mario Bros**: A platform game that benefits from the same exploration techniques as Montezuma's Revenge

These environments complement the Sonic the Hedgehog and Doom environments covered in other pages, together providing a comprehensive overview of deep reinforcement learning applications across diverse problem domains.

---

