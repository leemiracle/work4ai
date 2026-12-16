<!-- source: DeepWiki mcp.deepwiki.com · repo AminHP/gym-anytrading · page 5 Visualization · fetched 2026-12-07 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/output_11_0.png](docs/output_11_0.png)
- [docs/output_14_1.png](docs/output_14_1.png)
- [gym_anytrading/envs/trading_env.py](gym_anytrading/envs/trading_env.py)

</details>



This page documents the visualization capabilities of the gym-anytrading environments. These capabilities allow users to observe and understand agent behavior during trading simulations, visualize complete trading histories, and save rendering results for later analysis.

## Overview

The gym-anytrading library provides visualization features through its rendering system. This enables users to:

1. Monitor trading positions and price movements in real-time as the agent interacts with the environment
2. View a complete history of trades after an episode completes
3. Save visualizations to files for documentation or analysis

The visualization system is built on matplotlib and provides a clear way to see when buys and sells occur, along with the resulting profit/loss.

Sources: [gym_anytrading/envs/trading_env.py:133-196]()

## Visualization System Architecture

The visualization system in gym-anytrading is built into the base `TradingEnv` class, with rendering functionality automatically available to all derived environments like `ForexEnv` and `StocksEnv`.

```mermaid
classDiagram
    direction TB
    class TradingEnv {
        +render(mode="human")
        +render_all(title=None)
        +save_rendering(filepath)
        +pause_rendering()
        -_render_frame()
        -_first_rendering: bool
    }
    
    class TrainingLoop {
        +step()
        +reset()
    }
    
    class Matplotlib {
        +plot()
        +scatter()
        +pause()
        +savefig()
        +show()
    }
    
    TrainingLoop --> TradingEnv: calls
    TradingEnv --> Matplotlib: uses
```

The rendering system is automatically triggered during training if the `render_mode` parameter is set to "human", which causes the environment to render after each step and reset. Alternatively, users can manually call rendering functions as needed.

Sources: [gym_anytrading/envs/trading_env.py:25-31](), [gym_anytrading/envs/trading_env.py:75-76](), [gym_anytrading/envs/trading_env.py:108-109]()

## Real-time Visualization with `render()`

The `render()` method displays the current state of the environment, showing:

1. A plot of the price history
2. The current position (Long/Short) marked with color (green for Long, red for Short)
3. Total reward and profit information

```mermaid
sequenceDiagram
    participant Agent
    participant Environment as TradingEnv
    participant Visualization as Matplotlib
    
    Agent->>Environment: step(action)
    Environment->>Environment: Update state & position
    Environment->>Environment: _position_history.append()
    opt render_mode is "human"
        Environment->>Environment: _render_frame()
        Environment->>Environment: render()
        Environment->>Visualization: plot(prices)
        Environment->>Visualization: scatter(tick, price, color)
        Environment->>Visualization: suptitle(reward and profit)
        Environment->>Visualization: pause(pause_time)
    end
    Environment->>Agent: observation, reward, done, info
```

The visualization is updated in real-time according to the `render_fps` setting in the environment's metadata. By default, this is set to 3 FPS.

Sources: [gym_anytrading/envs/trading_env.py:133-167](), [gym_anytrading/envs/trading_env.py:25]()

## Complete History Visualization with `render_all()`

The `render_all()` method provides a comprehensive view of the entire trading session, showing:

1. The complete price history
2. All positions taken during the session (Long positions in green, Short positions in red)
3. Total reward and profit information

This method is typically called after a trading episode concludes, allowing for analysis of the agent's complete performance.

```mermaid
flowchart TD
    subgraph "render_all() Function"
        A["Plot price history"] --> B["Get position history"]
        B --> C["Extract Short positions"]
        B --> D["Extract Long positions"]
        C --> E["Plot Short positions in red"]
        D --> F["Plot Long positions in green"]
        E --> G["Add optional title"]
        F --> G
        G --> H["Display total reward and profit"]
    end
```

Sources: [gym_anytrading/envs/trading_env.py:168-189]()

## Visualization Options

The gym-anytrading environments support several options for customizing and saving visualizations:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `render()` | Real-time visualization of current state | `mode`: Render mode (default "human") |
| `render_all()` | Visualization of complete trading history | `title`: Optional title for the plot |
| `save_rendering()` | Save current visualization to file | `filepath`: Path to save the image |
| `pause_rendering()` | Pause the visualization display | None |

Sources: [gym_anytrading/envs/trading_env.py:133-198]()

## Render Mode and FPS

The TradingEnv class defines render modes and FPS in its metadata:

```python
metadata = {'render_modes': ['human'], 'render_fps': 3}
```

The environment supports only the 'human' render mode, which displays visualization to the screen with a default frame rate of 3 FPS. This ensures smooth visualization while allowing time to observe each step.

Sources: [gym_anytrading/envs/trading_env.py:25]()

## Position Visualization

Positions are visualized using color-coded scatter points:

```mermaid
flowchart TD
    subgraph "_plot_position Function"
        A["Input: position, tick"] --> B{"Check position type"}
        B -->|"Position.Short"| C["Set color to red"]
        B -->|"Position.Long"| D["Set color to green"]
        C --> E["Plot scatter point at (tick, price)"]
        D --> E
    end
```

This color coding makes it easy to identify when the agent is in a Short position (red) or a Long position (green).

Sources: [gym_anytrading/envs/trading_env.py:135-142]()

## Saving Visualizations

The `save_rendering()` method allows saving the current visualization to a file:

```python
def save_rendering(self, filepath):
    plt.savefig(filepath)
```

This is useful for:
- Documenting agent performance
- Comparing different agents or strategies
- Including visualizations in reports or publications

Sources: [gym_anytrading/envs/trading_env.py:194-195]()

## Example Visualization Output

Below is an example of how the visualization appears, showing price history with trading positions marked:

![Example Visualization](docs/output_11_0.png)
![Another Example](docs/output_14_1.png)

The graphs show:
- A price line chart over time
- Red dots indicating Short positions
- Green dots indicating Long positions
- Title showing total reward and profit

Sources: [docs/output_11_0.png](), [docs/output_14_1.png]()

## Using Visualization in Training

To enable visualization during training, specify the render mode when creating the environment:

```python
# Create environment with visualization enabled
env = gym.make('forex-v0', df=df, window_size=window_size, render_mode='human')

# Training loop with visualization
observation, info = env.reset()
for _ in range(steps):
    action = agent.predict(observation)
    observation, reward, terminated, truncated, info = env.step(action)
    
    if terminated or truncated:
        break

# Show complete trading history at the end
env.render_all(title="Agent Performance")
```

For non-interactive environments (such as when training in the background), use `render_mode=None` and call `render_all()` only when needed.

Sources: [gym_anytrading/envs/trading_env.py:27-31](), [gym_anytrading/envs/trading_env.py:168-189]()

## Visualization Data Flow

The visualization system accesses and displays several key pieces of data from the TradingEnv:

```mermaid
flowchart TD
    subgraph "TradingEnv Data"
        A["prices: Price history"] 
        B["_position_history: Trading positions"]
        C["_total_reward: Cumulative reward"]
        D["_total_profit: Cumulative profit"]
    end
    
    subgraph "Visualization Functions"
        E["render()"]
        F["render_all()"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    A --> F
    B --> F
    C --> F
    D --> F
    
    E --> G["Current state visualization"]
    F --> H["Complete history visualization"]
```

This data flow shows how the environment maintains state information that is accessed by the visualization methods to create graphical representations.

Sources: [gym_anytrading/envs/trading_env.py:133-189]()

## Integration with Gymnasium

The visualization system is fully integrated with the Gymnasium interface, automatically rendering when appropriate based on the `render_mode` parameter:

```mermaid
sequenceDiagram
    participant Agent
    participant Gymnasium
    participant TradingEnv
    participant Renderer
    
    Agent->>Gymnasium: make('forex-v0', render_mode='human')
    Gymnasium->>TradingEnv: __init__(render_mode='human')
    Agent->>TradingEnv: reset()
    TradingEnv->>Renderer: _render_frame() if render_mode=='human'
    Agent->>TradingEnv: step(action)
    TradingEnv->>Renderer: _render_frame() if render_mode=='human'
    
    Agent->>TradingEnv: render_all()
    TradingEnv->>Renderer: Show complete trading history
```

This integration follows the standard Gymnasium API, making it easy for users familiar with Gymnasium to use the visualization capabilities.

Sources: [gym_anytrading/envs/trading_env.py:75-76](), [gym_anytrading/envs/trading_env.py:108-109]()

## Performance Considerations

When using visualization in training loops:

1. Setting `render_mode='human'` will significantly slow down training due to the rendering overhead
2. For faster training, use `render_mode=None` and call `render_all()` only after episodes or when needed
3. The `render_fps` parameter controls the frame rate and affects training speed when rendering is enabled

Sources: [gym_anytrading/envs/trading_env.py:164-166]()

---

