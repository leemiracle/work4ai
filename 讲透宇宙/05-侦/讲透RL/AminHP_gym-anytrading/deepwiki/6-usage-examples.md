<!-- source: DeepWiki mcp.deepwiki.com · repo AminHP/gym-anytrading · page 6 Usage Examples · fetched 2026-12-07 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ipynb](README.ipynb)
- [examples/SB3_a2c_ppo.ipynb](examples/SB3_a2c_ppo.ipynb)
- [examples/SB3_a2c_quantstats.ipynb](examples/SB3_a2c_quantstats.ipynb)

</details>



This page provides practical examples of how to use the gym-anytrading library for developing and testing reinforcement learning-based trading algorithms. These examples demonstrate how to create environments, run simulations, visualize results, and integrate with popular reinforcement learning frameworks.

## Basic Environment Creation

The first step in using gym-anytrading is creating a trading environment. The library provides two main types of environments: `ForexEnv` and `StocksEnv`, both of which inherit from the abstract `TradingEnv` class.

```python
import gymnasium as gym
import gym_anytrading

# Creating a default forex environment
env = gym.make('forex-v0')

# Creating a default stocks environment
env = gym.make('stocks-v0')
```

You can customize environments by providing additional parameters:

```python
from gym_anytrading.datasets import FOREX_EURUSD_1H_ASK, STOCKS_GOOGL

# Custom forex environment
custom_env = gym.make(
    'forex-v0',
    df=FOREX_EURUSD_1H_ASK,
    window_size=10,
    frame_bound=(10, 300),
    unit_side='right'
)

# Custom stocks environment
custom_env = gym.make(
    'stocks-v0',
    df=STOCKS_GOOGL,
    window_size=10,
    frame_bound=(10, 300)
)
```

Sources: [README.ipynb:128-148](), [README.ipynb:160-181]()

## Environment Information

After creating an environment, you can examine its properties:

```python
print("env information:")
print("> shape:", env.unwrapped.shape)
print("> df.shape:", env.unwrapped.df.shape)
print("> prices.shape:", env.unwrapped.prices.shape)
print("> signal_features.shape:", env.unwrapped.signal_features.shape)
print("> max_possible_profit:", env.unwrapped.max_possible_profit())
```

Sources: [README.ipynb:224-237]()

### Environment Structure

The following diagram illustrates the key components and their relationships in a gym-anytrading environment:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        A["gym.make('forex-v0' or 'stocks-v0')"] --> B["TradingEnv"]
        B --> C["ForexEnv or StocksEnv"]
    end
    
    subgraph "Environment Properties"
        C --> D["df: DataFrame"]
        C --> E["window_size: int"]
        C --> F["prices: array"]
        C --> G["signal_features: array"]
        C --> H["frame_bound: tuple"]
    end
    
    subgraph "Environment Methods"
        C --> I["reset()"]
        C --> J["step(action)"]
        C --> K["render()"]
        C --> L["render_all()"]
        C --> M["max_possible_profit()"]
    end
```

Sources: [README.ipynb:56-79](), [README.ipynb:80-99](), [README.ipynb:100-122]()

## Running a Simple Simulation

Here's how to run a simple simulation using random actions:

```python
# Reset the environment
observation = env.reset()

# Run a simulation with random actions
total_reward = 0
done = False

while not done:
    action = env.action_space.sample()  # Random action (0 = Sell, 1 = Buy)
    observation, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    total_reward += reward

print(f"Total reward: {total_reward}")
print(f"Info: {info}")
```

Sources: [README.ipynb:296-316]()

## Visualization

### Rendering the Current State

You can visualize the current state of the environment:

```python
env.reset()
env.render()
```

This will display a chart showing price movements and positions (short or long). Short positions are shown in red, and long positions in green. The starting position is always short.

Sources: [README.ipynb:270-273](), [README.ipynb:279-281]()

### Rendering the Complete Trading History

To visualize the complete trading history after a simulation:

```python
env.render_all()
```

This function produces a comprehensive visualization showing all price movements and trading positions throughout the simulation.

Sources: [README.ipynb:252]()

### Environment Workflow Diagram

The following diagram illustrates the typical workflow when using a gym-anytrading environment:

```mermaid
sequenceDiagram
    participant User
    participant Environment as TradingEnv
    participant Agent

    User->>Environment: Create environment (gym.make)
    User->>Environment: reset()
    Environment->>Agent: initial observation
    
    loop until episode ends
        Agent->>Agent: Decide action (Buy/Sell)
        Agent->>Environment: step(action)
        Environment->>Environment: Calculate reward
        Environment->>Environment: Update position
        Environment->>Agent: observation, reward, done, info
        
        opt visualization
            User->>Environment: render()
            Environment->>User: Display current state
        end
    end
    
    User->>Environment: render_all()
    Environment->>User: Display complete trading history
```

Sources: [README.ipynb:252-269](), [README.ipynb:283-316]()

## Integration with Reinforcement Learning Libraries

gym-anytrading is designed to be compatible with popular reinforcement learning libraries. This section shows how to use it with Stable Baselines 3.

### Using with Stable Baselines 3

The following example demonstrates how to use gym-anytrading with Stable Baselines 3's A2C and PPO algorithms:

```python
import gymnasium as gym
import gym_anytrading
from stable_baselines3 import A2C, PPO
import numpy as np

# Create environment
env = gym.make('stocks-v0')

# Initialize A2C agent
model = A2C('MlpPolicy', env, verbose=0)

# Train the agent
model.learn(total_timesteps=25000)

# Evaluate the trained agent
obs = env.reset()
total_reward = 0
done = False

while not done:
    action, _states = model.predict(obs)
    obs, reward, terminated, truncated, info = env.step(action)
    done = terminated or truncated
    total_reward += reward

print(f"Total reward: {total_reward}")
```

Sources: [examples/SB3_a2c_ppo.ipynb:18-169]()

### Reinforcement Learning Integration Diagram

The following diagram illustrates how gym-anytrading integrates with reinforcement learning libraries:

```mermaid
flowchart LR
    subgraph "gym-anytrading"
        A["Environment (forex-v0/stocks-v0)"]
        B["reset()"]
        C["step(action)"]
        D["render()"]
    end
    
    subgraph "RL Library (Stable Baselines 3)"
        E["RL Agent (A2C/PPO)"]
        F["model.learn()"]
        G["model.predict()"]
    end
    
    A --> B
    B --> E
    E --> G
    G --> C
    C --> E
    E --> F
    F --> E
```

Sources: [examples/SB3_a2c_ppo.ipynb:48-127](), [examples/SB3_a2c_ppo.ipynb:261-311]()

## Comparing Different RL Algorithms

You can compare different reinforcement learning algorithms using gym-anytrading:

```python
# Dictionary to store results
results = {}

# Run random agent as baseline
env = gym.make('stocks-v0')
random_rewards = run_random_agent(env)
results['Random'] = random_rewards

# Run A2C agent
model_a2c = A2C('MlpPolicy', env, verbose=0)
model_a2c.learn(total_timesteps=25000)
a2c_rewards = run_agent(model_a2c, env)
results['A2C'] = a2c_rewards

# Run PPO agent
model_ppo = PPO('MlpPolicy', env, verbose=0)
model_ppo.learn(total_timesteps=25000)
ppo_rewards = run_agent(model_ppo, env)
results['PPO'] = ppo_rewards

# Compare results
for name, rewards in results.items():
    print(f"{name} - Avg Reward: {np.mean(rewards):.2f}, Max Reward: {np.max(rewards):.2f}")
```

Sources: [examples/SB3_a2c_ppo.ipynb:261-314]()

## Custom Environment Creation

You can create custom trading environments by modifying the default parameters or by extending the base classes.

### Customizing Environment Parameters

```python
import pandas as pd
from gym_anytrading.envs import StocksEnv, ForexEnv

# Load your own dataset
df = pd.read_csv('your_dataset.csv')

# Create custom environment
custom_env = gym.make(
    'stocks-v0',
    df=df,
    window_size=20,  # Observation window
    frame_bound=(20, 500),  # Start and end indices
    trade_fee_bid_percent=0.01,  # Fee when selling
    trade_fee_ask_percent=0.005  # Fee when buying
)
```

Sources: [README.ipynb:160-181]()

### Environment Customization Diagram

The following diagram shows how to customize trading environments:

```mermaid
flowchart TD
    A["Custom Trading Environment"] --> B["Choose Base Class"]
    B --> B1["ForexEnv"]
    B --> B2["StocksEnv"]
    
    A --> C["Customize Parameters"]
    C --> C1["df: Custom DataFrame"]
    C --> C2["window_size: Observation Window"]
    C --> C3["frame_bound: (start, end)"]
    
    A --> D["Custom Trading Fees"]
    D --> D1["trade_fee_bid_percent (Stocks)"]
    D --> D2["trade_fee_ask_percent (Stocks)"]
    D --> D3["trade_fee (Forex)"]
    
    A --> E["Other Parameters"]
    E --> E1["unit_side (Forex only)"]
```

Sources: [README.ipynb:98-122]()

## Performance Metrics and Analysis

After running simulations, you can analyze the performance of your trading strategy:

```python
# Calculate basic statistics
rewards = []
for _ in range(episodes):
    rewards.append(run_episode(env, model))

avg_reward = np.mean(rewards)
max_reward = np.max(rewards)
min_reward = np.min(rewards)

print(f"Average reward: {avg_reward:.2f}")
print(f"Maximum reward: {max_reward:.2f}")
print(f"Minimum reward: {min_reward:.2f}")

# Compare with max possible profit
max_possible = env.unwrapped.max_possible_profit()
achieved_percent = (avg_reward / max_possible) * 100

print(f"Max possible profit: {max_possible:.2f}")
print(f"Achieved: {achieved_percent:.2f}%")
```

Sources: [examples/SB3_a2c_ppo.ipynb:64-77](), [README.ipynb:226-237]()

## Conclusion

The gym-anytrading library provides a flexible and extensible framework for developing and testing reinforcement learning-based trading algorithms. By following the examples in this guide, you can create custom trading environments, visualize trading strategies, and integrate with popular reinforcement learning libraries to develop sophisticated trading agents.

For more information on the core architecture of the library, see [Core Architecture](#2), and for details on specific market environments, see [Market Environments](#3).

---

