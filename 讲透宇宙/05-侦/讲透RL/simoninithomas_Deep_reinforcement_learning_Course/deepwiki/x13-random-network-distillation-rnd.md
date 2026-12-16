<!-- source: DeepWiki mcp.deepwiki.com · repo simoninithomas/Deep_reinforcement_learning_Course · extra page Random Network Distillation (RND) · fetched 2026-12-07 -->

# Random Network Distillation (RND)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RND Montezuma's revenge PyTorch/README.md](RND Montezuma's revenge PyTorch/README.md)
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc](RND Montezuma's revenge PyTorch/__pycache__/config.cpython-36.pyc)
- [RND Montezuma's revenge PyTorch/config.conf](RND Montezuma's revenge PyTorch/config.conf)
- [RND Montezuma's revenge PyTorch/config.py](RND Montezuma's revenge PyTorch/config.py)
- [RND Montezuma's revenge PyTorch/envs.py](RND Montezuma's revenge PyTorch/envs.py)
- [RND Montezuma's revenge PyTorch/eval.py](RND Montezuma's revenge PyTorch/eval.py)

</details>



## Purpose and Scope

This document provides technical documentation for the Random Network Distillation (RND) implementation within this codebase. RND is an exploration technique for reinforcement learning environments with sparse rewards, such as Montezuma's Revenge. This page focuses specifically on the implementation details, architecture, and usage of RND for solving exploration challenges in Atari games.

## Introduction to Random Network Distillation

Random Network Distillation (RND) is an exploration strategy designed to address the exploration problem in environments with sparse extrinsic rewards. RND works by training a predictor network to predict the outputs of a fixed, randomly initialized target network. The prediction error is used as an intrinsic reward signal, encouraging the agent to explore states that are novel or unfamiliar to it.

The implementation in this codebase specifically targets Montezuma's Revenge, a classic Atari game known for its challenging exploration requirements and sparse rewards.

Sources: [RND Montezuma's revenge PyTorch/README.md:1-10]()

## System Architecture

The RND implementation consists of several key components working together:

```mermaid
graph TD
    subgraph "RND Components"
        target["TargetNetwork (Fixed Random Weights)"]
        predictor["PredictorNetwork (Trained)"]
    end
    
    subgraph "Policy Components"
        ppo["PPO Policy Network"]
        value_ext["Extrinsic Value Network"]
        value_int["Intrinsic Value Network"]
    end
    
    subgraph "Reward Processing"
        int_reward["Intrinsic Reward Calculation"]
        ext_reward["Extrinsic Environment Reward"]
        combined["Combined Reward Signal"]
    end
    
    subgraph "Environment"
        env["MontezumaRevengeNoFrameskip-v4"]
        preproc["Environment Preprocessing"]
    end
    
    env --> preproc
    preproc --> ppo
    preproc --> target
    preproc --> predictor
    
    target --> int_reward
    predictor --> int_reward
    
    env --> ext_reward
    int_reward --> combined
    ext_reward --> combined
    
    combined --> value_ext
    combined --> value_int
    combined --> ppo
```

The architecture integrates:
1. Environment processing for Montezuma's Revenge
2. RND networks (target and predictor)
3. PPO policy optimization
4. Dual value networks for intrinsic and extrinsic rewards

Sources:
- [RND Montezuma's revenge PyTorch/config.conf:1-35]()
- [RND Montezuma's revenge PyTorch/envs.py:87-109]()
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc]()

## RND Implementation Details

### Neural Network Components

```mermaid
graph LR
    subgraph "Environment Input"
        obs["Game Observation"]
    end
    
    subgraph "RND Networks"
        target_net["Target Network (Fixed)"]
        predictor_net["Predictor Network (Trained)"]
    end
    
    subgraph "Feature Outputs"
        target_features["Target Features"]
        predicted_features["Predicted Features"]
    end
    
    subgraph "Reward Generation"
        mse["Mean Squared Error"]
        int_reward["Intrinsic Reward"]
    end
    
    obs --> target_net
    obs --> predictor_net
    
    target_net --> target_features
    predictor_net --> predicted_features
    
    target_features --> mse
    predicted_features --> mse
    
    mse --> int_reward
```

The RND component consists of two key networks:

1. **Target Network**: A fixed, randomly initialized neural network that maps observations to random features.
2. **Predictor Network**: A trainable network that learns to predict the output of the target network.

The difference between the predicted features and the actual target features (measured as mean squared error) serves as the intrinsic reward signal.

The intrinsic reward is calculated in the `compute_intrinsic_reward` method:

```python
def compute_intrinsic_reward(self, next_obs):
    target_next_feature = self.rnd.target(next_obs)
    predict_next_feature = self.rnd.predictor(next_obs)
    intrinsic_reward = (target_next_feature - predict_next_feature).pow(2).sum(1) / 2
    return intrinsic_reward.data.cpu().numpy()
```

Sources:
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc]()
- [RND Montezuma's revenge PyTorch/eval.py:128-130]()

### Integration with PPO

The RND implementation is integrated with Proximal Policy Optimization (PPO), a policy gradient method:

```mermaid
graph TD
    subgraph "Agent Components"
        ppo_model["PPO Model"]
        rnd_model["RND Model"]
    end
    
    subgraph "Training Process"
        policy["Policy (Actor)"]
        value_ext["Extrinsic Value (Critic)"]
        value_int["Intrinsic Value (Critic)"]
        
        collect["Collect Experience"]
        compute_adv["Compute Advantages"]
        update["Update Networks"]
    end
    
    subgraph "Rewards"
        ext_r["Extrinsic Reward"]
        int_r["Intrinsic Reward"]
        combined_r["Combined Reward"]
    end
    
    ppo_model --> policy
    ppo_model --> value_ext
    ppo_model --> value_int
    
    rnd_model --> int_r
    
    policy --> collect
    collect --> ext_r
    collect --> rnd_model
    
    ext_r --> combined_r
    int_r --> combined_r
    combined_r --> compute_adv
    
    compute_adv --> update
    update --> ppo_model
    update --> rnd_model
```

The implementation uses:
1. Both intrinsic and extrinsic rewards to guide learning
2. Separate value functions for intrinsic and extrinsic rewards
3. PPO's clipped objective function to optimize the policy

The `train_model` method handles updating both the policy and RND predictor networks:

Sources:
- [RND Montezuma's revenge PyTorch/__pycache__/agents.cpython-36.pyc]()
- [RND Montezuma's revenge PyTorch/config.conf:25-27]()

### Environment Setup

The RND implementation uses a specialized environment wrapper for Montezuma's Revenge:

```python
class MontezumaInfoWrapper(gym.Wrapper):
    def __init__(self, env, room_address):
        super(MontezumaInfoWrapper, self).__init__(env)
        self.room_address = room_address
        self.visited_rooms = set()

    def get_current_room(self):
        ram = unwrap(self.env).ale.getRAM()
        assert len(ram) == 128
        return int(ram[self.room_address])

    def step(self, action):
        obs, rew, done, info = self.env.step(action)
        self.visited_rooms.add(self.get_current_room())
        if done:
            if 'episode' not in info:
                info['episode'] = {}
            info['episode'].update(visited_rooms=copy(self.visited_rooms))
            self.visited_rooms.clear()
        return obs, rew, done, info
```

This wrapper tracks visited rooms in Montezuma's Revenge, providing additional information for evaluating exploration performance.

Sources:
- [RND Montezuma's revenge PyTorch/envs.py:87-109]()
- [RND Montezuma's revenge PyTorch/envs.py:112-207]()

## Configuration Parameters

The implementation uses a configuration file to set various parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| TrainMethod | RND | The exploration method being used |
| EnvID | MontezumaRevengeNoFrameskip-v4 | The target Atari environment |
| MaxStepPerEpisode | 4500 | Maximum steps per episode |
| LearningRate | 1e-4 | Learning rate for optimization |
| NumEnv | 128 | Number of parallel environments |
| NumStep | 128 | Number of steps per environment per update |
| Gamma | 0.999 | Discount factor for external rewards |
| IntGamma | 0.99 | Discount factor for intrinsic rewards |
| ExtCoef | 2.0 | Coefficient for external rewards |
| IntCoef | 1.0 | Coefficient for intrinsic rewards |
| UpdateProportion | 0.25 | Proportion of samples used to update predictor |

These parameters configure both the RND mechanism and the PPO algorithm that uses the exploration signal.

Sources: [RND Montezuma's revenge PyTorch/config.conf:1-35]()

## Usage

### Training

To train a new RND agent for Montezuma's Revenge:

```bash
python train.py
```

The training process will:
1. Initialize the environment and agent
2. Use parallel environments for data collection
3. Compute both intrinsic and extrinsic rewards
4. Update the predictor network to minimize prediction error
5. Update the policy using PPO to maximize combined rewards

Sources: [RND Montezuma's revenge PyTorch/README.md:9-10]()

### Evaluation

To run a pre-trained model:

```bash
python eval.py
```

The evaluation script:
1. Loads the pre-trained model, predictor, and target networks
2. Runs the agent in the environment
3. Computes intrinsic rewards for analysis
4. Saves intrinsic reward statistics

The evaluation process is implemented in `eval.py`:

```python
def main():
    # Load configuration
    # Initialize environment and agent
    # Load pre-trained models
    # Run the agent and compute rewards
```

Sources:
- [RND Montezuma's revenge PyTorch/README.md:5-7]()
- [RND Montezuma's revenge PyTorch/eval.py:13-143]()

## Conclusion

The Random Network Distillation implementation in this codebase provides an effective exploration mechanism for environments with sparse rewards, such as Montezuma's Revenge. By generating intrinsic rewards based on novelty, it encourages the agent to explore unfamiliar states, significantly improving performance in challenging exploration tasks.

The integration with PPO allows the agent to optimize its policy using both the intrinsic exploration signal and the extrinsic rewards from the environment.

For information about other exploration techniques, see [Exploration Techniques](#4).

---

