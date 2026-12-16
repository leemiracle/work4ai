<!-- source: DeepWiki mcp.deepwiki.com · repo Yvictor/TradingGym · page 5 Visualization and Rendering · fetched 2026-12-07 -->

# Visualization and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fig/render.gif](fig/render.gif)
- [trading_env/envs/training_v1.py](trading_env/envs/training_v1.py)

</details>



This page covers the visualization and rendering capabilities of TradingGym environments, focusing on how trading data, positions, rewards, and market actions are displayed through interactive matplotlib plots. The rendering system provides real-time visual feedback during training and backtesting to help understand agent behavior and market dynamics.

For information about the core trading mechanics being visualized, see [Core Trading Environment](#3). For details about environment types and their specific rendering behaviors, see [Environment Types](#4).

## Rendering System Overview

The TradingGym rendering system is built around matplotlib and provides multi-panel visualizations that display:
- Price movements and market data
- Agent positions and position changes  
- Reward calculations (both fluctuating and realized)
- Trading signals with buy/sell markers
- Feature data used by the agent

```mermaid
graph TD
    subgraph "Render System Architecture"
        RENDER["render()"] --> INIT_CHECK["render_on == 0?"]
        INIT_CHECK -->|Yes| SETUP["Setup matplotlib figures"]
        INIT_CHECK -->|No| UPDATE["Update existing plots"]
        
        SETUP --> STYLE["matplotlib.style.use('dark_background')"]
        STYLE --> CREATE_FIGS["Create figure with 3 axes"]
        CREATE_FIGS --> PLOT_INIT["_plot_trading()"]
        
        UPDATE --> REMOVE_OLD["Remove previous plot elements"]
        REMOVE_OLD --> PLOT_UPDATE["_plot_trading()"]
        
        PLOT_INIT --> DISPLAY["plt.show()"]
        PLOT_UPDATE --> DISPLAY
        
        DISPLAY --> SAVE_CHECK["save parameter?"]
        SAVE_CHECK -->|Yes| SAVE_FILE["fig.savefig()"]
        SAVE_CHECK -->|No| END_RENDER["End"]
        SAVE_FILE --> END_RENDER
    end
    
    subgraph "Plot Generation"
        PLOT_TRADING["_plot_trading()"] --> PRICE_PLOT["Plot price line"]
        PLOT_TRADING --> FEATURE_PLOTS["Plot feature data"]
        PLOT_TRADING --> POSITION_PLOTS["Plot position areas"]
        PLOT_TRADING --> REWARD_PLOTS["Plot reward areas"]
        PLOT_TRADING --> TRADE_MARKERS["Generate trade markers"]
        
        TRADE_MARKERS --> COLOR_GEN["_gen_trade_color()"]
        COLOR_GEN --> BUY_MARKERS["Buy markers (^)"]
        COLOR_GEN --> SELL_MARKERS["Sell markers (v)"]
    end
```

Sources: [trading_env/envs/training_v1.py:333-381]()

## Render Method Implementation

The `render()` method in the `trading_env` class handles both initial setup and dynamic updates of the visualization. It uses a state-based approach with the `render_on` flag to distinguish between first-time initialization and subsequent updates.

### Initial Setup Process

On first call (`render_on == 0`), the method:
1. Sets matplotlib to dark background style
2. Creates a figure with three vertically-stacked axes
3. Configures subplot positioning and grid styling
4. Generates color schemes for features
5. Calls `_plot_trading()` to create initial plots

```mermaid
graph LR
    subgraph "Figure Layout Structure"
        FIG["plt.figure(figsize=(15,8))"] --> AX1["ax (rect1): Price & Trading Signals"]
        FIG --> AX2["ax2 (rect2): Positions & Rewards"] 
        FIG --> AX3["ax3 (rect3): Feature Data"]
        
        AX1 --> RECT1["[0.1, 0.4, 0.8, 0.55]"]
        AX2 --> RECT2["[0.1, 0.2, 0.8, 0.2]"]
        AX3 --> RECT3["[0.1, 0.05, 0.8, 0.15]"]
    end
    
    subgraph "Axis Content"
        AX1 --> PRICE_LINE["Price plot (blue line)"]
        AX1 --> OBS_BOX["Observation window (yellow box)"]
        AX1 --> BUY_SCATTER["Buy signals (^ markers)"]
        AX1 --> SELL_SCATTER["Sell signals (v markers)"]
        
        AX2 --> POSITION_FILL["Position areas (long/short)"]
        AX2 --> REWARD_FILL["Reward areas (profit/loss)"]
        AX2 --> FLUC_REWARD["Fluctuating reward areas"]
        
        AX3 --> FEATURE_LINES["Feature plots (gradient colors)"]
    end
```

Sources: [trading_env/envs/training_v1.py:334-361]()

### Dynamic Update Process  

For subsequent calls (`render_on == 1`), the method:
1. Removes all existing plot elements from previous frames
2. Regenerates plots with current data through `_plot_trading()`
3. Updates axis limits and redraws the display
4. Optionally saves the frame to file

Sources: [trading_env/envs/training_v1.py:363-381]()

## Plot Components and Data Visualization

The `_plot_trading()` method creates multiple visualization layers that work together to provide comprehensive market and trading state information.

### Price and Market Data Visualization

The main price plot displays:
- **Price Line**: Current market price as a blue line `(0, 0.68, 0.95, 0.9)`
- **Observation Window**: Yellow rectangular overlay showing the current observation window used by the agent
- **Feature Data**: Multiple colored lines in the bottom panel showing additional market features

| Plot Element | Location | Data Source | Visual Style |
|--------------|----------|-------------|--------------|
| Price Line | Top panel (ax) | `self.price[:self.step_st+self.obs_len]` | Blue line, zorder=1 |
| Observation Box | Top panel (ax) | `self.obs_price` min/max | Yellow rectangle overlay |
| Feature Lines | Bottom panel (ax3) | `self.obs_features` columns | Gradient colors yellow→cyan |

Sources: [trading_env/envs/training_v1.py:285-298](), [trading_env/envs/training_v1.py:352]()

### Position and Reward Visualization

The middle panel shows position and reward information through filled areas:

```mermaid
graph TD
    subgraph "Middle Panel (ax2) Components"
        MIDDLE["Middle Panel Visualization"] --> POS_LONG["Long Position Areas"]
        MIDDLE --> POS_SHORT["Short Position Areas"] 
        MIDDLE --> REWARD_POS["Positive Reward Areas"]
        MIDDLE --> REWARD_NEG["Negative Reward Areas"]
        MIDDLE --> FLUC_POS["Positive Fluctuating Rewards"]
        MIDDLE --> FLUC_NEG["Negative Fluctuating Rewards"]
        
        POS_LONG --> LONG_COLOR["Orange (1, 0.5, 0, 0.2/0.9)"]
        POS_SHORT --> SHORT_COLOR["Blue (0, 0.5, 1, 0.2/0.9)"]
        REWARD_POS --> RED_COLOR["Red (1, 0, 0, 0.2/0.9)"]
        REWARD_NEG --> GREEN_COLOR["Green (0, 1, 0, 0.2/0.9)"]
        FLUC_POS --> YELLOW_COLOR["Yellow (1, 0.8, 0, 0.2/0.9)"]
        FLUC_NEG --> CYAN_COLOR["Cyan (0, 1, 0.8, 0.2/0.9)"]
    end
    
    subgraph "Data Sources"
        POSI_ARR["self.posi_arr"] --> POS_LONG
        POSI_ARR --> POS_SHORT
        REWARD_ARR["self.reward_arr.cumsum()"] --> REWARD_POS
        REWARD_ARR --> REWARD_NEG
        FLUC_ARR["self.reward_fluctuant_arr"] --> FLUC_POS
        FLUC_ARR --> FLUC_NEG
    end
```

Sources: [trading_env/envs/training_v1.py:299-318]()

### Trading Signal Markers

Buy and sell signals are displayed as scatter plot markers with context-aware coloring:

- **Buy Signals**: Upward triangles (`^`) with red edge colors
- **Sell Signals**: Downward triangles (`v`) with green edge colors  
- **Marker Colors**: Determined by `_gen_trade_color()` based on entry/cover status

The color coding system differentiates between:
- **Long Entry**: `(1, 0, 0, 0.5)` - Red fill for new long positions
- **Long Cover**: `(1, 1, 1, 0.5)` - White fill for closing long positions  
- **Short Entry**: `(0, 1, 0, 0.5)` - Green fill for new short positions
- **Short Cover**: `(1, 1, 1, 0.5)` - White fill for closing short positions

Sources: [trading_env/envs/training_v1.py:320-330](), [trading_env/envs/training_v1.py:273-282]()

## Interactive Features and Controls

The rendering system provides several interactive capabilities:

### Real-time Updates
- Uses `plt.ion()` for interactive mode enabling dynamic plot updates
- `plt.pause(0.0001)` provides minimal delay between frame updates
- Automatic axis limit adjustment to accommodate new data points

### File Output Options
The `save` parameter enables frame-by-frame image output:
- Saves PNG files to `fig/` directory with sequential naming based on `self.t_index`
- Filename format: `fig/{t_index}.png`
- Compatible with creating animation sequences from saved frames

```mermaid
sequenceDiagram
    participant ENV as "trading_env"
    participant RENDER as "render()"
    participant PLT as "matplotlib"
    participant FILE as "File System"
    
    ENV->>RENDER: render(save=True)
    
    alt First call (render_on == 0)
        RENDER->>PLT: style.use('dark_background')
        RENDER->>PLT: figure(figsize=(15,8))
        RENDER->>RENDER: _plot_trading()
        RENDER->>PLT: show()
    else Update call (render_on == 1)
        RENDER->>PLT: remove previous elements
        RENDER->>RENDER: _plot_trading()
        RENDER->>PLT: pause(0.0001)
    end
    
    alt save=True
        RENDER->>FILE: fig.savefig(f'fig/{t_index}.png')
    end
```

Sources: [trading_env/envs/training_v1.py:357](), [trading_env/envs/training_v1.py:361](), [trading_env/envs/training_v1.py:380](), [trading_env/envs/training_v1.py:381]()

## Integration with Environment State

The rendering system is tightly integrated with the environment's internal state tracking:

### State Variables Used for Visualization
- `self.price`: Market price data for the main price line
- `self.posi_arr`: Position array for position visualization  
- `self.reward_arr`: Realized rewards for cumulative reward plots
- `self.reward_fluctuant_arr`: Unrealized P&L for fluctuating reward areas
- `self.obs_features`: Feature data for the bottom panel plots
- Date information from `self.df_sample['datetime']` for plot titles

### Observation Window Highlighting
The yellow observation box visually indicates the current data window being used by the agent for decision making, calculated from:
- X-position: `self.step_st` to `self.step_st + self.obs_len`  
- Y-position: `self.obs_price.min()` to `self.obs_price.max()`

This provides immediate visual feedback about which portion of the historical data the agent can currently observe.

Sources: [trading_env/envs/training_v1.py:291-297](), [trading_env/envs/training_v1.py:344]()

---

