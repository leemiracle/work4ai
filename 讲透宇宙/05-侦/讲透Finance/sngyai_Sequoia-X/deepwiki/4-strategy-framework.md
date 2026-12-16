<!-- source: DeepWiki mcp.deepwiki.com · repo sngyai/Sequoia-X · page 4 Strategy Framework · fetched 2026-11-12 -->

# Strategy Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [sequoia_x/strategy/__init__.py](sequoia_x/strategy/__init__.py)
- [sequoia_x/strategy/base.py](sequoia_x/strategy/base.py)

</details>



The `sequoia_x/strategy/` package implements the core quantitative logic of Sequoia-X V2. It follows an **Open-Closed Principle** design, where the system is open for extension (adding new strategies) but closed for modification of the orchestration logic. Each strategy is an independent unit that consumes market data from the `DataEngine` and produces a list of matching stock symbols for the notification layer.

### Strategy Architecture

The framework utilizes a class-based inheritance model. Every strategy inherits from a common abstract base class, ensuring a consistent interface for the `main.py` execution loop. Strategies are dependency-injected with the `DataEngine` and `Settings` singletons during instantiation.

#### Code Structure to Entity Mapping
The following diagram illustrates how the abstract definitions in the strategy package relate to the execution flow in the main entry point.

**Strategy Execution Flow**
```mermaid
graph TD
    subgraph "Entrypoint [main.py]"
        M["main()"]
        SL["strategy_list: list[BaseStrategy]"]
    end

    subgraph "Strategy Package [sequoia_x/strategy/]"
        BS["BaseStrategy (ABC)"]
        BS -- "Inherits" --> TS["TurtleTradeStrategy"]
        BS -- "Inherits" --> RS["RpsBreakoutStrategy"]
        BS -- "Inherits" --> MS["MaVolumeStrategy"]
        BS -- "Inherits" --> FS["HighTightFlagStrategy"]
        BS -- "Inherits" --> LS["LimitUpShakeoutStrategy"]
        BS -- "Inherits" --> US["UptrendLimitDownStrategy"]
    end

    M --> SL
    SL -->|"Iterates & calls .run()"| BS
    BS -->|"Returns list[str]"| M
    M -->|"Sends to webhook_key"| FN["FeishuNotifier"]
```
Sources: [sequoia_x/strategy/base.py:9-42](), [main.py:64-92]()

### Base Interface and Extensibility

All strategies must implement the `BaseStrategy` interface defined in `sequoia_x/strategy/base.py`. This contract requires:
1.  **`run()`**: An abstract method that contains the filtering logic and returns a `list[str]` of stock symbols.
2.  **`webhook_key`**: A class attribute used to route the strategy's findings to specific Feishu bots.
3.  **Dependency Injection**: The constructor accepts `engine` and `settings`, providing access to the SQLite database and environment variables.

For a deep dive into the base class contract and instructions on how to implement a custom strategy, see **[BaseStrategy Abstract Interface](#4.1)**.

Sources: [sequoia_x/strategy/base.py:9-42]()

### Concrete Strategy Implementations

The system currently includes six concrete strategies, categorized by their underlying quantitative philosophy:

#### Trend-Following Strategies
These strategies focus on price momentum and breakouts from historical price ranges.
*   **TurtleTradeStrategy**: Implements a variation of the classic Donchian Channel breakout (20-day high) combined with volume and candle shape filters.
*   **RpsBreakoutStrategy**: Utilizes Relative Price Strength (RPS) ranking over a 120-day window to identify leading stocks breaking out to new highs.

For detailed technical logic and parameters, see **[Trend-Following Strategies](#4.2)**.

Sources: [main.py:26-28](), [main.py:67-71]()

#### Pattern and Mean-Reversion Strategies
These strategies look for specific technical chart patterns or reversals from extreme price movements.
*   **MaVolumeStrategy**: A "Golden Cross" strategy focusing on MA5/MA20 crossovers accompanied by significant volume surges.
*   **HighTightFlagStrategy**: Searches for the "High Tight Flag" pattern characterized by 100% momentum followed by a tight consolidation on shrinking volume.
*   **LimitUpShakeoutStrategy**: Identifies stocks that hit a limit-up and subsequently undergo a "shakeout" candle to trap weak hands.
*   **UptrendLimitDownStrategy**: A mean-reversion play looking for limit-down events occurring within a broader established uptrend.

For implementation details and specific indicators used by these strategies, see **[Pattern and Mean-Reversion Strategies](#4.3)**.

Sources: [main.py:23-27](), [main.py:66-70]()

### Strategy Integration Map

The following diagram maps the strategy classes to their specific notification routing keys used in the configuration layer.

**Strategy to Webhook Routing**
```mermaid
classDiagram
    class BaseStrategy {
        +webhook_key: str = "default"
        +run() list[str]
    }
    class MaVolumeStrategy {
        +webhook_key: str = "ma_volume"
    }
    class TurtleTradeStrategy {
        +webhook_key: str = "turtle"
    }
    class RpsBreakoutStrategy {
        +webhook_key: str = "rps"
    }
    
    BaseStrategy <|-- MaVolumeStrategy
    BaseStrategy <|-- TurtleTradeStrategy
    BaseStrategy <|-- RpsBreakoutStrategy
```
Sources: [sequoia_x/strategy/base.py:20-20](), [main.py:85-89]()

---

