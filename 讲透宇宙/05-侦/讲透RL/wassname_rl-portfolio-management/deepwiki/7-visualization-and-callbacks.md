<!-- source: DeepWiki mcp.deepwiki.com · repo wassname/rl-portfolio-management · page 7 Visualization and Callbacks · fetched 2026-12-07 -->

# Visualization and Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_portfolio_management/callbacks/notebook_plot.py](rl_portfolio_management/callbacks/notebook_plot.py)
- [rl_portfolio_management/util.py](rl_portfolio_management/util.py)
- [test/test_callbacks.py](test/test_callbacks.py)
- [test/test_utils.py](test/test_utils.py)

</details>



## Purpose and Scope

This page documents the visualization tools and training callbacks used for real-time monitoring of reinforcement learning training in the portfolio management system. The primary focus is on the `LivePlotNotebook` class which provides interactive plotting capabilities for Jupyter notebook environments during RL agent training sessions.

For information about the underlying financial metrics being visualized, see [Utilities and Financial Metrics](#5). For training procedures and agent implementations, see [RL Agents and Training](#4). For complete usage examples, see [Examples and Notebooks](#10).

## LivePlotNotebook Class

The `LivePlotNotebook` class provides real-time visualization capabilities specifically designed for Jupyter notebook environments using the `nbAgg` matplotlib backend.

### Core Architecture

**LivePlotNotebook System Overview**
```mermaid
graph TD
    subgraph "Jupyter Environment"
        A["%matplotlib notebook"] --> B["LivePlotNotebook"]
    end
    
    subgraph "Training Loop"
        C["RL Agent Training"] --> D["Episode Metrics"]
        D --> E["Financial Calculations"]
        E --> F["sharpe()"]
        E --> G["MDD()"]
    end
    
    subgraph "Visualization Pipeline"
        B --> H["update() Method"]
        F --> H
        G --> H
        H --> I["matplotlib Figure"]
        I --> J["Interactive Plot Display"]
    end
    
    subgraph "Optional Persistence"
        H --> K["Log Directory"]
        K --> L["PNG Files"]
    end
    
    style B fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:1-83]()

### Class Implementation Details

The `LivePlotNotebook` class supports multiple data series visualization with customizable styling options:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `log_dir` | str | Optional directory for saving plot images |
| `episode` | int | Starting episode number for file naming |
| `labels` | list | Series labels for legend |
| `title` | str | Plot title |
| `ylabel` | str | Y-axis label (default: 'returns') |
| `colors` | list | Custom colors for each series |
| `linestyles` | list | Custom line styles for each series |
| `legend_outside` | bool | Whether to place legend outside plot area |

**LivePlotNotebook Data Flow**
```mermaid
graph LR
    subgraph "Initialization"
        A["LivePlotNotebook()"] --> B["matplotlib Figure"]
        B --> C["Axis Configuration"]
        C --> D["Legend Setup"]
    end
    
    subgraph "Runtime Updates"
        E["update(x, ys)"] --> F["line.set_xdata()"]
        E --> G["line.set_ydata()"]
        F --> H["Auto-scale Limits"]
        G --> H
        H --> I["fig.canvas.draw()"]
    end
    
    subgraph "Optional Persistence"
        I --> J["fig.savefig()"]
        J --> K["PNG Export"]
    end
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:20-82]()

### Backend Requirements

The `LivePlotNotebook` class requires the `nbAgg` matplotlib backend for interactive functionality. The class includes validation to warn users when the incorrect backend is detected:

```python
if not matplotlib.rcParams['backend'] == 'nbAgg':
    logging.warn("The liveplot callback only work when matplotlib is using the nbAgg backend...")
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:21-22]()

## Integration with Training Systems

The visualization callbacks integrate with the RL training process to provide real-time monitoring of key performance metrics during agent training.

**Training Integration Pattern**
```mermaid
graph TD
    subgraph "RL Training Loop"
        A["Agent.train()"] --> B["Episode Completion"]
        B --> C["Portfolio Returns"]
        C --> D["Calculate Metrics"]
    end
    
    subgraph "Metric Calculations"
        D --> E["sharpe(returns)"]
        D --> F["MDD(portfolio_values)"]
        D --> G["softmax(actions)"]
    end
    
    subgraph "Visualization Update"
        E --> H["liveplot.update()"]
        F --> H
        G --> H
        H --> I["Real-time Plot"]
    end
    
    subgraph "Data Storage"
        H --> J["Optional PNG Save"]
        C --> K["Training Logs"]
    end
    
    style A fill:#f9f9f9
    style H fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [rl_portfolio_management/callbacks/notebook_plot.py:61-82](), [rl_portfolio_management/util.py:4-28]()

## Supporting Utility Functions

The visualization system leverages financial utility functions to calculate meaningful metrics for display:

### Financial Metrics

| Function | Purpose | Formula/Implementation |
|----------|---------|------------------------|
| `sharpe(returns, freq=30, rfr=0.0)` | Calculate Sharpe ratio | `(√freq × mean(returns - rfr)) / std(returns - rfr)` |
| `MDD(X)` | Maximum Drawdown calculation | Peak-to-trough percentage decline |
| `softmax(w, t=1.0)` | Action probability normalization | `exp(w/t) / sum(exp(w/t))` |

**Utility Function Dependencies**
```mermaid
graph LR
    subgraph "Training Data"
        A["Portfolio Returns"] --> B["sharpe()"]
        C["Portfolio Values"] --> D["MDD()"]
        E["Raw Actions"] --> F["softmax()"]
    end
    
    subgraph "Visualization Ready"
        B --> G["LivePlotNotebook"]
        D --> G
        F --> G
    end
    
    subgraph "Config Dependencies"
        H["config.eps"] --> B
        H --> F
    end
    
    style G fill:#f9f9f9
    style B fill:#f9f9f9
    style D fill:#f9f9f9
    style F fill:#f9f9f9
```

Sources: [rl_portfolio_management/util.py:4-28]()

### Numerical Stability

The utility functions include numerical stability measures:

- `sharpe()` adds `eps` to standard deviation to prevent division by zero
- `softmax()` clips input values using `log(eps)` to avoid infinity/NaN values
- `MDD()` uses robust peak tracking algorithm

Sources: [rl_portfolio_management/util.py:6](), [rl_portfolio_management/util.py:25](), [rl_portfolio_management/util.py:9-19]()

## Testing Framework

The visualization and callback system includes comprehensive test coverage to ensure reliability during training:

### Test Coverage

| Test Module | Coverage Area | Key Validations |
|-------------|---------------|-----------------|
| `test_callbacks.py` | `LivePlotNotebook` functionality | Interactive plotting with random data |
| `test_utils.py` | Financial metric calculations | Sharpe ratio, MDD, softmax correctness |

**Testing Architecture**
```mermaid
graph TD
    subgraph "LivePlotNotebook Tests"
        A["test_live_plot_notebook()"] --> B["Random Data Generation"]
        B --> C["Multiple Series Update"]
        C --> D["Time-based Animation"]
    end
    
    subgraph "Utility Function Tests"
        E["test_sharpe()"] --> F["Normal Distribution Validation"]
        G["test_MDD()"] --> H["Known Value Verification"]
        I["test_softmax()"] --> J["Probability Sum = 1"]
    end
    
    subgraph "Integration Validation"
        D --> K["Visual Rendering Check"]
        F --> L["Statistical Accuracy"]
        H --> M["Financial Logic Correctness"]
        J --> N["Action Normalization"]
    end
    
    style A fill:#f9f9f9
    style E fill:#f9f9f9
    style G fill:#f9f9f9
    style I fill:#f9f9f9
```

Sources: [test/test_callbacks.py:8-18](), [test/test_utils.py:27-35](), [test/test_utils.py:20-25](), [test/test_utils.py:8-18]()

### Test Implementation Details

The callback tests use time-based animation to validate real-time updating capabilities:

```python
for i in range(10):
    time.sleep(0.1)
    liveplot.update(
        x=x + np.random.random(x.shape),
        ys=[np.random.randint(0, 3, size=(10,)), np.random.randint(0, 3, size=(10,))]
    )
```

This ensures the visualization system can handle continuous updates during actual training sessions.

Sources: [test/test_callbacks.py:12-18]()

---

