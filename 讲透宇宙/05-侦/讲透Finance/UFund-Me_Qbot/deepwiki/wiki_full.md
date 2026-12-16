# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/_coverpage.md](docs/_coverpage.md)
- [docs/_navbar.md](docs/_navbar.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/index.html](docs/index.html)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [requirements.txt](requirements.txt)
- [scripts/gofmt.sh](scripts/gofmt.sh)

</details>



Qbot is an AI-oriented automated quantitative investment platform that leverages AI technologies for quantitative trading. It covers the full workflow from data acquisition, strategy development, backtesting, and simulation to live automated trading. The platform integrates multiple frameworks including `backtrader`, `vnpy`, `easyquant`, and `quantstats`.

```
🤖 Qbot = 智能交易策略 + 回测系统 + 自动化量化交易 (+ 可视化分析工具)
            |           |            |            |
            |           |            |             \_ quantstats (dashboard\online operation)
            |           |             \______________ Qbot - vnpy, pytrader, pyfunds
            |           \____________________________ BackTest - backtrader, easyquant
            \________________________________________ quant.ai - qlib, deep learning strategies
```

It supports multiple ML paradigms (supervised learning, market dynamics modeling, reinforcement learning) combined with traditional technical indicators and multi-factor models.

Sources: [README.md:51-66]()

## System Architecture Overview

### Layered Architecture

```mermaid
flowchart TB
    subgraph "Qbot Platform"
        direction TB
        
        subgraph "Data Layer"
            DL["DataAcquisition"]
            DS["DataSources"]
            DL --- DS
            DS --- DS1["tushare"]
            DS --- DS2["akshare"]
            DS --- DS3["yfinance"]
            DS --- DS4["efinance"]
            DS --- DS5["pandas_datareader"]
        end
        
        subgraph "Strategy Layer"
            SL["StrategyDevelopment"]
            SF["SingleFactorStrategies"]
            ML["MachineLearningStrategies"]
            RL["ReinforcementLearning"]
            TS["TraditionalStrategies"]
            MF["MultiFactorModels"]
            SL --- SF
            SL --- ML
            SL --- RL
            SL --- TS
            SL --- MF
        end
        
        subgraph "Engine Layer"
            TE["TradeExecution"]
            OM["OrderManagement"]
            MI["MarketInterfaces"]
            TE --- OM
            TE --- MI
            MI --- MI1["StocksAPIs"]
            MI --- MI2["FuturesAPIs"]
            MI --- MI3["OptionsAPIs"] 
            MI --- MI4["CryptoAPIs"]
        end
        
        subgraph "Interface Layer"
            GUI["MainFrame"]
            BP["PanelBacktest"]
            TP["TradePanel"]
            RP["ZhikuPanel"]
            WP["WebPanel"]
            GUI --- BP
            GUI --- TP
            GUI --- RP
            GUI --- WP
        end
        
        DL --> SL
        SL --> TE
        TE --> GUI
    end
```

The Qbot platform is designed with a modular, layered architecture that separates concerns and allows for extensibility. Each layer has a specific responsibility in the trading process, from data collection to strategy execution.

Sources: [README.md:58-65](), [requirements.txt:1-29](), [qbot/gui/mainframe.py:24-152]()

### Core System Components

```mermaid
graph TB
    subgraph "Qbot Ecosystem"
        CorePlatform["CoreQbotPlatform<br/>AIQuantitativeTrading"]
        GUI["wxPythonGUIClient<br/>DesktopApplication"]
        WebApps["WebApplications<br/>FundAnalysis&Monitoring"]
        RealTimeMonitor["RealTimeMonitoring<br/>StockSignals&Alerts"]
    end
    
    subgraph "External Integrations"
        TradingPlatforms["TradingPlatforms<br/>vnpy,backtrader,easyquant"]
        DataSources["DataSources<br/>tushare,akshare,yfinance"]
        Brokers["Brokers&Exchanges<br/>CTP,XTP,Binance,OKEX"]
        Notifications["Notifications<br/>SMS,Email,WeChat"]
    end
    
    CorePlatform --> GUI
    CorePlatform --> WebApps
    CorePlatform --> RealTimeMonitor
    
    CorePlatform --> TradingPlatforms
    CorePlatform --> DataSources
    TradingPlatforms --> Brokers
    RealTimeMonitor --> Notifications
```

The Qbot ecosystem consists of a core platform that interfaces with various components including the GUI client, web applications, and real-time monitoring systems. It integrates with external trading platforms, data sources, brokers, and notification systems to provide a comprehensive trading solution.

Sources: [README.md:105-210](), [qbot/engine/trade/engine_apis/venv/README.md:1-192]()

## Trading Platform Architecture

### Core Trading Platform Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        DataAcquisition["DataAcquisition<br/>MarketData,News,Fundamentals"]
        DataProcessing["DataProcessing<br/>pandas,numpy,talib"]
        DataStorage["DataStorage<br/>HDF5,CSV,Database"]
    end
    
    subgraph "Strategy Layer"
        ClassicStrategies["ClassicStrategies<br/>MACD,KDJ,RSI,Bollinger"]
        AIStrategies["AIStrategies<br/>LSTM,XGBoost,RL"]
        FactorMining["FactorMining<br/>alpha-101,alpha-191"]
        StrategyBacktest["StrategyBacktesting<br/>backtrader,easyquant"]
    end
    
    subgraph "Trading Engine"
        RiskManagement["RiskManagement<br/>PositionSizing,StopLoss"]
        OrderManagement["OrderManagement<br/>Execution,Routing"]
        PortfolioMgmt["PortfolioManagement<br/>Multi-asset,Multi-strategy"]
    end
    
    subgraph "User Interfaces"
        DesktopGUI["DesktopGUI<br/>wxPythonMainFrame"]
        WebInterface["WebInterface<br/>FundAnalysis,Charts"]
        APIInterface["APIInterface<br/>REST,WebSocket"]
    end
    
    DataAcquisition --> DataProcessing
    DataProcessing --> DataStorage
    DataStorage --> FactorMining
    FactorMining --> ClassicStrategies
    FactorMining --> AIStrategies
    ClassicStrategies --> StrategyBacktest
    AIStrategies --> StrategyBacktest
    StrategyBacktest --> RiskManagement
    RiskManagement --> OrderManagement
    OrderManagement --> PortfolioMgmt
    
    PortfolioMgmt --> DesktopGUI
    PortfolioMgmt --> WebInterface
    PortfolioMgmt --> APIInterface
```

This diagram illustrates the core trading platform architecture of Qbot, showing how data flows from acquisition through processing, strategy development, backtesting, and finally to execution and user interfaces.

Sources: [README.md:105-143]()

### User Interface Integration Flow

```mermaid
flowchart LR
    User["User"] --> MainFrame["MainFrame"]
    
    subgraph "Core Components"
        MainFrame --> ZhikuPanel["ZhikuPanel"]
        MainFrame --> WebPanel["WebPanel"]
        MainFrame --> PanelBacktest["PanelBacktest"]
        MainFrame --> TradePanel["TradePanel"]
        
        ZhikuPanel --> StrategyDev["StrategyDevelopment"]
        WebPanel --> AITools["AIStrategyWriting"]
        WebPanel --> AISelection["AIStockSelection"]
        WebPanel --> FundAnalysis["FundStrategyAnalysis"]
        
        PanelBacktest --> BacktestEngine["BacktestEngine"]
        BacktestEngine --> PerformanceAnalysis["PerformanceAnalysis"]
        
        TradePanel --> TradeExecution["TradeExecution"]
        TradeExecution --> TradingPlatforms["TradingPlatforms"]
    end
    
    DataSources["DataSources"] --> StrategyDev
    DataSources --> BacktestEngine
    DataSources --> TradeExecution
    
    TradingPlatforms --> StockMarkets["StockMarkets"]
    TradingPlatforms --> FuturesMarkets["FuturesMarkets"]
    TradingPlatforms --> CryptoExchanges["CryptoExchanges"]
    
    TradeExecution --> NotificationSystem["NotificationSystem"]
    NotificationSystem --> Email["EmailAlerts"]
    NotificationSystem --> WeChat["WeChatAlerts"]
    NotificationSystem --> PopUp["PopUpAlerts"]
    NotificationSystem --> Feishu["FeishuAlerts"]
```

This diagram illustrates how data and control flow between the different components of the Qbot system. The user interacts with the GUI, which provides access to research tools, backtesting, and trading functionality. The system integrates with various data sources and trading platforms to facilitate the entire trading workflow.

Sources: [qbot/gui/mainframe.py:24-152](), [README.md:211-239]()

## Key Components

### Data Layer

The Data Layer is responsible for acquiring, processing, and storing financial data from various sources. It handles historical data for backtesting as well as real-time data for live trading.

| Data Source | Description | Supported Markets |
|-------------|-------------|-------------------|
| Tushare     | Chinese financial data provider | Chinese A-shares, Futures |
| akshare     | Open source financial data API | Multiple markets |
| yfinance    | Yahoo Finance data API | Global markets |
| efinance    | Eastern Finance data | Chinese markets |
| pandas_datareader | Data reader for various sources | Global markets |

The system integrates with these data sources through a unified interface, allowing strategies to be developed and tested with data from different markets and sources.

```mermaid
graph TD
    subgraph "Real-time Monitoring and Signal Generation"
        subgraph "Data Ingestion"
            MarketData["MarketData<br/>tushare,quotesAPI"]
            NewsData["News&SentimentData<br/>Alternativedatasources"]
            FundamentalData["FundamentalData<br/>Financialstatements"]
        end
        
        subgraph "Signal Processing"
            TechnicalAnalysis["TechnicalAnalysis<br/>SMA,RSI,MACD,KDJ"]
            PatternRecognition["PatternRecognition<br/>Candlestickpatterns"]
            MLInference["MLModelInference<br/>LSTMpredictions"]
            SignalFusion["SignalFusion<br/>Weightedcombination"]
        end
        
        MarketData --> TechnicalAnalysis
        NewsData --> PatternRecognition
        FundamentalData --> MLInference
        
        TechnicalAnalysis --> SignalFusion
        PatternRecognition --> SignalFusion
        MLInference --> SignalFusion
    end
```

Sources: [requirements.txt:1-29](), [README.md:458-503]()

### Strategy Layer

The Strategy Layer contains various trading strategy implementations, ranging from traditional technical indicators to advanced AI models. It provides a framework for strategy development, testing, and deployment.

#### Strategy Categories

Qbot supports a comprehensive range of trading strategies across different asset classes:

| Category | Strategy Types | Examples |
|----------|---------------|----------|
| Classic Strategies | Technical Indicators | Bollinger Bands, Moving Averages, KDJ, MACD, RSI |
| | Pattern-based | Harami, Candlestick Patterns |
| | Value-based | Small Cap, Undervalued Stocks |
| AI Strategies | Machine Learning | LightGBM, SVM, Random Forest |
| | Deep Learning | LSTM, GRU, Transformer |
| | Reinforcement Learning | Q-Learning, RL Models |
| Multi-factor | Factor Combinations | RSI+CCI, MACD+ADX, Multi-factor Trading |
| | Alpha Models | Alpha-101, Alpha-191 |
| Fund Strategies | Allocation Rules | 4433 Rule |
| | Hedging Strategies | Index+Bond Hedging |

The strategy library is located at `qbot/strategy/` and includes implementations for various markets including stocks, futures, funds, and cryptocurrencies.

```mermaid
graph TD
    subgraph "Strategy Development Framework"
        StrategyBase["StrategyBase"]
        
        subgraph "Classic Strategies"
            TechnicalStrategies["TechnicalStrategies"]
            PatternStrategies["PatternStrategies"]
            ValueStrategies["ValueStrategies"]
        end
        
        subgraph "AI Strategies"
            MLStrategies["MLStrategies"]
            DLStrategies["DLStrategies"]
            RLStrategies["RLStrategies"]
        end
        
        subgraph "Multi-factor Strategies"
            FactorCombinations["FactorCombinations"]
            AlphaModels["AlphaModels"]
        end
        
        StrategyBase --> TechnicalStrategies
        StrategyBase --> PatternStrategies
        StrategyBase --> ValueStrategies
        StrategyBase --> MLStrategies
        StrategyBase --> DLStrategies
        StrategyBase --> RLStrategies
        StrategyBase --> FactorCombinations
        StrategyBase --> AlphaModels
    end
```

Sources: [README.md:242-455](), [README.md:458-503]()

### Trading Engine

The Trading Engine executes trading decisions generated by the Strategy Layer. It interfaces with various trading platforms to place orders and manage positions.

#### Supported Trading Platforms

Qbot integrates with a wide range of trading platforms and brokers:

| Market Type | Platforms/Brokers | Notes |
|-------------|-------------------|-------|
| Stocks | Huatai, East Money, Guotai Junan, etc. | Over 70 brokers supported |
| | XTP, ATP, OES, UFT | Professional trading APIs |
| Futures | CTP, CTPMini | Standard Chinese futures APIs |
| | Femas, Aikelangke | Alternative futures platforms |
| Options | CTPOpt, maOpt | Options trading platforms |
| | QWIN | Customized options platform |
| Cryptocurrencies | Binance | Global crypto exchange with API |
| | OKEX | Crypto exchange with 20% fee rebate |
| | Huobi | Crypto exchange with 15% fee rebate |

The Trading Engine handles order management, execution timing, and position tracking across different asset classes. It supports both real trading and simulation environments.

```mermaid
graph TB
    subgraph "External Integration Ecosystem"
        subgraph "Qbot Core"
            TradingEngine["TradingEngine<br/>OrderRouting&Execution"]
            DataManager["DataManager<br/>UnifiedDataInterface"]
            StrategyEngine["StrategyEngine<br/>SignalProcessing"]
        end
        
        subgraph "Trading Platforms"
            BacktestPlatforms["Backtesting<br/>backtrader,easyquant"]
            LiveTrading["LiveTrading<br/>vnpy,pytrader"]
            SimulationPlatforms["Simulation<br/>掘金仿真,TradingView"]
        end
        
        subgraph "Execution Venues"
            StockBrokers["StockBrokers<br/>华泰,国泰君安,同花顺"]
            FuturesBrokers["Futures<br/>CTP,CTPMini,飞马"]
            CryptoExchanges["CryptoExchanges<br/>Binance,OKEX,Huobi"]
        end
        
        TradingEngine --> BacktestPlatforms
        TradingEngine --> LiveTrading
        TradingEngine --> SimulationPlatforms
        
        LiveTrading --> StockBrokers
        LiveTrading --> FuturesBrokers
        LiveTrading --> CryptoExchanges
    end
```

Sources: [qbot/engine/trade/engine_apis/venv/README.md:1-192](), [README.md:544-610]()

### GUI System

The GUI System provides the user interface for interacting with the Qbot platform. It is built using wxPython and consists of several panels for different functionalities.

#### Main Panels

The Qbot GUI is organized into four main panels, each handling different aspects of the trading workflow:

| Panel | Purpose | Key Features |
|-------|---------|--------------|
| ZhikuPanel | Research Resources | Strategy documentation, Knowledge base, Online code execution |
| WebPanel | External Web Tools | ChatGPT Strategy Writing, AI Stock Selection, Fund Strategy Analysis |
| PanelBacktest | Strategy Testing | Stock Parameter Settings, Backtest Parameter Settings, Results Visualization |
| TradePanel | Live Trading | Account Management, Order Placement, Position Monitoring |

The GUI is implemented in `qbot/gui/mainframe.py` and uses wxPython for the desktop application interface. The main frame initializes these panels and manages the overall application flow.

```mermaid
graph TD
    subgraph "MainFrame GUI Structure"
        MainFrame["MainFrame"]
        
        MainFrame --> ZhikuPanel["ZhikuPanel"]
        MainFrame --> WebPanel["WebPanel"]
        MainFrame --> PanelBacktest["PanelBacktest"]
        MainFrame --> TradePanel["TradePanel"]
        
        ZhikuPanel --> ResearchTools["ResearchTools"]
        ZhikuPanel --> KnowledgeBase["KnowledgeBase"]
        
        WebPanel --> AITools["AITools"]
        WebPanel --> FundAnalysis["FundAnalysis"]
        
        PanelBacktest --> ParameterSettings["ParameterSettings"]
        PanelBacktest --> ResultsVisualization["ResultsVisualization"]
        
        TradePanel --> AccountManagement["AccountManagement"]
        TradePanel --> OrderExecution["OrderExecution"]
    end
```

The GUI provides access to all platform functionalities through an intuitive tabbed interface, allowing users to seamlessly move between research, backtesting, and trading activities.

Sources: [qbot/gui/mainframe.py:24-152](), [README.md:175-204]()

### Backtesting System

The Backtesting System allows users to test trading strategies on historical data before deploying them in real markets. It simulates market conditions and provides performance metrics for strategy evaluation.

#### Backtesting Capabilities

Qbot integrates multiple backtesting frameworks to provide comprehensive strategy testing capabilities:

| Framework | Purpose | Key Features |
|-----------|---------|--------------|
| backtrader | Core backtesting engine | Event-driven architecture, Strategy development, Performance metrics |
| easyquant | Alternative backtesting | Simplified API, Fast execution |
| quantstats | Performance analysis | Comprehensive metrics, Risk analysis, Visualization |
| pyfolio | Portfolio analysis | Risk metrics, Drawdown analysis |

The backtesting system provides detailed performance reports including:

- Profit and loss metrics (Total return, Annual return, Sharpe ratio)
- Risk metrics (Maximum drawdown, Volatility, Sortino ratio)
- Trade statistics (Win rate, Profit factor, Average trade)
- Visualization (Equity curve, Drawdown chart, Monthly returns)

```mermaid
graph TD
    subgraph "Backtesting Workflow"
        DataPreparation["DataPreparation"]
        StrategyDefinition["StrategyDefinition"]
        ParameterSetting["ParameterSetting"]
        BacktestExecution["BacktestExecution"]
        ResultsAnalysis["ResultsAnalysis"]
        
        DataPreparation --> StrategyDefinition
        StrategyDefinition --> ParameterSetting
        ParameterSetting --> BacktestExecution
        BacktestExecution --> ResultsAnalysis
        
        ResultsAnalysis --> StrategyOptimization["StrategyOptimization"]
        StrategyOptimization --> ParameterSetting
    end
```

The backtesting system is integrated with the GUI, allowing users to configure parameters, run tests, and visualize results through the interface. It also supports batch processing for parameter optimization.

Sources: [requirements.txt:4-9](), [README.md:662-704](), [README.md:583-628]()

### Notification System

The Notification System alerts users about trading signals, execution status, and performance updates. It supports multiple notification channels to ensure users stay informed about their trading activities.

#### Notification Channels

| Channel | Purpose | Implementation |
|---------|---------|----------------|
| Email | Trading signals, Daily reports | SMTP integration |
| WeChat | Real-time alerts, Position updates | WeChat API |
| Desktop pop-ups | Immediate notifications | System notifications |
| Sound alerts | Trading execution alerts | Audio playback |
| Feishu | Team notifications | Feishu API integration |

The notification system can be configured to send different types of alerts through different channels based on urgency and importance. For example, trade executions might trigger all notification types, while daily reports might only be sent via email.

```mermaid
graph TD
    subgraph "Decision Engine"
        RiskFilters["RiskFilters<br/>PositionLimits,Volatility"]
        TimingLogic["TimingLogic<br/>TradingHours,Holidays"]
        SignalGeneration["SignalGeneration<br/>BUY/SELL/HOLDdecisions"]
    end
    
    subgraph "Alert System"
        ScreenNotifications["DesktopNotifications<br/>pync,systemAlerts"]
        AudioAlerts["AudioAlerts<br/>Soundfiles,TTS"]
        MessageAlerts["MessageAlerts<br/>SMS,Email,WeChat"]
        WebhookAlerts["WebhookAlerts<br/>ExternalSystems"]
    end
    
    SignalGeneration --> ScreenNotifications
    SignalGeneration --> AudioAlerts
    SignalGeneration --> MessageAlerts
    SignalGeneration --> WebhookAlerts
```

This multi-channel notification system ensures that users never miss important trading signals or system alerts, even when they're away from their trading terminal.

Sources: [README.md:211-239]()

## Trading Indicators and Factors

Qbot supports a comprehensive set of trading indicators and factors for strategy development:

| Category | Indicators |
|----------|------------|
| Trend Indicators | EMA, MACD, Moving Averages, TRIX, DMA, DMI |
| Momentum Indicators | RSI, StochRSI, KDJ, CCI, ROC, MTM |
| Volatility Indicators | BOLL, ATR, ENE |
| Volume Indicators | OBV, VOL |
| Oscillators | BIAS, PSY, ARBR, CR, BBI, EMV |
| Price Action | SAR, SKDJ, LWR |
| Fundamental | P/E Ratio, P/B Ratio |
| AI-Generated | Smart MACD, Smart KDJ, Smart RSI, Qbot Smart Prediction |

These indicators can be used individually or combined to create sophisticated trading strategies. The platform also supports custom indicator development and factor mining.

```mermaid
flowchart TD
    DataAcquisition["MarketDataAcquisition"] -->|"Real-timeData"| IndicatorCalculation["TechnicalIndicatorCalculation"]
    
    subgraph "Indicator Processing"
        IndicatorCalculation --> Ind1["MovingAverages"]
        IndicatorCalculation --> Ind2["BollingerBands"]
        IndicatorCalculation --> Ind3["RSI"]
        IndicatorCalculation --> Ind4["MACD"]
        IndicatorCalculation --> Ind5["KDJ"]
        IndicatorCalculation --> Ind6["OtherIndicators"]
    end
    
    Ind1 & Ind2 & Ind3 & Ind4 & Ind5 & Ind6 --> SignalGeneration["SignalGeneration"]
    
    SignalGeneration --> SignalFusion["SignalFusion"]
    SignalFusion -->|"WeightedSignals"| TradingDecision{"TradingDecision"}
    
    TradingDecision -->|"BuySignal"| ExecuteBuy["ExecuteBuy"]
    TradingDecision -->|"SellSignal"| ExecuteSell["ExecuteSell"]
    TradingDecision -->|"Hold"| NoAction["NoAction"]
    
    ExecuteBuy & ExecuteSell --> NotificationSystem["NotificationSystem"]
    NotificationSystem --> Alerts["UserAlerts"]
```

This diagram illustrates how the Qbot system generates trading signals and executes trades. Market data is processed through various technical indicators, which generate signals that are fused to produce trading decisions. These decisions are then executed through the Trading Engine, with notifications sent to the user.

Sources: [README.md:458-503](), [README.md:242-455]()

## Installation and Deployment

Qbot supports several installation and deployment options to accommodate different user needs:

### Installation Options

```bash
cd ~ # $HOME as workspace
git clone https://github.com/UFund-Me/Qbot --depth 1

cd Qbot
pip install -r dev/requirements.txt

export PYTHONPATH=${PYTHONPATH}:$(pwd):$(pwd)/backend/multi-fact/mfm_learner
python main.py  #if run on Mac, please use 'pythonw main.py'
```

| Deployment Method | Description | Use Case |
|-------------------|-------------|----------|
| Local Installation | Run on local machine | Development, personal trading |
| Gitpod | Cloud development environment | Quick testing, development |
| GitHub Actions | Automated trading workflows | Scheduled trading, CI/CD |
| Docker | Containerized deployment | Consistent environments, server deployment |

```mermaid
graph LR
    subgraph "CI/CD and Release Management System"
        subgraph "Source Control"
            GitRepo["GitHubRepository<br/>Multi-languageCodebase"]
            PullRequests["PullRequests<br/>CodeReviews"]
        end
        
        subgraph "Quality Assurance"
            Linting["CodeLinting<br/>pylint,flake8,mypy"]
            Testing["Testing<br/>pytest,unittests"]
            Coverage["CodeCoverage<br/>Coveragereports"]
            Security["SecurityScanning<br/>SonarCloud"]
        end
        
        subgraph "Build System"
            PythonBuild["PythonBuild<br/>qbotmainapplication"]
            GoBuild["GoBuild<br/>investoolcross-platform"]
            NodeBuild["Node.jsBuild<br/>fund-strategieswebapp"]
            DockerBuild["DockerBuild<br/>Containerization"]
        end
        
        GitRepo --> PullRequests
        PullRequests --> Linting
        PullRequests --> Testing
        PullRequests --> Coverage
        PullRequests --> Security
        
        Linting --> PythonBuild
        Testing --> GoBuild
        Coverage --> NodeBuild
        Security --> DockerBuild
    end
```

The system can be configured to run in simulation mode for testing or connected to real trading accounts for live trading. It supports multiple platforms including Windows, macOS, and Linux.

Sources: [README.md:14-17](), [README.md:79-100]()

## Advanced Features

### No-code Operation

Qbot is exploring no-code operation capabilities using Dagster for workflow orchestration:

```
cd plugins/dagster
dagster-daemon run &
dagit -h 0.0.0.0 -p 3000
```

This approach is particularly suitable for financial data collection, processing, and machine learning workflows, especially for batch processing and scheduled tasks.

### AI Model Benchmarking

Qbot includes a comprehensive AI model benchmarking system for evaluating different machine learning and deep learning models for trading:

| Model Type | Examples | Framework | Performance |
|------------|----------|-----------|-------------|
| GBDT | XGBoost, LightGBM, CatBoost | Various | Baseline models |
| RNN | LSTM, GRU, ALSTM, ADARNN | PyTorch | Time series prediction |
| Transformer | Transformer, TCTS, TRA, TCN | PyTorch | Advanced sequence modeling |
| Reinforcement Learning | TFT, GATs, SFM | PyTorch/TensorFlow | Decision optimization |

The model zoo contains over 300 models from 40+ research papers, providing a rich foundation for AI-driven trading strategy development.

Sources: [README.md:419-454](), [README.md:719-729]()

## Community and Support

Qbot is an open-source project with an active community. Users can get support through various channels:

- GitHub discussions and issues
- WeChat community group
- Knowledge planet (AI Quantitative Investment)
- Email support

The project welcomes contributions from the community, including strategy development, code improvements, and documentation enhancements.

### Version Information

| Version | Description | Features | Target Users |
|---------|-------------|----------|--------------|
| public (open source) | Current GitHub repository | Framework for data acquisition, strategy development, backtesting | Developers, product managers interested in quantitative trading |
| pro (professional) | Paid version with annual updates | Advanced AI stock selection, full trading workflow, strategy templates, community support | Individual traders, securities professionals |
| vip | 1-on-1 member services | Latest quantitative trading system, encapsulated APIs for various markets, technical support | Quantitative traders, custom interface requirements |

Sources: [README.md:634-654](), [README.md:745-762]()

## Conclusion

Qbot provides a comprehensive platform for AI-powered quantitative trading. Its modular architecture enables flexibility and extensibility, allowing users to develop, test, and deploy a wide range of trading strategies across multiple asset classes. The system's emphasis on AI techniques, combined with traditional quantitative methods, creates a powerful toolkit for modern algorithmic trading.

The platform's integration of research tools, backtesting capabilities, and real-time trading execution creates a seamless workflow from strategy conception to live implementation.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [main.py](main.py)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/engine/config.py](qbot/engine/config.py)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [requirements.txt](requirements.txt)

</details>



This page describes the modular layered design of Qbot, the event-driven execution model used by the trading engine, and how the GUI client, backend engine, and external trading interfaces fit together. For a general product overview and feature list, see [Overview](#1). For individual component descriptions, see [Key Components](#1.2).

---

## Architectural Layers

Qbot is organized into four horizontal layers. Each layer depends only on layers below it, and exposes a stable interface upward.

**Layer overview:**

| Layer | Purpose | Primary Paths |
|---|---|---|
| **Presentation** | GUI client and web frontends | `main.py`, `qbot/gui/` |
| **Strategy** | Backtest and live strategy execution | `qbot/strategies/`, `pytrader/strategies/` |
| **Engine** | Event dispatch, market data, order routing | `pytrader/easyquant/`, `qbot/engine/` |
| **Data / Broker** | External APIs, local storage, broker connectivity | `data/`, `qbot/engine/trade/engine_apis/` |

Sources: [README.md:59-66](), [qbot/engine/config.py:1-89]()

---

## Layered Architecture Diagram

**Diagram: Qbot Layered Architecture (Code-Mapped)**

```mermaid
graph TD
    subgraph "Presentation Layer"
        mainpy["main.py\n(wx.App + MainFrame)"]
        MainFrame["MainFrame\nqbot/gui/mainframe.py"]
        WebPanel["WebPanel\nqbot/gui/widgets/widget_web.py"]
        PanelBacktest["PanelBacktest\nqbot/gui/panels/panel_backtest.py"]
        TradePanel["TradePanel\nqbot/gui/panels/panel_trade.py"]
        ZhikuPanel["ZhikuPanel\nqbot/gui/panels/panel_zhiku.py"]
    end

    subgraph "Strategy Layer"
        BT_Strategies["Backtrader Strategies\nqbot/strategies/"]
        EQ_Strategies["Easyquant Strategies\npytrader/strategies/"]
        qbot_main["qbot_main.py\nReal-time Monitor"]
    end

    subgraph "Engine Layer"
        MainEngine["MainEngine\npytrader/easyquant/main_engine.py"]
        EventEngine["EventEngine\nevent dispatch bus"]
        ClockEngine["ClockEngine\ntime-tick events"]
        QuotationEngine["QuotationEngine\nmarket data feed"]
        Context["Context\neasyquant/context.py"]
    end

    subgraph "Data and Broker Layer"
        LocalHDF5["Local HDF5 / CSV\ndata/"]
        Tushare["Tushare API"]
        AkShare["AkShare / EFinance"]
        yFinance["yFinance"]
        WebTrader["WebTrader\neasytrader broker abstraction"]
        BrokerAPIs["Broker APIs\nqbot/engine/trade/engine_apis/"]
    end

    mainpy --> MainFrame
    MainFrame --> PanelBacktest
    MainFrame --> TradePanel
    MainFrame --> ZhikuPanel
    MainFrame --> WebPanel

    PanelBacktest --> BT_Strategies
    TradePanel --> MainEngine
    qbot_main --> Context

    BT_Strategies --> LocalHDF5
    BT_Strategies --> Tushare
    EQ_Strategies --> MainEngine

    MainEngine --> EventEngine
    MainEngine --> ClockEngine
    MainEngine --> QuotationEngine
    MainEngine --> Context

    Context --> LocalHDF5
    Context --> AkShare
    Context --> yFinance
    Context --> WebTrader
    WebTrader --> BrokerAPIs
```

Sources: [main.py:1-13](), [qbot/gui/mainframe.py:1-50](), [README.md:59-66]()

---

## Frontend / Backend Separation

Qbot separates concerns between a GUI client and a headless backend engine.

### GUI Client (`main.py` → `MainFrame`)

The application is started by running `main.py`, which creates a `wx.App` and instantiates `MainFrame` [main.py:1-13](). `MainFrame` [qbot/gui/mainframe.py:24-141]() is a `wx.Frame` subclass that:

- Creates a `wx.Notebook` (`self.tabs`) as the top-level container.
- Adds six tabbed panels covering research, AI strategy browsing, backtesting, fund analysis, and live trading.
- Creates a status bar that shows the current version and a live clock tick, updated by a `wx.Timer` every second (`_update_sys_time`).
- Creates a menu bar with **设置** (Settings), **工具** (Tools), and **帮助** (Help) menus.

The `start_monitoring` menu handler [qbot/gui/mainframe.py:107-113]() launches `qbot/plugins/auto_monitor.py` as a background process for real-time stock monitoring.

### Backend Engine

The backend is centered on `MainEngine` (`pytrader/easyquant/main_engine.py`). It is not launched by `main.py` directly; instead it is instantiated programmatically (via `test_trader.py` or equivalent scripts) and is driven by three internal sub-engines:

| Sub-Engine | Role |
|---|---|
| `EventEngine` | Central publish-subscribe event bus; dispatches `QuotationEvent` and `ClockEvent` to registered strategy handlers |
| `ClockEngine` | Produces periodic time-tick events |
| `QuotationEngine` | Subscribes to market data feeds and emits `QuotationEvent` |

Strategies register with `EventEngine` via `MainEngine.load_strategy()` and `strategy_listen_event()`. When an event arrives, the strategy's `run()` or `clock()` method is called. The `Context` class (`easyquant/context.py`) provides all market data, indicator calculations, and order-placement methods that strategies use.

Sources: [README.md:82-84]()

---

## Event-Driven Execution Model

**Diagram: Event Flow through Trading Engine**

```mermaid
sequenceDiagram
    participant CE as "ClockEngine"
    participant QE as "QuotationEngine"
    participant EE as "EventEngine"
    participant ST as "StrategyTemplate\n(run / clock)"
    participant CTX as "Context\n(easyquant/context.py)"
    participant WT as "WebTrader\n(easytrader)"

    CE->>EE: "ClockEvent (tick)"
    QE->>EE: "QuotationEvent (price data)"
    EE->>ST: "dispatch to registered handler"
    ST->>CTX: "fetch_bars() / calculate_rsi()"
    CTX-->>ST: "indicator values"
    ST->>CTX: "buy() / sell()"
    CTX->>WT: "order request"
    WT-->>CTX: "order confirmation"
```

Sources: [README.md:59-66]()

---

## Directory Structure Summary

The repository root maps to these primary responsibilities:

```
Qbot/
├── main.py                        # wx.App entry point
├── qbot/
│   ├── gui/                       # Presentation layer (wxPython)
│   │   ├── mainframe.py           # MainFrame, menu, tabs, status bar
│   │   ├── panels/                # PanelBacktest, TradePanel, ZhikuPanel
│   │   ├── widgets/               # WebPanel (embedded browser)
│   │   └── elements/              # ParamsConfigDialog and other dialogs
│   ├── engine/
│   │   ├── config.py              # Path constants: DATA_DIR, RESULT_DIR, etc.
│   │   └── trade/engine_apis/     # Per-asset account JSON files + broker drivers
│   ├── strategies/                # Backtrader strategy files (bt_*.py)
│   ├── common/
│   │   ├── config.py              # Duplicate path constants (common variant)
│   │   ├── macros.py              # strategy_choices, trade_platforms lists
│   │   └── logging/               # logger.py, utils.py
│   └── plugins/
│       └── auto_monitor.py        # Background monitoring process
├── pytrader/
│   ├── easyquant/                 # MainEngine, EventEngine, Context, ClockEngine
│   └── strategies/                # Easyquant strategy implementations
├── pyfunds/                       # React web app for fund strategy analysis
├── investool/                     # Go binary for stock screening
├── data/                          # Local HDF5, CSV, qlib_data, futures, btc
├── results/                       # Backtest output, indicator results
└── docs/                          # Docsify documentation site, research reports
```

Sources: [qbot/engine/config.py:17-89](), [qbot/common/config.py:17-79](), [qbot/gui/mainframe.py:1-14](), [main.py:1-13]()

---

## Path Constants

Both `qbot/engine/config.py` and `qbot/common/config.py` define the same set of path constants computed relative to the project root using `pathlib.Path`. These constants are imported throughout the codebase to locate data files, account credentials, and output directories.

| Constant | Resolved Path |
|---|---|
| `DATA_DIR` | `<root>/data/` |
| `DATA_DIR_HDF5` | `<root>/data/hdf5/` |
| `DATA_DIR_CSV` | `<root>/data/stocks/` |
| `RESULT_DIR` | `<root>/results/` |
| `BKT_RESULT_DIR` | `<root>/results/bkt_result/` |
| `TOKENS_FILE` | `<root>/qbot/engine/tokens.json` |
| `STOCK_REAL_ACCOUNT` | `<root>/qbot/engine/trade/engine_apis/stocks/account.json` |
| `FUTURES_REAL_ACCOUNT` | `<root>/qbot/engine/trade/engine_apis/futures/account.json` |
| `BTC_REAL_ACCOUNT` | `<root>/qbot/engine/trade/engine_apis/btc/account.json` |

All directories in `dirs` list are created automatically on import via `dir.mkdir(exist_ok=True, parents=True)` [qbot/engine/config.py:75-89]().

For how these paths are configured by the user, see [Configuration](#2.1).

Sources: [qbot/engine/config.py:17-89](), [qbot/common/config.py:17-79]()

---

## GUI Tab Layout

`MainFrame.init_main_tabs()` [qbot/gui/mainframe.py:115-141]() constructs the tab notebook. Each tab corresponds to a distinct subsystem.

**Diagram: MainFrame Tab Structure**

```mermaid
graph TD
    MainFrame["MainFrame\nqbot/gui/mainframe.py"]
    Notebook["wx.Notebook\n(self.tabs)"]
    MainFrame --> Notebook

    Notebook --> T1["Tab: 投研智库\nZhikuPanel"]
    Notebook --> T2["Tab: ChatGPT 策略编写\nWebPanel → external URL"]
    Notebook --> T3["Tab: AI 选股/选基\nWebPanel → external URL"]
    Notebook --> T4["Tab: 基金策略分析\nWebPanel → pyfunds"]
    Notebook --> T5["Tab: 可视化回测系统\nPanelBacktest"]
    Notebook --> T6["Tab: 在线交易\nTradePanel"]

    T1 --> Z1["Sub-tab: Qbot Home\nQbotHomePanel"]
    T1 --> Z2["Sub-tab: 研报\nYanbaoPanel → localhost:9080"]
    T1 --> Z3["Sub-tab: Notebook\nNotebookPanel → localhost:8800"]

    T5 --> B1["参数 Tab 1: 行情参数\ndates, stock code, period"]
    T5 --> B2["参数 Tab 2: 回测参数\ncash, commission, strategy"]
    T5 --> B3["Result WebPanel\nbacktest HTML output"]
```

Sources: [qbot/gui/mainframe.py:115-141]()

---

## Trading Interface Abstraction

Asset class support is enumerated in `qbot/common/macros.py`. Three separate platform lists gate which broker driver is instantiated at runtime.

| List Name | Asset Class | Example Entries |
|---|---|---|
| `trade_platforms` | Stocks | 同花顺, 东方财富, 华泰证券, 掘金, 中泰XTP |
| `futures_trade_platforms` | Futures | CTP, 易达, 飞马Femas |
| `btc_trade_platforms` | Crypto | 欧易OKEX, 火币Huobi, 币安Binance |

Sources: [qbot/common/macros.py:31-68]()

Account credentials for each asset class are stored in per-asset JSON files referenced by constants in `config.py` (`STOCK_REAL_ACCOUNT`, `FUTURES_REAL_ACCOUNT`, `BTC_REAL_ACCOUNT`, etc.). Simulation accounts use a parallel set (`STOCK_SIM_ACCOUNT`, etc.).

For the live trading panel and how credentials are wired in, see [Trading Interface](#3.3). For the full broker/engine internals including `EventEngine` and `Context` API details, see [Trading Engines & Brokers](#5.2).

---

## Strategy Registration

Available strategies are listed in `strategy_choices` in `qbot/common/macros.py` [qbot/common/macros.py:1-29](). This tuple is used to populate the strategy selector in `PanelBacktest`. Entries follow the naming pattern `"<category>-<description>"`, e.g.:

- `"单因子-相对强弱指数RSI"` — single-factor RSI
- `"机器学习-支持向量机SVM"` — SVM via scikit-learn
- `"强化学习-RL模型价格预测"` — reinforcement learning

Strategy source files live in `qbot/strategies/` (backtrader-based) and `pytrader/strategies/` (easyquant-based). For details on writing a custom strategy, see [Strategy Development Guide](#4.4).

Sources: [qbot/common/macros.py:1-29]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [env_setup.sh](env_setup.sh)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [pytrader/easyquant/main_engine.py](pytrader/easyquant/main_engine.py)
- [qbot/README.md](qbot/README.md)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [requirements.txt](requirements.txt)
- [scripts/collect_info.py](scripts/collect_info.py)
- [scripts/get_data.py](scripts/get_data.py)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



This page describes the main components that make up the Qbot AI quantitative trading platform and how they interact to form a comprehensive system for algorithmic trading. For information about the overall system architecture, see [System Architecture](#1.1).

## Component Overview

Qbot is organized into several key components that work together to provide a complete quantitative trading solution:

1. **Core Engine** - The central component handling data processing, strategy execution, and trading operations
2. **GUI System** - The user interface for platform interaction
3. **Fund Strategies** - A module for fund analysis and investment strategy comparison
4. **Investool** - A Go-based tool for stock and fund evaluation

```mermaid
graph TD
    A["Qbot Platform"] --> B["Core Engine (qbot/)"]
    A --> C["GUI System (gui/)"]
    A --> D["Fund Strategies (pyfunds/fund-strategies/)"]
    A --> E["Investool (investool/)"]
    
    B --> B1["Data Layer (qbot/data/)"]
    B --> B2["Strategy Layer (qbot/strategy/)"]
    B --> B3["Trading Engine (qbot/engine/trade/)"]
    B --> B4["Backtesting System (qbot/engine/backtest/)"]
    
    C --> C1["Main Interface (mainframe.py)"]
    C --> C2["Backtesting Panel (PanelBacktest)"]
    C --> C3["Trading Panel (TradePanel)"]
    C --> C4["Research Panel (ZhikuPanel)"]
    
    D --> D1["Fund Analysis"]
    D --> D2["Strategy Comparison"]
    D --> D3["Investment Operations"]
    
    E --> E1["Stock Evaluation"]
    E --> E2["Fund Evaluation"]
    E --> E3["Factor Mining"]
```

Sources:
- [README.md:58-65]()

## Core Engine

The Core Engine is the heart of the Qbot platform, following a layered architecture that separates concerns and provides modularity.

### Data Layer

The Data Layer (`qbot/data/`) handles data acquisition and preprocessing from multiple sources, providing abstracted interfaces for accessing financial data.

```mermaid
graph LR
    A["qbot/data/"] --> B["Data Acquisition"]
    A --> C["Data Preprocessing"]
    
    B --> D["Data Sources"]
    D --> D1["Tushare"]
    D --> D2["akshare"]
    D --> D3["yfinance"]
    D --> D4["efinance"]
    D --> D5["pandas_datareader"]
    
    C --> E["Data Cleaning"]
    C --> F["Feature Engineering"]
```

Sources:
- [README.md:58-65]()
- [requirements.txt:24-29]()

### Strategy Layer

The Strategy Layer (`qbot/strategy/`) contains diverse trading strategies from traditional technical indicators to advanced AI models. This component generates trading signals based on market data.

```mermaid
graph TD
    A["qbot/strategy/"] --> B["Single-Factor Strategies"]
    A --> C["Machine Learning Strategies"]
    A --> D["Reinforcement Learning Strategies"]
    A --> E["Traditional Technical Strategies"]
    A --> F["Multi-Factor Models"]
    
    B --> B1["RSI (rsi_departure_strategy.py)"]
    B --> B2["ARBR (arbr_strategy.py)"]
    B --> B3["Aroon (aroon_strategy.py)"]
    B --> B4["StochRSI (stoch_rsi_strategy.py)"]
    
    C --> C1["GBDT Models (benchmarks/)"]
    C --> C2["Neural Network Models (benchmarks/)"]
    
    C1 --> C11["XGBoost"]
    C1 --> C12["LightGBM (lgb_strategy.py)"]
    C1 --> C13["CatBoost"]
    
    C2 --> C21["LSTM (lstm_strategy_bt.py)"]
    C2 --> C22["GRU"]
    C2 --> C23["Transformer"]
    
    D --> D1["Q-Learning (q-learning.py)"]
    D --> D2["RL Strategy (rl_strategy_bt.py)"]
    
    E --> E1["Moving Averages (bigger_than_ema_bt.py)"]
    E --> E2["Dual Moving Averages (klines_bt.py)"]
    E --> E3["SVM (svm_strategy.py)"]
    
    F --> F1["Multi-Strategy (multi_strategy_bt.py)"]
    F --> F2["Multi-Factor (multi_factor_strategy.py)"]
    F --> F3["SSA Optimization (ssa_strategy_bt.py)"]
```

Sources:
- [README.md:242-455]()
- [qbot/strategy/rsi_departure_strategy.py]()
- [qbot/strategy/arbr_strategy.py]()
- [qbot/strategy/aroon_strategy.py]()
- [qbot/strategy/stoch_rsi_strategy.py]()
- [qbot/strategy/lgb_strategy.py]()
- [qbot/strategy/lstm_strategy_bt.py]()
- [qbot/strategy/q-learning.py]()
- [qbot/strategy/rl_strategy_bt.py]()
- [qbot/strategy/bigger_than_ema_bt.py]()
- [qbot/strategy/klines_bt.py]()
- [qbot/strategy/svm_strategy.py]()
- [qbot/strategy/multi_strategy_bt.py]()
- [qbot/strategy/multi_factor_strategy.py]()
- [qbot/strategy/ssa_strategy_bt.py]()

### Trading Engine

The Trading Engine (`qbot/engine/trade/`) executes trading decisions by managing orders and interfacing with various markets. It supports multiple asset classes including stocks, futures, options, and cryptocurrencies.

```mermaid
graph TD
    A["qbot/engine/trade/"] --> B["Order Management"]
    A --> C["Position Management"]
    A --> D["Risk Management"]
    A --> E["Market Interfaces (engine_apis/)"]
    
    E --> E1["Stock Markets"]
    E --> E2["Futures Markets"]
    E --> E3["Options Markets"]
    E --> E4["Crypto Exchanges"]
    
    E1 --> F1["中泰XTP"]
    E1 --> F2["华鑫奇点"]
    E1 --> F3["同花顺"]
    E1 --> F4["华泰证券"]
    E1 --> F5["国泰君安"]
    E1 --> F6["中汇亿达"]
    E1 --> F7["恒生UFT"]
    E1 --> F8["掘金"]
    
    E2 --> H1["CTP"]
    E2 --> H2["CTPMini"]
    E2 --> H3["飞马Femas"]
    
    E3 --> I1["CTPOpt"]
    E3 --> I2["金证期权maOpt"]
    
    E4 --> G1["Binance"]
    E4 --> G2["OKEX"]
    E4 --> G3["Huobi"]
```

Sources:
- [README.md:508-541]()
- [qbot/engine/trade/engine_apis/venv/README.md:1-33]()

### Backtesting System

The Backtesting System (`qbot/engine/backtest/`) allows users to test trading strategies using historical data before deploying them in live markets, providing a simulation environment and performance analysis tools.

```mermaid
graph TD
    A["qbot/engine/backtest/"] --> B["Simulation Environment"]
    A --> C["Performance Analysis"]
    A --> D["Visualization"]
    
    B --> B1["Historical Data"]
    B --> B2["Trading Rules"]
    B --> B3["Cost Model"]
    
    C --> C1["Return Metrics"]
    C --> C2["Risk Metrics"]
    C --> C3["Drawdown Analysis"]
    
    D --> D1["Equity Curve"]
    D --> D2["Trade Distribution"]
    D --> D3["Performance Reports (quantstats)"]
    
    E["Backtest Frameworks"] --> E1["backtrader"]
    E --> E2["easyquant"]
    E --> E3["backtrader_plotting"]
    E --> E4["pyfolio"]
```

Sources:
- [README.md:664-704]()
- [requirements.txt:3-9]()

## GUI System

The GUI System provides a user-friendly interface built with wxPython. It consists of several panels for different aspects of the trading workflow.

```mermaid
graph TD
    A["mainframe.py"] --> B["ZhikuPanel (panel_zhiku.py)"]
    A --> C["WebPanel (widget_web.py)"]
    A --> D["PanelBacktest (panel_backtest.py)"]
    A --> E["TradePanel"]
    
    B --> B1["QbotHomePanel"]
    B --> B2["YanbaoPanel"]
    B --> B3["NotebookPanel"]
    
    B1 --> B11["Official Website Display"]
    
    B2 --> B21["Research Reports"]
    B2 --> B22["Report Selection"]
    
    B3 --> B31["Online Code Execution"]
    B3 --> B32["Jupyter Notebook Integration"]
    
    C --> C1["Web Content Display"]
    
    D --> D1["Stock Parameter Settings"]
    D --> D2["Backtest Parameter Settings"]
    D --> D3["Results Visualization"]
    D --> D4["Strategy Selection"]
    
    E --> E1["Account Management"]
    E --> E2["Order Placement"]
    E --> E3["Position Monitoring"]
```

Sources:
- [qbot/gui/panels/panel_zhiku.py:15-162]()
- [qbot/gui/panels/panel_backtest.py:31-1000]()
- [qbot/gui/widgets/widget_web.py]()

## Fund Strategies

The Fund Strategies component (`pyfunds/fund-strategies/`) is a JavaScript-based module for analyzing and evaluating funds, as well as comparing different investment strategies.

```mermaid
graph TD
    A["pyfunds/fund-strategies/"] --> B["Fund Analysis"]
    A --> C["Strategy Comparison"]
    A --> D["Investment Operations"]
    
    B --> B1["Fund Performance Evaluation"]
    B --> B2["Fund Historical Data Analysis"]
    
    C --> C1["Strategy Backtest"]
    C --> C2["Multi-Strategy Comparison"]
    
    D --> D1["Dollar-Cost Averaging"]
    D --> D2["Take Profit Strategies"]
    D --> D3["Additional Investment Timing"]
    
    E["Web Interface"] --> E1["Fund Search"]
    E --> E2["Strategy Setting"]
    E --> E3["Visualization"]
    E --> E4["Strategy Comparison"]
```

Sources:
- [pyfunds/fund-strategies/README.md:1-99]()

## Investool

Investool (`investool/`) is a Go-based tool for investment analysis and evaluation, focusing on stocks and funds with factor mining capabilities to support strategy development.

```mermaid
graph TD
    A["investool/"] --> B["Stock Evaluation"]
    A --> C["Fund Evaluation"]
    A --> D["Factor Mining"]
    
    B --> B1["Stock Screening"]
    B --> B2["Fundamental Analysis"]
    B --> B3["Technical Analysis"]
    
    C --> C1["Fund Screening"]
    C --> C2["Performance Analysis"]
    C --> C3["Fund Manager Evaluation"]
    
    D --> D1["Factor Development"]
    D --> D2["Factor Backtest"]
    D --> D3["Factor Combination"]
```

Sources:
- [README.md:242-455]()

## Component Integration

The components of Qbot are integrated through a layered architecture with the main application (`main.py`) connecting all components. The following diagram shows data and control flow between components:

```mermaid
flowchart TD
    A["main.py"] --> B["gui/mainframe.py"]
    
    B --> C["qbot/ Core Engine"]
    C --> D["qbot/data/"]
    C --> E["qbot/strategy/"]
    C --> F["qbot/engine/trade/"]
    C --> G["qbot/engine/backtest/"]
    C --> H["qbot/notify/"]
    C --> I["qbot/analyser/"]
    
    B --> J["pyfunds/fund-strategies/"]
    B --> K["investool/"]
    
    D --> |"Market Data"|E
    E --> |"Trading Signals"|F
    E --> |"Strategy Parameters"|G
    G --> |"Performance Metrics"|I
    F --> |"Execution Results"|H
    
    J --> |"Fund Analysis Results"|B
    K --> |"Stock Evaluation Results"|B
    
    F --> L["External Trading APIs"]
    L --> |"Order Status"|F
    H --> |"Notifications"|M["User Alerts"]
    
    N["GlobalEvent"] --> |"Event Notifications"|B
    N --> |"Event Notifications"|C
    O["file_utils.py"] --> |"Data Processing"|C
    P["utils.py"] --> |"Utility Functions"|C
```

Sources:
- [README.md:58-65]()
- [qbot/common/file_utils.py:1-51]()
- [qbot/common/utils.py:1-56]()
- [qbot/gui/global_event.py:1-25]()

## Notification System

Qbot includes a notification system to keep users informed of important events such as trading signals and execution results. It supports multiple notification channels.

```mermaid
graph TD
    A["Notification System"] --> B["Email Notifications"]
    A --> C["WeChat Notifications"]
    A --> D["Pop-up Alerts"]
    A --> E["Feishu Notifications"]
    
    B --> F["Trade Signals"]
    B --> G["Execution Results"]
    B --> H["Daily Reports"]
    
    C --> I["Trade Signals"]
    C --> J["Stock Recommendations"]
    
    D --> K["System Alerts"]
    D --> L["Trade Confirmations"]
    
    E --> M["Team Notifications"]
    E --> N["Performance Reports"]
    
    O["BaseService"] --> |"Notification Methods"|A
    P["GlobalEvent"] --> |"Event Triggering"|A
```

Sources:
- [README.md:210-239]()
- [utils/common/BaseService.py:164-166]()
- [qbot/gui/global_event.py:1-25]()

## Development and Deployment

Qbot supports multiple deployment options and uses CI/CD for consistent builds across platforms.

```mermaid
graph TD
    A["Development & Deployment"] --> B["Local Installation"]
    A --> C["Docker Container"]
    A --> D["GitHub Actions CI/CD"]
    
    B --> B1["env_setup.sh"]
    B --> B2["requirements.txt"]
    
    C --> C1["Dockerfile"]
    C --> C2["Container Runtime"]
    
    D --> D1["codeql-analysis.yml"]
    D --> D2["auto-trade.yml"]
    D --> D3["pylint.yml"]
    D --> D4["coverage.yml"]
    D --> D5["greetings.yml"]
    
    B1 --> B11["Environment Setup"]
    B1 --> B12["Dependency Installation"]
    B1 --> B13["Configuration"]
    
    B2 --> B21["wxPython"]
    B2 --> B22["pandas"]
    B2 --> B23["backtrader"]
    B2 --> B24["quantstats"]
    B2 --> B25["TA-Lib"]
    
    E["Release Process"] --> E1["qbot_release.sh"]
    E1 --> E2["PyInstaller Packaging"]
    E1 --> E3["Cross-platform Builds"]
```

Sources:
- [env_setup.sh:1-85]()
- [requirements.txt:1-29]()
- [scripts/qbot_release.sh:1-32]()
- [.github/workflows/greetings.yml:1-43]()
- [README.md:14-19]()

## Trading Indicators and Factors

The platform provides a comprehensive set of technical indicators and factors for strategy development:

| Category | Indicators |
|----------|------------|
| Technical Indicators | EMA, MACD, KDJ, RSRS, RSI, StochRSI, BIAS, BOLL, OBV, SAR, VOL |
| Fundamental Factors | P/E Ratio, P/B Ratio |
| Sentiment Indicators | ARBR, CR, PSY |
| Trend Indicators | DMI, CCI, ROC, ENE, SKDJ, LWR |
| Volatility Indicators | BBI, EMV, TRIX, DMA |
| AI-Generated | Qbot Smart Prediction, Buy/Sell Strength Indicator, MTM |

Sources:
- [README.md:459-503]()

## Supported Trading Platforms

The system interfaces with multiple trading platforms across different asset classes:

| Asset Class | Supported Platforms |
|-------------|-------------------|
| Stocks | 中泰XTP, 华鑫奇点, 华锐ATP, 宽睿OES, 同花顺, 东方财富, 华泰证券, 国泰君安, 中汇亿达, 恒生UFT, 掘金, 顶点飞创, 通达信 |
| Futures | CTP, CTPMini, 飞马Femas, 艾克朗科, 易达 |
| Options | CTPOpt, 金证期权maOpt, QWIN二开 |
| Cryptocurrencies | Binance, OKEX, Huobi |

The platform also supports simulation trading interfaces:

| API | Trading Types | Operating Systems |
|-----|--------------|-------------------|
| qbot_pro | Stocks, Futures, Funds, Crypto | Windows, Linux, Mac |
| 掘金仿真 | Stocks, Funds, Futures | Windows, Linux, Mac |
| 极星量化 | Futures | Windows, Mac |
| WonderTrader | Stocks, Futures | Windows, Linux |
| TradingView | Cryptocurrencies | Windows, Linux, Mac |
| Crypto Exchanges | Cryptocurrencies | Windows, Linux, Mac |

Sources:
- [README.md:508-551]()
- [qbot/engine/trade/engine_apis/venv/README.md:1-191]()

## Conclusion

Qbot integrates multiple components into a cohesive platform for quantitative trading, with its layered architecture providing modularity and flexibility. Its key strength lies in supporting both traditional trading strategies and advanced AI-powered approaches, offering a comprehensive environment for strategy development, backtesting, and execution.

Sources:
- [README.md:50-52]()
- [README.md:58-65]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [COMMUNITY.md](COMMUNITY.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/FQA.md](docs/FQA.md)
- [docs/Install_guide.md](docs/Install_guide.md)
- [docs/README.md](docs/README.md)
- [docs/statics/imgs/config_setting.jpg](docs/statics/imgs/config_setting.jpg)
- [docs/statics/imgs/email_config.jpg](docs/statics/imgs/email_config.jpg)
- [docs/statics/imgs/win_powershell.png](docs/statics/imgs/win_powershell.png)
- [env_setup.sh](env_setup.sh)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [requirements.txt](requirements.txt)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



This guide provides detailed instructions for installing and running the Qbot AI quantitative trading platform on different operating systems. Qbot currently supports Python 3.8 and 3.9 environments. Installation uses either Anaconda (recommended) or Docker.

For information about system architecture and key components, see page 1.1 and page 1.2. For post-install configuration (API keys, account JSON files, tokens), see page 2.1.

## System Requirements

Before installing Qbot, ensure your system meets the following requirements:

- **Operating System**: Windows, MacOS, or Linux (Ubuntu recommended)
- **Python**: Version 3.8 or 3.9 (other versions not officially tested)
- **Storage**: At least 5GB of free disk space
- **Memory**: Minimum 8GB RAM recommended

## Installation Methods

There are two primary methods to install Qbot. An automated shell script (`env_setup.sh`) is also available for Linux.

**Installation flow:**

```mermaid
flowchart TD
    A["Choose Installation Method"]
    A --> B["Anaconda (Recommended)"]
    A --> C["Docker (In Development)"]
    A --> D["env_setup.sh (Linux Automated)"]

    B --> E["conda create -n Qbot python=3.8"]
    E --> F["pip install -r dev/requirements.txt"]
    F --> G["Install wxPython + Ta-Lib (manual)"]
    G --> H["export PYTHONPATH"]
    H --> I["python main.py"]

    C --> J["docker build -t ufund-me:qbot-1.0.0 ."]
    J --> K["docker exec -it container bash"]

    D --> L["bash env_setup.sh"]
    L --> I
```

Sources: [docs/Install_guide.md:37-117](), [env_setup.sh:1-84](), [README.md:90-100]()

### Anaconda Installation (Recommended)

Anaconda provides the most stable and well-tested installation path for Qbot.

#### 1. Download and Install Anaconda

For **Linux**:
```bash
wget https://repo.continuum.io/archive/Anaconda3-5.3.1-Linux-x86_64.sh
bash Anaconda3-5.3.1-Linux-x86_64.sh
```

For **Windows** and **MacOS**, download the installer from the [Anaconda website](https://www.anaconda.com/products/individual) and follow the installation wizard.

After installation, add Anaconda to your PATH:
- **Linux/MacOS**: Add `export PATH=$HOME/anaconda3/bin:$PATH` to your `~/.bashrc` or `~/.zshrc` file
- **Windows**: This should be done automatically during installation

Verify installation by running:
```bash
conda list
```

#### 2. Create a Conda Environment

Create a dedicated environment for Qbot:

```bash
conda create -n Qbot python=3.8
conda activate Qbot
```

#### 3. Clone the Qbot Repository

```bash
cd ~/
git clone https://github.com/UFund-Me/Qbot
```

#### 4. Install Dependencies

Navigate to the Qbot directory and install required packages. The `dev/` directory contains pre-built wheels for packages that require manual installation (wxPython, Ta-Lib):

```bash
cd Qbot
pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple
pip install --no-index --find-links=$(pwd)/dev -r requirements.txt
```

Alternatively, install directly from PyPI (requires internet access):

```bash
pip install -r dev/requirements.txt
```

#### 5. Set PYTHONPATH

Before running, set the Python path to include the project root and the multi-factor model learner:

```bash
export PYTHONPATH=${PYTHONPATH}:$(pwd):$(pwd)/backend/multi-fact/mfm_learner
```

On Windows, use `set` instead of `export`.

Sources: [docs/Install_guide.md:64-69](), [env_setup.sh:10-22](), [README.md:98-99]()

### Special Library Installation

Two libraries require special attention during installation:

#### wxPython Installation

**Linux (Ubuntu 20.04)**:
```bash
pip install -U \
  -f https://extras.wxpython.org/wxPython4/extras/linux/gtk3/ubuntu-20.04/ \
  wxPython
```

**Windows**:
```bash
python -m pip install dev/wxPython-4.2.1-cp38-cp38-win_amd64.whl
```

**MacOS**:
```bash
brew install wxpython
```

#### Ta-Lib Installation

**Linux**:
```bash
python -m pip install dev/TA_Lib-0.4.28-cp38-cp38-linux_x86_64.whl
```

**Windows**:
```bash
python -m pip install dev/TA_Lib-0.4.21-cp38-cp38-win_amd64.whl
```

**MacOS**:
```bash
which brew || /usr/bin/ruby -e "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/master/install)"
brew install ta-lib
pip install ta-lib
```

The following table summarizes platform-specific wheel files included in `dev/`:

| Library | Linux | Windows | MacOS |
|---|---|---|---|
| wxPython | `dev/wxPython-4.2.0-cp38-cp38-linux_x86_64.whl` | `dev/wxPython-4.2.1-cp38-cp38-win_amd64.whl` | `brew install wxpython` |
| Ta-Lib | `dev/TA_Lib-0.4.28-cp38-cp38-linux_x86_64.whl` | `dev/TA_Lib-0.4.21-cp38-cp38-win_amd64.whl` | `brew install ta-lib && pip install ta-lib` |

Sources: [docs/Install_guide.md:76-93](), [requirements.txt:1-13]()

### MacOS Additional Requirements

MacOS users need to install additional dependencies before proceeding:

```bash
brew install hdf5
brew install c-blosc
export HDF5_DIR=/opt/homebrew/opt/hdf5 
export BLOSC_DIR=/opt/homebrew/opt/c-blosc
```

Sources: [docs/Install_guide.md:94-102]()

### Docker Installation (Alternative)

Docker support is currently under development. The Dockerfile is located in the `dev/` directory:

```bash
cd ~/Qbot/dev
docker build -t ufund-me:qbot-1.0.0 .
docker images
docker start <image-id>
docker exec -it <container-id> bash
```

Sources: [docs/Install_guide.md:110-120]()

### Automated Setup Script (Linux)

`env_setup.sh` automates the full Anaconda + dependency install process on Linux:

```bash
bash env_setup.sh
```

The script installs Anaconda, creates a `qbot` conda environment (Python 3.9), installs `requirements.txt`, and launches `main.py`. It also sets placeholder environment variables for email notification credentials (`USER_ID`, `PASSWORD`, `MAIL_LICENSE`) that you should replace with your own values.

Sources: [env_setup.sh:1-84]()

## Configuration

Detailed configuration is covered in page 2.1. As a summary, configuration involves:

- **API keys / tokens**: Set in the Settings → Parameter Configuration dialog (`ParamsConfigDialog`) within the GUI.
- **Account credentials**: JSON config files for each asset class (stocks, futures, options, crypto, funds).
- **Notification settings**: Email SMTP or WeChat credentials (also in the Settings dialog).

The configuration UI is launched from `main.py` → `MainFrame` (menu bar → Settings).

**Configuration entry points:**

```mermaid
flowchart LR
    mainpy["main.py"]
    mainpy --> MainFrame["MainFrame\nqbot/gui/mainframe.py"]
    MainFrame --> MenuBar["Menu Bar\n(Settings)"]
    MenuBar --> ParamsConfigDialog["ParamsConfigDialog\n(API keys, account config)"]
    MainFrame --> TradePanel["TradePanel\n(account credentials)"]
    ParamsConfigDialog --> tokens["tokens.json\n(API keys)"]
    ParamsConfigDialog --> accountjson["Account JSON files\n(stocks/futures/crypto/funds)"]
```

Sources: [docs/Install_guide.md:122-141](), [env_setup.sh:25-34]()

## Running Qbot

After installation and configuration, launch Qbot via `main.py`. The entry point initializes the `wx.App` and `MainFrame`.

```bash
# Linux / Windows
python main.py

# MacOS — must use pythonw, not python
pythonw main.py
```

The full recommended launch sequence:

```bash
cd ~/Qbot
export PYTHONPATH=${PYTHONPATH}:$(pwd):$(pwd)/backend/multi-fact/mfm_learner
python main.py       # or pythonw on Mac
```

Sources: [docs/Install_guide.md:142-147](), [env_setup.sh:71-78](), [README.md:98-100]()

## Verification

After installation, verify that Qbot is working correctly by checking the following:

1. The main interface loads without errors
2. You can access the backtesting panel
3. Data sources can be queried successfully
4. Trading platform connections are established

## Troubleshooting Common Issues

### No module named 'Crypto'

```
pip uninstall crypto
pip uninstall pycryptodome
pip install pycryptodome
```

### Font issues with matplotlib

If you encounter font warnings like: "matplotlib.font_manager - WARNING - findfont: Generic family 'sans-serif' not found because none of the following families were found: SimHei"

Follow the solutions in these resources:
- https://blog.csdn.net/weixin_47723732/article/details/134662968
- https://blog.csdn.net/weixin_54780036/article/details/138709739

### Bokeh version compatibility issue

If you see: "AttributeError: unexpected attribute 'plot_width' to figure, similar attributes are outer_width, width or min_width"

```
pip install bokeh==2.3.3
```

### Pandas indexing warning

If you encounter: "Multi-dimensional indexing (e.g. `obj[:, None]`) is no longer supported. Convert to a numpy array before indexing instead."

```
pip install --upgrade pandas
```

Sources: [docs/FQA.md:42-67]()

## Component Map After Installation

After a successful install, the following code entities are activated when `main.py` runs:

**Runtime component map (main.py entry point):**

```mermaid
graph TD
    mainpy["main.py"]

    mainpy --> wxApp["wx.App"]
    wxApp --> MainFrame["MainFrame\nqbot/gui/mainframe.py"]

    MainFrame --> ZhikuPanel["ZhikuPanel\n(投研智库)"]
    MainFrame --> WebPanel_cgpt["WebPanel\n(ChatGPT)"]
    MainFrame --> WebPanel_ai["WebPanel\n(AI选股)"]
    MainFrame --> WebPanel_fund["WebPanel\n(基金策略)"]
    MainFrame --> PanelBacktest["PanelBacktest\n(回测)"]
    MainFrame --> TradePanel["TradePanel\n(在线交易)"]

    PanelBacktest --> strategies["qbot/strategies/\n(backtrader strategies)"]
    PanelBacktest --> DataLayer["Data APIs\n(tushare, yfinance, akshare)"]

    TradePanel --> MainEngine["easyquant.MainEngine\npytrader/easyquant/main_engine.py"]
    MainEngine --> EventEngine["EventEngine"]
    MainEngine --> ClockEngine["ClockEngine"]
    MainEngine --> QuotationEngine["QuotationEngine"]
```

Sources: [docs/Install_guide.md:150-165](), [README.md:59-66]()

## Fund Strategies Module Installation

Qbot includes a fund strategies analysis module that can be set up separately:

```bash
cd ~/Qbot/pyfunds/fund-strategies
npm install
npm start
```

Alternatively, you can use Docker:

```bash
cd ~/Qbot/pyfunds/fund-strategies
docker build -t fund_strategy .
docker run -dp 8000:8000 fund_strategy --name="fund_strategy_instance"
```

Once started, you can access the fund strategies module at `http://localhost:8000`.

Sources: [pyfunds/fund-strategies/README.md:36-69]()

## Next Steps

After completing the installation and basic setup:

1. Explore the [User Interface](#3) to become familiar with Qbot's features
2. Learn about [Trading Strategies](#4) available in Qbot
3. Try [Backtesting Interface](#3.1) to test strategies with historical data
4. Set up [Automated Trading](#5) if desired

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COMMUNITY.md](COMMUNITY.md)
- [LICENSE](LICENSE)
- [docs/FQA.md](docs/FQA.md)
- [docs/Install_guide.md](docs/Install_guide.md)
- [docs/statics/imgs/config_setting.jpg](docs/statics/imgs/config_setting.jpg)
- [docs/statics/imgs/email_config.jpg](docs/statics/imgs/email_config.jpg)
- [docs/statics/imgs/win_powershell.png](docs/statics/imgs/win_powershell.png)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/engine/config.py](qbot/engine/config.py)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)

</details>



This page documents all configuration touchpoints in Qbot: the directory path constants defined in `config.py`, the per-asset-class account credential files, the API key token file, and the Settings UI dialog that lets users input credentials interactively. For information about how the trading engine uses these credentials at runtime, see [5.2](#5.2). For the installation process that precedes this configuration, see [2](#2).

---

## Configuration Architecture

Qbot separates configuration into three categories:

| Category | Mechanism | Location |
|---|---|---|
| Directory/path constants | Python module constants | `qbot/engine/config.py` |
| API tokens and keys | JSON file | `qbot/engine/tokens.json` |
| Trading account credentials | Per-asset JSON files | `qbot/engine/trade/engine_apis/` |
| UI-driven credential entry | `ParamsConfigDialog` | `qbot/gui/elements/def_dialog.py` |

Both `qbot/engine/config.py` and `qbot/common/config.py` define identical sets of constants. Components import from whichever is closer in their package hierarchy. All paths are computed at import time using `pathlib.Path(__file__).parent...` chains, so the constants are always relative to the installed repo root and require no manual path editing.

**Configuration file layout**

```mermaid
graph TD
    ROOT["QBOT_TOP_DIR\n(repo root)"]

    ROOT --> DATA["DATA_DIR\ndata/"]
    ROOT --> RESULT["RESULT_DIR\nresults/"]
    ROOT --> DOCS["DOCS_DIR\ndocs/"]
    ROOT --> ENGINE["ENGINE_DIR\nqbot/engine/"]

    DATA --> HDF5["DATA_DIR_HDF5\ndata/hdf5/"]
    DATA --> CSV["DATA_DIR_CSV\ndata/stocks/"]
    DATA --> FUTURES_D["FUTURES_DATA_DIR\ndata/futures/"]
    DATA --> FUNDS_D["FUNDS_DATA_DIR\ndata/funds/"]
    DATA --> BTC_D["BTC_DATA_DIR\ndata/btc/"]
    DATA --> OPTIONS_D["OPTIONS_DATA_DIR\ndata/options/"]
    DATA --> MULTIFACTS["MULTI_FACTS_DIR\ndata/multi-facts/"]
    DATA --> QLIB["QLIB_DATA_DIR\ndata/qlib_data/"]

    RESULT --> BKT["BKT_RESULT_DIR\nresults/bkt_result/"]
    RESULT --> INDIC["INDICAT_RESULT_DIR\nresults/indicators/"]
    RESULT --> BKRESULT["BACKTEST_RESULT_DIR\nresults/bk_result/"]
    RESULT --> HDF5BKT["DATA_DIR_HDF5_BKT_RESULTS\nresults/hdf5/"]

    DOCS --> REPORTS["RESEARCH_REPORTS\ndocs/research_reports/"]
    DOCS --> NOTEBOOKS["NOTEBOOK_DIR\ndocs/notebook/"]

    ENGINE --> TOKENS["TOKENS_FILE\ntokens.json"]
    ENGINE --> TRADE_APIS["trade/engine_apis/"]
```

Sources: [qbot/engine/config.py:1-89](), [qbot/common/config.py:1-89]()

---

## Directory Path Constants

Both config modules expose the following constants. They are all `pathlib.Path` objects and are created automatically on import if they don't exist (see the `dirs` loop).

### Top-Level Directories

| Constant | Resolved Path |
|---|---|
| `QBOT_TOP_DIR` | repo root (three levels up from `config.py`) |
| `DATA_DIR` | `<root>/data/` |
| `RESULT_DIR` | `<root>/results/` |
| `ASSERTS_DIR` | `<root>/qbot/asserts/` |
| `DOCS_DIR` | `<root>/docs/` |
| `ENGINE_DIR` | `<root>/qbot/engine/` |

### Data Subdirectories

| Constant | Path |
|---|---|
| `DATA_DIR_HDF5` | `data/hdf5/` |
| `DATA_DIR_CSV` | `data/stocks/` |
| `FUTURES_DATA_DIR` | `data/futures/` |
| `FUNDS_DATA_DIR` | `data/funds/` |
| `BTC_DATA_DIR` | `data/btc/` |
| `OPTIONS_DATA_DIR` | `data/options/` |
| `MULTI_FACTS_DIR` | `data/multi-facts/` |
| `QLIB_MLRUNS_DIR` | `data/qlib_mlruns/` |
| `QLIB_DATA_DIR` | `data/qlib_data/` |
| `DATA_DIR_HDF5_ALL` | `data/hdf5/all.h5` |
| `DATA_DIR_HDF5_CACHE` | `data/hdf5/cache.h5` |

### Result Subdirectories

| Constant | Path |
|---|---|
| `DATA_DIR_HDF5_BKT_RESULTS` | `results/hdf5/` |
| `BKT_RESULT_DIR` | `results/bkt_result/` |
| `INDICAT_RESULT_DIR` | `results/indicators/` |
| `BACKTEST_RESULT_DIR` | `results/bk_result/` |

### Reference Data CSV Files

| Constant | Path |
|---|---|
| `STOCK_LIST_CSV` | `data/stock_code.csv` |
| `FUTURES_LIST_CSV` | `data/futures_code.csv` |
| `OPTIONS_LIST_CSV` | `data/options_code.csv` |

### Auto-Created Directories

The module iterates a `dirs` list at import time and calls `.mkdir(exist_ok=True, parents=True)` on each entry. The following directories are guaranteed to exist after the module loads:

[qbot/engine/config.py:75-89]()

```
data/
data/stocks/
results/bkt_result/
results/indicators/
data/multi-facts/
data/qlib_mlruns/
data/qlib_data/
results/hdf5/
docs/research_reports/
docs/notebook/
```

Sources: [qbot/engine/config.py:1-89](), [qbot/common/config.py:1-89]()

---

## Account Credential Files

Each asset class has two JSON credential files: one for live trading (`account.json`) and one for simulated trading (`sim_account.json`). The constants pointing to these files are:

**Account configuration constants and their file paths**

```mermaid
graph LR
    ENGINE["ENGINE_DIR\nqbot/engine/"]

    ENGINE --> TRADE["trade/engine_apis/"]

    TRADE --> STOCKS_DIR["stocks/"]
    TRADE --> FUTURES_DIR["futures/"]
    TRADE --> OPTIONS_DIR["options/"]
    TRADE --> BTC_DIR["btc/"]
    TRADE --> FUNDS_DIR["funds/"]

    STOCKS_DIR --> SAR["STOCK_REAL_ACCOUNT\naccount.json"]
    STOCKS_DIR --> SAS["STOCK_SIM_ACCOUNT\nsim_account.json"]

    FUTURES_DIR --> FAR["FUTURES_REAL_ACCOUNT\naccount.json"]
    FUTURES_DIR --> FAS["FUTURES_SIM_ACCOUNT\nsim_account.json"]

    OPTIONS_DIR --> OAR["OPTIONS_REAL_ACCOUNT\naccount.json"]
    OPTIONS_DIR --> OAS["OPTIONS_SIM_ACCOUNT\nsim_account.json"]

    BTC_DIR --> BAR["BTC_REAL_ACCOUNT\naccount.json"]
    BTC_DIR --> BAS["BTC_SIM_ACCOUNT\nsim_account.json"]

    FUNDS_DIR --> FUNDAR["FUNDS_REAL_ACCOUNT\naccount.json"]
    FUNDS_DIR --> FUNDAS["FUNDS_SIM_ACCOUNT\nsim_account.json"]
```

Sources: [qbot/engine/config.py:53-63]()

### Account File Constants

| Constant | File Path |
|---|---|
| `STOCK_REAL_ACCOUNT` | `qbot/engine/trade/engine_apis/stocks/account.json` |
| `FUTURES_REAL_ACCOUNT` | `qbot/engine/trade/engine_apis/futures/account.json` |
| `OPTIONS_REAL_ACCOUNT` | `qbot/engine/trade/engine_apis/options/account.json` |
| `BTC_REAL_ACCOUNT` | `qbot/engine/trade/engine_apis/btc/account.json` |
| `FUNDS_REAL_ACCOUNT` | `qbot/engine/trade/engine_apis/funds/account.json` |
| `STOCK_SIM_ACCOUNT` | `qbot/engine/trade/engine_apis/stocks/sim_account.json` |
| `FUTURES_SIM_ACCOUNT` | `qbot/engine/trade/engine_apis/futures/sim_account.json` |
| `OPTIONS_SIM_ACCOUNT` | `qbot/engine/trade/engine_apis/options/sim_account.json` |
| `BTC_SIM_ACCOUNT` | `qbot/engine/trade/engine_apis/btc/sim_account.json` |
| `FUNDS_SIM_ACCOUNT` | `qbot/engine/trade/engine_apis/funds/sim_account.json` |

Each `account.json` holds the credentials (username, password, token, or API key/secret pair) required by the broker or exchange adapter for that asset class. The exact fields inside each JSON depend on the specific broker being used. Refer to [3.3](#3.3) for the complete list of supported broker platforms per asset class.

---

## API Key File: `tokens.json`

`TOKENS_FILE` resolves to `qbot/engine/tokens.json`. This file stores third-party data provider API keys — for example, Tushare tokens, Baostock credentials, and any other service that requires authentication for market data access.

The path constant is defined at:

[qbot/engine/config.py:51]()

Populate `tokens.json` before running any strategy that pulls live market data. The file is not committed to version control; you must create it manually or through the Settings UI.

---

## Settings UI: `ParamsConfigDialog`

The GUI provides a settings dialog reachable from the menu bar:

**Menu Bar** → **设置** → **参数配置**

This triggers the `on_params_conf` handler in `MainFrame`, which opens `ParamsConfigDialog`. This dialog is the primary interactive method for entering API keys and account credentials without editing JSON files manually.

**Settings UI flow**

```mermaid
flowchart TD
    MB["MenuBar\n'设置' menu"]
    MI["wx.MenuItem\n'参数配置'"]
    BIND["MainFrame.Bind\nwx.EVT_MENU → on_params_conf"]
    OPC["MainFrame.on_params_conf()"]
    DLG["ParamsConfigDialog\nqbot/gui/elements/def_dialog.py"]
    TOKFILE["TOKENS_FILE\nqbot/engine/tokens.json"]
    ACCTFILES["account.json files\ntrade/engine_apis/*/"]

    MB --> MI
    MI --> BIND
    BIND --> OPC
    OPC --> DLG
    DLG --> TOKFILE
    DLG --> ACCTFILES
```

Sources: [qbot/gui/mainframe.py:39-50]()

The relevant binding in `MainFrame.init_menu_bar`:

[qbot/gui/mainframe.py:46-49]()

The dialog presents fields organized by trading platform type. For crypto exchanges, users enter `api_key` and `api_secret` obtained from the exchange's API management page (e.g., Binance API Management). For stock brokers, users enter the account number and token provided at account opening.

---

## Notification Configuration

An optional email/SMS notification configuration is separate from trading credentials. The install guide references an email configuration screen (`email_config.jpg`) for setting up alert delivery. This is configured independently of the main `tokens.json` file.

Sources: [docs/Install_guide.md:138-141]()

---

## ChromeDriver Paths

Automated web-based broker integrations (using `easytrader`-style WebTrader) require a ChromeDriver binary. Three platform-specific constants are defined:

| Constant | Path |
|---|---|
| `CHROME_DRIVER_WIN` | `qbot/engine/trade/engine_apis/venv/chromedriver-win64-v122/chromedriver.exe` |
| `CHROME_DRIVER_LINUX` | `qbot/engine/trade/engine_apis/venv/chromedriver-linux64-v122/chromedriver` |
| `CHROME_DRIVER_MAC` | `qbot/engine/trade/engine_apis/venv/chromedriver-mac-x64-v122/chromedriver` |

These paths are pre-set to the bundled v122 ChromeDriver binaries. No manual configuration is needed unless you need a different ChromeDriver version.

Sources: [qbot/engine/config.py:65-73]()

---

## Supported Trading Platforms

The `macros.py` module defines the set of platforms available in the trading UI dropdowns. These are not configuration files themselves, but determine which account credential format is expected.

**Platform lists in `qbot/common/macros.py`**

```mermaid
graph TD
    MACROS["qbot/common/macros.py"]

    MACROS --> TP["trade_platforms\nStock Brokers"]
    MACROS --> BTP["btc_trade_platforms\nCrypto Exchanges"]
    MACROS --> FTP["futures_trade_platforms\nFutures Brokers"]

    TP --> TP1["同花顺"]
    TP --> TP2["东方财富"]
    TP --> TP3["华泰证券"]
    TP --> TP4["国泰君安"]
    TP --> TP5["掘金 (simulation)"]
    TP --> TP6["中泰XTP"]
    TP --> TPX["...11 total"]

    BTP --> BTP1["欧易OKEX"]
    BTP --> BTP2["火币Huobi"]
    BTP --> BTP3["币安Binance"]
    BTP --> BTPX["...8 total"]

    FTP --> FTP1["CTP"]
    FTP --> FTP2["易达"]
    FTP --> FTP3["飞马Femas"]
    FTP --> FTPX["...5 total"]
```

Sources: [qbot/common/macros.py:31-68]()

| List | Variable | Count |
|---|---|---|
| Stock brokers | `trade_platforms` | 15 entries |
| Crypto exchanges | `btc_trade_platforms` | 11 entries |
| Futures brokers | `futures_trade_platforms` | 5 entries |

The account JSON files under `trade/engine_apis/stocks/`, `trade/engine_apis/btc/`, and `trade/engine_apis/futures/` must be populated with credentials matching the selected platform from these lists. For more on how the TradePanel uses these lists, see [3.3](#3.3).

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [env_setup.sh](env_setup.sh)
- [main.py](main.py)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



The Qbot User Interface provides a comprehensive environment for quantitative trading research, strategy backtesting, and trading execution. This document describes the main components and functionality of the Qbot graphical user interface, which is built using the wxPython framework.

For configuration options and system setup information, see [Installation & Setup](#2).

## Overview

The Qbot GUI is designed as a multi-panel application where users can switch between different functional areas. It provides tools for accessing research resources, configuring and running strategy backtests, and executing trades.

```mermaid
graph TD
    Main["MainFrame"] --> Panels
    
    subgraph "Panel System"
        Panels --> BacktestPanel["PanelBacktest (Backtesting)"]
        Panels --> ZhikuPanel["ZhikuPanel (Research)"]
        Panels --> WebPanel["WebPanel (Web Content)"]
        Panels --> TradePanel["TradePanel (Trading)"]
    end
    
    BacktestPanel --> ParamNotebook["Parameter Notebook"]
    BacktestPanel --> ResultsViewer["Backtest Results Viewer"]
    
    ZhikuPanel --> ZhikuTabs["Notebook Tabs"]
    ZhikuTabs --> QbotHomePanel["Qbot Website"]
    ZhikuTabs --> YanbaoPanel["Research Reports"]
    ZhikuTabs --> NotebookPanel["Online Code Notebook"]
```

Sources: [main.py:8-13](), [qbot/gui/panels/panel_backtest.py:31-66](), [qbot/gui/panels/panel_zhiku.py:148-162]()

## Main Interface Components

The main interface consists of the following key components:

1. **Main Frame** - The primary application window which hosts all panels
2. **Panel System** - A set of panels for different functionality areas
3. **Web Integration** - Browser-like capabilities for displaying content
4. **Configuration Dialogs** - For setting up trading parameters

The application is launched through `main.py`, which creates the `MainFrame` and initializes the application loop:

```mermaid
sequenceDiagram
    participant User
    participant App as "wx.App"
    participant MainFrame as "MainFrame"
    participant Panels as "Specialized Panels"
    
    User->>App: Start Application
    App->>MainFrame: Create (title="AI智能量化投研平台")
    MainFrame->>Panels: Initialize
    MainFrame->>App: Show()
    App->>User: Display GUI
    User->>Panels: Interact with panels
```

Sources: [main.py:8-13]()

## Panel System

The Qbot interface is organized into specialized panels, each dedicated to specific functionality:

| Panel | Purpose | Key Features |
|-------|---------|--------------|
| PanelBacktest | Strategy backtesting | Parameter configuration, result visualization |
| ZhikuPanel | Research resources | Research reports, website access, code notebooks |
| TradePanel | Trading execution | Account management, order placement |
| WebPanel | Web content display | Embedded browser functionality |

Each panel can be accessed through the main application window, allowing users to switch between different workflows.

Sources: [qbot/gui/panels/panel_backtest.py:31-42](), [qbot/gui/panels/panel_zhiku.py:148-162]()

## Backtesting Interface

The backtesting interface (`PanelBacktest`) is one of the core components of the Qbot UI. It allows users to configure and run strategy backtests against historical market data.

```mermaid
graph TD
    PanelBacktest["PanelBacktest"] --> Layout["Layout Components"]
    
    Layout --> ParaNotebook["Parameter Notebook"]
    Layout --> BackWebPanel["Web Results Panel"]
    
    ParaNotebook --> StockPanel["Stock Parameters Tab"]
    ParaNotebook --> BacktestPanel["Backtest Parameters Tab"]
    
    StockPanel --> StartDate["Start Date Picker (dpc_start_time)"]
    StockPanel --> EndDate["End Date Picker (dpc_end_time)"]
    StockPanel --> StockCode["Stock Code Input (stock_code_input)"]
    StockPanel --> Period["Period Selection (stock_period_cbox)"]
    StockPanel --> Authority["Authority Selection (stock_authority_cbox)"]
    StockPanel --> LoadData["Load Data Button (load_data_but)"]
    
    BacktestPanel --> Benchmark["Benchmark Selection (stock_benchmark_cbox)"]
    BacktestPanel --> InitCash["Initial Cash (init_cash_input)"]
    BacktestPanel --> TradeSize["Trade Size (init_stake_input)"]
    BacktestPanel --> Slippage["Slippage (init_slippage_input)"]
    BacktestPanel --> Commission["Commission (init_commission_input)"]
    BacktestPanel --> StampDuty["Stamp Duty (init_tax_input)"]
    BacktestPanel --> Strategy["Strategy Selection (stock_strategy_cbox)"]
    BacktestPanel --> StartBacktest["Start Backtest Button (start_back_but)"]
```

The backtesting interface is divided into two main sections:

1. **Parameter Configuration** - A notebook with tabs for:
   - Stock Parameters - Configure the stock selection, time period, and data options
   - Backtest Parameters - Set up the backtest conditions including initial capital, fees, and strategy

2. **Results Visualization** - A web panel that displays backtest results in a graphical format

The interface maintains configuration state in two dictionaries:
- `backtest_opts` - Stores options like time range, benchmark, and selected strategy
- `backtest_config` - Stores trading parameters like initial cash, commission rates, and slippage

Sources: [qbot/gui/panels/panel_backtest.py:31-96](), [qbot/gui/panels/panel_backtest.py:123-144](), [qbot/gui/panels/panel_backtest.py:145-346](), [qbot/gui/panels/panel_backtest.py:348-539]()

## Research & Knowledge Base (Zhiku)

The Zhiku Panel provides access to research resources and knowledge tools. It's organized as a tabbed interface with several components:

```mermaid
graph TD
    ZhikuPanel["ZhikuPanel"] --> Tabs["Notebook Tabs (wx.Notebook)"]
    
    Tabs --> QbotHome["QbotHomePanel"]
    Tabs --> Yanbao["YanbaoPanel (Research Reports)"]
    Tabs --> Notebook["NotebookPanel (Online Code)"]
    
    QbotHome --> QbotWebsite["Qbot Website WebPanel (show_url)"]
    
    Yanbao --> ReportSelection["Report Selection Combo (combo_yanbao)"]
    Yanbao --> ReportViewer["Report Viewer WebPanel (page_view)"]
    Yanbao --> HttpServer["HTTP Server (init_reports_httpserver)"]
    
    Notebook --> RunButton["Run Notebook Button (start_btn)"]
    Notebook --> NotebookViewer["Notebook Viewer WebPanel (notebook_page)"]
    Notebook --> JupyterProcess["Jupyter Process (start_online_notebook)"]
```

The three main tabs in the Zhiku Panel are:

1. **Qbot Official Website** - Displays the Qbot project website at https://ufund-me.github.io/Qbot
2. **Research Reports** - Provides access to a library of securities investment research reports in PDF format
3. **Online Notebook** - Allows running code in a Jupyter notebook environment

The Research Reports tab uses a local HTTP server (running on port 9080) to serve PDF files from the research reports directory. The Online Notebook tab launches a Jupyter notebook server on port 8800 to provide an interactive coding environment.

Sources: [qbot/gui/panels/panel_zhiku.py:15-42](), [qbot/gui/panels/panel_zhiku.py:44-104](), [qbot/gui/panels/panel_zhiku.py:107-146](), [qbot/gui/panels/panel_zhiku.py:148-162]()

## Web Integration

A key feature of the Qbot interface is its integration of web content through the `WebPanel` component. This component is used in multiple panels to display:

- Backtest results in interactive charts
- Research reports in PDF format
- The Qbot official website
- Jupyter notebooks for code execution

```mermaid
graph TD
    WebPanel["WebPanel (widget_web.py)"] --> Methods["Key Methods"]
    
    Methods --> ShowURL["show_url(url)"]
    Methods --> ShowFile["show_file(file_path)"]
    Methods --> ShowHTML["show_html(html_content)"]
    
    WebPanel --> UsedIn["Used In Components"]
    
    UsedIn --> BacktestResults["Backtest Results (BackWebPanel)"]
    UsedIn --> QbotSite["Qbot Website (homepage)"]
    UsedIn --> ResearchPDFs["Research PDFs (page_view)"]
    UsedIn --> JupyterNotebook["Jupyter Notebook (notebook_page)"]
```

The `WebPanel` provides browser-like functionality, enabling the application to display rich web content without requiring an external browser. It's used extensively throughout the application to create a seamless experience between native UI components and web-based content.

Sources: [qbot/gui/panels/panel_backtest.py:67](), [qbot/gui/panels/panel_zhiku.py:38-41](), [qbot/gui/panels/panel_zhiku.py:78-80](), [qbot/gui/panels/panel_zhiku.py:125-126]()

## Event Handling

The Qbot UI implements an event-driven architecture where user interactions trigger events that are processed by the application. The system uses wxPython's event handling mechanisms and a custom `GlobalEvent` system for application-wide events.

```mermaid
flowchart LR
    User["User"] --> |"Interacts with"| UI["UI Components"]
    UI --> |"Generates"| WxEvents["wxPython Events"]
    UI --> |"Publishes to"| GlobalEvent["GlobalEvent System"]
    
    WxEvents --> |"Handled by"| EventHandlers["Event Handler Methods"]
    GlobalEvent --> |"Notifies"| Observers["Observer Components"]
    
    EventHandlers --> |"Updates"| UIState["UI State"]
    Observers --> |"Updates"| AppState["Application State"]
    
    UIState --> |"Refreshes"| UI
    AppState --> |"Refreshes"| UI
```

The `GlobalEvent` system allows components to publish events that can be observed by other parts of the application, enabling loose coupling between UI components. The system is implemented in `global_event.py` and provides:

1. `add_observer(msg_type, observer)` - Registers an observer for a specific message type
2. `notify(msg_type, data)` - Notifies all observers of a specific message type with data

This pattern allows different parts of the UI to communicate without direct dependencies, making the system more modular and maintainable.

Sources: [qbot/gui/global_event.py:4-24]()

## Date Handling and Utilities

The UI system includes utilities for handling date conversions between wxPython's date format and Python's native date objects. These utilities are used in the backtesting interface for setting date ranges.

```mermaid
graph TD
    DateConversion["Date Conversion Utilities"] --> PyToWx["_pydate2wxdate()"]
    DateConversion --> WxToPy["_wxdate2pydate()"]
    
    PyToWx --> |"Input"| PythonDate["Python datetime.date"]
    PyToWx --> |"Output"| WxDate1["wx.DateTime"]
    
    WxToPy --> |"Input"| WxDate2["wx.DateTime"]
    WxToPy --> |"Output"| PythonDate2["Python datetime.date"]
    
    WxDate1 --> |"Used in"| DatePickers["Date Pickers (dpc_start_time, dpc_end_time)"]
    PythonDate2 --> |"Used in"| BacktestConfig["Backtest Configuration"]
```

These utility functions are essential for the backtesting interface, where date ranges need to be converted between wxPython's date picker controls and Python's date objects for processing. The functions handle the conversion seamlessly, allowing the UI to work with dates in the appropriate format for each context.

Sources: [qbot/gui/gui_utils.py:4-21](), [qbot/gui/panels/panel_backtest.py:151-186](), [qbot/gui/panels/panel_backtest.py:549-561]()

## Configuration & Dialog System

The Qbot UI provides dialog components for displaying messages and collecting user input. These components are used throughout the application to interact with the user for configuration and notification purposes.

```mermaid
graph TD
    DialogSystem["Dialog System"] --> MessageDialog["MessageDialog"]
    DialogSystem --> ConfigDialogs["Configuration Dialogs"]
    
    MessageDialog --> |"Used for"| Notifications["User Notifications"]
    MessageDialog --> |"Used for"| Errors["Error Messages"]
    MessageDialog --> |"Used for"| Confirmations["Confirmation Prompts"]
    
    ConfigDialogs --> |"Used for"| BacktestConfig["Backtest Configuration"]
    ConfigDialogs --> |"Used for"| TradeSetup["Trading Setup"]
    
    Notifications --> |"Example"| PremiumFeature["Premium Feature Messages"]
    BacktestConfig --> |"Example"| StrategyParams["Strategy Parameters"]
```

The dialog system provides a consistent way to interact with users across the application. The `MessageDialog` component is used for simple notifications, while more complex configuration dialogs are used for collecting structured input for backtesting and trading operations.

In the backtesting panel, dialogs are used to notify users about premium features and to collect configuration parameters for strategy execution. This provides a clean separation between the UI components and the business logic of the application.

Sources: [qbot/gui/panels/panel_backtest.py:22](), [qbot/gui/panels/panel_backtest.py:607-617]()

## User Interface Navigation Flow

The following diagram illustrates how users typically navigate through the Qbot interface:

```mermaid
flowchart TD
    Start["Start Qbot (main.py)"] --> MainInterface["Main Interface (MainFrame)"]
    
    MainInterface --> ResearchPanel["Research Panel (ZhikuPanel)"]
    MainInterface --> BacktestPanel["Backtest Panel (PanelBacktest)"]
    MainInterface --> TradePanel["Trading Panel"]
    
    ResearchPanel --> ViewWebsite["View Qbot Website (QbotHomePanel)"]
    ResearchPanel --> AccessReports["Access Research Reports (YanbaoPanel)"]
    ResearchPanel --> RunCode["Run Code in Notebook (NotebookPanel)"]
    
    BacktestPanel --> ConfigStockParams["Configure Stock Parameters (ParaStPanel)"]
    BacktestPanel --> ConfigBtParams["Configure Backtest Parameters (ParaBtPanel)"]
    ConfigStockParams --> LoadMarketData["Load Market Data (LoadData)"]
    ConfigBtParams --> RunBacktest["Run Backtest (StartBacktest)"]
    LoadMarketData --> ViewResults["View Results (BackWebPanel)"]
    RunBacktest --> ViewResults
    
    TradePanel --> SetupAccount["Setup Trading Account"]
    TradePanel --> PlaceOrders["Place Orders"]
    TradePanel --> MonitorPositions["Monitor Positions"]
    
    ViewWebsite --> |"URL"| QbotSite["https://ufund-me.github.io/Qbot"]
    AccessReports --> |"Select"| ReportCombo["combo_yanbao"]
    AccessReports --> |"View"| PDFViewer["page_view"]
    RunCode --> |"Launch"| JupyterServer["Jupyter Server (port 8800)"]
```

This navigation flow shows how different panels support the complete workflow from research to backtesting to trading execution. The interface is designed to guide users through a logical progression of activities:

1. Research and knowledge gathering in the ZhikuPanel
2. Strategy configuration and backtesting in the PanelBacktest
3. Trading execution in the TradePanel

Each panel provides specialized tools and interfaces for its specific purpose, while maintaining a consistent look and feel across the application.

Sources: [main.py:8-13](), [qbot/gui/panels/panel_backtest.py:607-617](), [qbot/gui/panels/panel_zhiku.py:132-134](), [qbot/gui/panels/panel_zhiku.py:38-41](), [qbot/gui/panels/panel_zhiku.py:78-80]()

## Summary

The Qbot User Interface provides a comprehensive environment for quantitative trading research, backtesting, and execution. Built with wxPython, it offers a panel-based architecture with:

1. Research tools for accessing market information and investment reports
2. Backtest configuration and visualization capabilities
3. Web integration for rich content display
4. Event-driven architecture for responsive user interactions

The interface is designed to support the complete workflow of a quantitative trader, from research and strategy development to backtesting and live trading.

For detailed information about using the backtesting interface, see [Backtesting Interface](#3.1).
For more about the research and knowledge base functionality, see [Research & Knowledge Base](#3.2).
For information about the trading interface, see [Trading Interface](#3.3).

---

# Page: Backtesting Interface

# Backtesting Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [env_setup.sh](env_setup.sh)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/file_utils.py](qbot/common/file_utils.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/common/utils.py](qbot/common/utils.py)
- [qbot/gui/global_event.py](qbot/gui/global_event.py)
- [qbot/gui/gui_utils.py](qbot/gui/gui_utils.py)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [qbot/gui/panels/panel_backtest.py](qbot/gui/panels/panel_backtest.py)
- [qbot/gui/panels/panel_zhiku.py](qbot/gui/panels/panel_zhiku.py)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



This page documents the `PanelBacktest` panel: its layout, configurable parameters, strategy selection mechanism, and how backtest results are rendered. This panel is part of the main GUI application described in page [3](). For details on other tabs such as the research knowledge base, see [3.2](). For the strategies themselves that are selectable from this panel, see [4]().

---

## Overview

`PanelBacktest` is the visual backtesting subsystem of the Qbot GUI. It is registered as the "可视化股票/基金回测系统" tab in the main notebook and is the default tab shown on application startup.

The panel is composed of two stacked regions:
1. A parameter notebook (`ParaNoteb`) with two active tabs for configuring market data and backtest engine settings.
2. An embedded `WebPanel` (`BackWebPanel`) that renders HTML backtest results.

**File:** [qbot/gui/panels/panel_backtest.py]()

**Integration point** in `MainFrame`:

[qbot/gui/mainframe.py:141-151]()

```python
self.tabs.AddPage(PanelBacktest(self.tabs), "可视化股票/基金回测系统", True)
...
self.tabs.SetSelection(4)  # Makes backtest the home tab
```

Sources: [qbot/gui/panels/panel_backtest.py:1-93](), [qbot/gui/mainframe.py:115-152]()

---

## Panel Layout

**Panel Layout Diagram**

```mermaid
graph TD
    PB["PanelBacktest (wx.Panel)"]
    PB --> VBox["vbox_sizer_b (wx.BoxSizer VERTICAL)"]
    VBox --> PN["ParaNoteb (wx.Notebook)"]
    VBox --> BWP["BackWebPanel (WebPanel)\nbkt_result.html"]

    PN --> ST["ParaStPanel\n行情参数 tab"]
    PN --> BT["ParaBtPanel\n回测参数 tab"]

    ST --> DPC_S["dpc_start_time\n(wx.adv.DatePickerCtrl)"]
    ST --> DPC_E["dpc_end_time\n(wx.adv.DatePickerCtrl)"]
    ST --> SCI["stock_code_input\n(wx.TextCtrl)"]
    ST --> SPC["stock_period_cbox\n(wx.ComboBox)"]
    ST --> SAC["stock_authority_cbox\n(wx.ComboBox)"]
    ST --> PGC["pick_graph_cbox\n(wx.ComboBox)"]
    ST --> GAC["group_analy_cmbo\n(wx.ComboBox)"]
    ST --> LDB["load_data_but\n(wx.Button)"]

    BT --> SBC["stock_benchmark_cbox\n(wx.ComboBox)"]
    BT --> ICI["init_cash_input\n(wx.TextCtrl)"]
    BT --> ISI["init_stake_input\n(wx.TextCtrl)"]
    BT --> ISLI["init_slippage_input\n(wx.TextCtrl)"]
    BT --> ICOI["init_commission_input\n(wx.TextCtrl)"]
    BT --> ITI["init_tax_input\n(wx.TextCtrl)"]
    BT --> SSC["stock_strategy_cbox\n(wx.ComboBox)"]
    BT --> SBB["start_back_but\n(wx.Button)"]
    BT --> TLB["trade_log_but\n(wx.Button)"]
```

Sources: [qbot/gui/panels/panel_backtest.py:67-93](), [qbot/gui/panels/panel_backtest.py:123-143]()

---

## Internal State

`PanelBacktest.__init__` initializes two dictionaries that accumulate the user's selections as they interact with the UI controls.

### `backtest_opts`

Tracks the high-level backtest scope. Updated by event handlers when controls change.

| Key | Default Value | Source Control |
|---|---|---|
| `start_time` | `"20100101"` (overridden to 1 year ago) | `dpc_start_time` |
| `end_time` | `"20211231"` (overridden to today) | `dpc_end_time` |
| `benchmark` | `"000300.SH"` | `stock_benchmark_cbox` |
| `code` | `"399006.SZ"` | `stock_code_input` |
| `select_strategy` | `"单因子-相对强弱指数RSI"` | `stock_strategy_cbox` |

### `backtest_config`

Tracks the trading simulation parameters.

| Key | Default Value | Source Control |
|---|---|---|
| `limit_threshold` | `0.095` | *(not yet exposed in UI)* |
| `init_cash` | `10000` | `init_cash_input` |
| `deal_price` | `"close"` | *(not yet exposed in UI)* |
| `open_cost` | `0.0005` | *(not yet exposed in UI)* |
| `slippage` | `0.1` | `init_slippage_input` |
| `stake` | `100` | `init_stake_input` |
| `commission` | `0.0005` | `init_commission_input` |
| `stamp_duty` | `0.001` | `init_tax_input` |
| `close_cost` | `0.0015` | *(not yet exposed in UI)* |
| `min_cost` | `5` | *(not yet exposed in UI)* |

Sources: [qbot/gui/panels/panel_backtest.py:35-54]()

---

## Market Data Parameters Tab (行情参数)

Constructed by `add_stock_para_lay` [qbot/gui/panels/panel_backtest.py:145-346]().

### Date Range

Two `wx.adv.DatePickerCtrl` widgets select the backtest period. On initialization, `end_time` is set to today's date and `start_time` to one year prior using `wx.DateTime.Now()`.

```python
date_time_now = wx.DateTime.Now()
self.dpc_end_time.SetValue(date_time_now)
self.dpc_start_time.SetValue(date_time_now.SetYear(date_time_now.year - 1))
```

Date change events call `_on_start_time_changed` and `_on_end_time_changed`, which convert the `wx.DateTime` to a `YYYYMMDD` string using `gui_utils._wxdate2pydate` [qbot/gui/gui_utils.py:13-21]() and store the result in `backtest_opts`.

### Asset Code

`stock_code_input` is a free-text `wx.TextCtrl` accepting any ticker symbol (stocks, futures, BTC). Default value is `"399006.SZ"` (ChiNext Index). Changes are captured by `_on_combobox_code_changed`.

### Candlestick Period (`stock_period_cbox`)

| Option | Value |
|---|---|
| 30分钟 | 30-minute bars |
| 60分钟 | 60-minute bars |
| 日线 | Daily bars (default, index 2) |
| 周线 | Weekly bars |

### Adjustment Method (`stock_authority_cbox`)

| Option | Meaning |
|---|---|
| 前复权 | Forward-adjusted prices |
| 后复权 | Backward-adjusted prices |
| 不复权 | Unadjusted prices (default, index 2) |

### Multi-Chart Display (`pick_graph_cbox`)

Dropdown with options for different chart types (MPL/WEB variants for chart sets A-D). Default is `"未开启"` (disabled).

### Portfolio Analysis (`group_analy_cmbo`)

Reserved dropdown for future portfolio-level analytics (return/volatility analysis, overlay analysis, financial scoring). Currently placeholder.

### Load Data Button (`load_data_but`)

Clicking `load_data_but` calls `LoadData`, which displays a `MessageDialog` indicating this feature requires a paid account activation.

Sources: [qbot/gui/panels/panel_backtest.py:145-346](), [qbot/gui/panels/panel_backtest.py:613-617]()

---

## Backtest Parameters Tab (回测参数)

Constructed by `add_backt_para_lay` [qbot/gui/panels/panel_backtest.py:348-539]().

### Benchmark (`stock_benchmark_cbox`)

| Label | Code Extracted |
|---|---|
| 沪深300指数(000300.SH) | `000300.SH` (default) |
| 标普500指数(SPX) | `SPX` |
| 恒生指数(HSI) | `HSI` |

The `extract_content` utility from [qbot/common/file_utils.py:6-9]() parses the parenthesized ticker code out of the display label, then stores it in `backtest_opts["benchmark"]`.

### Cost and Sizing Parameters

| Field | Widget | Default |
|---|---|---|
| 初始资金 (Initial Cash) | `init_cash_input` | `10000` |
| 交易规模 (Stake per trade) | `init_stake_input` | `100` |
| 滑点 (Slippage) | `init_slippage_input` | `0.1` |
| 手续费 (Commission) | `init_commission_input` | `0.0005` |
| 印花税 (Stamp Duty) | `init_tax_input` | `0.001` |

### Strategy Selection (`stock_strategy_cbox`)

Populated from `strategy_choices` in [qbot/common/macros.py:1-29](). The list is structured as a single nested list (note: `list(strategy_choices)[0]` is passed to the ComboBox).

The full strategy list is:

| Category | Strategy |
|---|---|
| 单因子 | 相对强弱指数RSI |
| 单因子 | 随机相对强弱指数StochRSI *(reserved)* |
| 单因子 | RSRS择时 *(reserved)* |
| 单因子 | 移动均线+KDJ *(reserved)* |
| 单因子 | MACD和ADX指标 *(reserved)* |
| 单因子 | 布林线均值回归 *(reserved)* |
| 单因子 | 阿隆指标 *(reserved)* |
| 单因子 | 简单移动均线 *(reserved)* |
| 单因子 | 情绪指标ARBR *(reserved)* |
| 单因子 | 市场低估值策略 *(reserved)* |
| 机器学习 | 麻雀优化算法SSA *(reserved)* |
| 机器学习 | 支持向量机SVM |
| 机器学习 | LSTM时序预测 *(reserved)* |
| 机器学习 | LGBM模型价格预测 |
| 机器学习 | 随机森林模型价格预测 *(reserved)* |
| 机器学习 | 线性回归价格预测 *(reserved)* |
| 强化学习 | RL模型价格预测 *(reserved)* |
| 强化学习 | Q-Learning预测 *(reserved)* |
| 传统策略 | 海龟策略 *(reserved)* |
| 传统策略 | 网格策略 *(reserved)* |
| 组合优化 | 配对交易 *(reserved)* |
| 组合优化 | Kurtosis Portfolio *(reserved)* |
| 多因子 | ROC(20)动量信号周频Top1 |
| 多因子 | 小市值 *(reserved)* |
| 多因子 | alphalens多因子交易 *(reserved)* |

Strategies marked "reserved" appear in the dropdown but are not yet wired to execution backends in the current open-source release.

### Start Backtest Button (`start_back_but`)

Calls `StartBacktest` [qbot/gui/panels/panel_backtest.py:607-611](), which currently displays a `MessageDialog` noting that online backtesting is a paid feature.

### Trade Log Button (`trade_log_but`)

`_ev_trade_log` [qbot/gui/panels/panel_backtest.py:604-605]() is currently a no-op (`pass`).

Sources: [qbot/gui/panels/panel_backtest.py:348-539](), [qbot/gui/panels/panel_backtest.py:604-617](), [qbot/common/macros.py:1-29]()

---

## Results Display (BackWebPanel)

`BackWebPanel` is a `WebPanel` instance embedded below the parameter notebook. On initialization, it loads a static HTML file:

```python
self.BackWebPanel.show_file(DATA_DIR_BKT_RESULT.joinpath("bkt_result.html"))
```

`DATA_DIR_BKT_RESULT` is resolved from [qbot/gui/config.py]() and points to the backtest results directory. The corresponding path constant is `BKT_RESULT_DIR` defined in [qbot/common/config.py:40]().

`WebPanel` embeds a browser widget (via `wx.html2`) capable of rendering full HTML/CSS/JS reports, such as those produced by the `quantstats` library.

Sources: [qbot/gui/panels/panel_backtest.py:67-68](), [qbot/gui/panels/panel_backtest.py:482-482](), [qbot/common/config.py:39-42]()

---

## Event Handler Map

**Control → Event → Handler diagram**

```mermaid
flowchart LR
    dpc_start_time["dpc_start_time\n(DatePickerCtrl)"] -->|"EVT_DATE_CHANGED"| H1["_on_start_time_changed\n→ backtest_opts[start_time]"]
    dpc_end_time["dpc_end_time\n(DatePickerCtrl)"] -->|"EVT_DATE_CHANGED"| H2["_on_end_time_changed\n→ backtest_opts[end_time]"]
    stock_code_input["stock_code_input\n(TextCtrl)"] -->|"EVT_TEXT"| H3["_on_combobox_code_changed\n→ backtest_opts[code]"]
    stock_code_input -->|"EVT_TEXT_ENTER"| H4["_ev_enter_stcode\n→ backtest_opts[code]"]
    load_data_but["load_data_but\n(Button)"] -->|"EVT_BUTTON"| H5["LoadData\n→ MessageDialog"]
    start_back_but["start_back_but\n(Button)"] -->|"EVT_BUTTON"| H6["StartBacktest\n→ MessageDialog"]
```

Sources: [qbot/gui/panels/panel_backtest.py:183-211](), [qbot/gui/panels/panel_backtest.py:295-295](), [qbot/gui/panels/panel_backtest.py:476-476](), [qbot/gui/panels/panel_backtest.py:549-617]()

---

## Data Flow Summary

**Data flow from UI controls to backtest execution**

```mermaid
flowchart TD
    subgraph "行情参数 Tab"
        A["dpc_start_time / dpc_end_time"]
        B["stock_code_input"]
        C["stock_period_cbox"]
        D["stock_authority_cbox"]
    end

    subgraph "回测参数 Tab"
        E["stock_benchmark_cbox"]
        F["init_cash_input"]
        G["init_commission_input / init_slippage_input / init_tax_input / init_stake_input"]
        H["stock_strategy_cbox\n← strategy_choices (macros.py)"]
    end

    subgraph "PanelBacktest State"
        BO["backtest_opts dict\nstart_time, end_time,\nbenchmark, code, select_strategy"]
        BC["backtest_config dict\ninit_cash, commission,\nslippage, stake, stamp_duty"]
    end

    A --> BO
    B --> BO
    E --> BO
    H --> BO
    F --> BC
    G --> BC

    BO --> SBB["start_back_but\n→ StartBacktest()"]
    BC --> SBB
    SBB --> BWP["BackWebPanel\n(WebPanel)\nbkt_result.html"]
```

Sources: [qbot/gui/panels/panel_backtest.py:35-54](), [qbot/gui/panels/panel_backtest.py:607-617]()

---

## Key Dependencies

| Symbol | File | Role |
|---|---|---|
| `PanelBacktest` | `qbot/gui/panels/panel_backtest.py` | Top-level panel class |
| `WebPanel` | `qbot/gui/widgets/widget_web.py` | Embedded browser for HTML results |
| `strategy_choices` | `qbot/common/macros.py` | Tuple of strategy name lists |
| `DATA_DIR_BKT_RESULT` | `qbot/gui/config.py` | Path to `bkt_result.html` |
| `extract_content` | `qbot/common/file_utils.py` | Parses ticker from display label |
| `_wxdate2pydate` | `qbot/gui/gui_utils.py` | Converts `wx.DateTime` → Python `date` |
| `MessageDialog` | `qbot/gui/elements/def_dialog.py` | Modal info/warning dialog |

Sources: [qbot/gui/panels/panel_backtest.py:15-23]()

---

# Page: Research & Knowledge Base

# Research & Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_coverpage.md](docs/_coverpage.md)
- [docs/_navbar.md](docs/_navbar.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/index.html](docs/index.html)
- [qbot/common/file_utils.py](qbot/common/file_utils.py)
- [qbot/common/utils.py](qbot/common/utils.py)
- [qbot/gui/global_event.py](qbot/gui/global_event.py)
- [qbot/gui/gui_utils.py](qbot/gui/gui_utils.py)
- [qbot/gui/panels/panel_backtest.py](qbot/gui/panels/panel_backtest.py)
- [qbot/gui/panels/panel_zhiku.py](qbot/gui/panels/panel_zhiku.py)
- [scripts/gofmt.sh](scripts/gofmt.sh)

</details>



## Purpose and Overview

The Research & Knowledge Base (implemented as the `ZhikuPanel` class in the codebase) provides access to essential research resources, documentation, and interactive tools to support trading strategy development and financial market research within the Qbot platform. This component serves as the centralized research hub for users to access reference materials, investment reports, and run code interactively.

This page explains the implementation of the Research & Knowledge Base panel and its subcomponents. For information about the trading interface, see page 3.3, and for backtesting capabilities, see page 3.1.

Sources: [qbot/gui/panels/panel_zhiku.py:148-162]()

## Panel Structure

The Research & Knowledge Base is implemented as a tabbed interface with three main components:

1. **Qbot Official Website** (`QbotHomePanel`) - Documentation and platform information
2. **Securities Investment Research Reports** (`YanbaoPanel`) - Library of financial research
3. **Online Code Notebook** (`NotebookPanel`) - Interactive Jupyter notebook environment

### Panel Architecture Diagram

*`ZhikuPanel` class hierarchy and child widgets*

```mermaid
graph TD
    ZhikuPanel["ZhikuPanel\n(panel_zhiku.py)"] --> tabs["self.tabs\n(wx.Notebook)"]
    tabs --> QbotHomePanel["QbotHomePanel\ntab: Qbot 官方网站"]
    tabs --> YanbaoPanel["YanbaoPanel\ntab: 证券投资研报"]
    tabs --> NotebookPanel["NotebookPanel\ntab: 在线代码运行notebook"]

    QbotHomePanel --> homepage["homepage\n(WebPanel)\nshow_url: ufund-me.github.io/Qbot"]

    YanbaoPanel --> combo_yanbao["self.combo_yanbao\n(wx.ComboBox)\nlist_files_in_directory(RESEARCH_REPORTS)"]
    YanbaoPanel --> page_view["self.page_view\n(WebPanel)"]
    YanbaoPanel --> httpserver["python -m http.server\nport 9080\nserving RESEARCH_REPORTS dir"]

    NotebookPanel --> start_btn["start_btn\n(wx.Button)\nlabel: 运行在线Notebook"]
    NotebookPanel --> notebook_page["self.notebook_page\n(WebPanel)\nshow_url: localhost:8800/tree"]
    NotebookPanel --> jupyter["jupyter notebook\n--port 8800\n./docs/notebook"]
```

Sources: [qbot/gui/panels/panel_zhiku.py:148-162](), [qbot/gui/panels/panel_zhiku.py:56-101](), [qbot/gui/panels/panel_zhiku.py:107-138]()

## Qbot Official Website Panel

The Qbot Official Website panel (`QbotHomePanel`) provides direct access to the Qbot documentation website, offering reference materials, guides, and platform information.

### Features:

- Embedded browser showing Qbot's official documentation
- Access to installation guides, strategy documentation, and API references
- Direct integration with the Qbot platform

### Implementation

`QbotHomePanel.init_ui` creates a `WebPanel` instance and calls `homepage.show_url("https://ufund-me.github.io/Qbot")` immediately on panel construction. No user interaction is required to load the page.

Sources: [qbot/gui/panels/panel_zhiku.py:15-41]()

## Securities Investment Research Report Panel

The Securities Investment Research Report panel (`YanbaoPanel`) provides access to a collection of financial research reports in PDF format. These reports include market analyses, strategy evaluations, and financial research that can inform trading decisions.

### Features:

- Dropdown menu (`combo_yanbao`) for selecting from available research reports
- Embedded PDF viewer (`page_view`) for reading reports
- Local HTTP server for hosting report files (port 9080)

### Report Selection and Viewing Flow

*Initialization and user interaction sequence for `YanbaoPanel`*

```mermaid
sequenceDiagram
    participant User
    participant YanbaoPanel
    participant combo_yanbao as "self.combo_yanbao (wx.ComboBox)"
    participant page_view as "self.page_view (WebPanel)"
    participant httpserver as "python -m http.server :9080"
    participant fs as "RESEARCH_REPORTS dir"

    YanbaoPanel->>YanbaoPanel: init_reports_httpserver()
    YanbaoPanel->>YanbaoPanel: check_port_in_use(9080)
    YanbaoPanel->>httpserver: os.popen(http.server --directory RESEARCH_REPORTS 9080)
    YanbaoPanel->>fs: list_files_in_directory(RESEARCH_REPORTS, [.pdf])
    fs->>combo_yanbao: SetItems(yanbao_files)

    User->>combo_yanbao: Select report
    combo_yanbao->>YanbaoPanel: on_combobox_yanbao_changed(event)
    YanbaoPanel->>page_view: show_url(reports_url + file_name + .pdf)
    page_view->>httpserver: HTTP GET
    httpserver->>fs: read PDF
    fs->>page_view: serve file
```

### Implementation Details

| Aspect | Detail |
|---|---|
| HTTP server startup | `init_reports_httpserver()` calls `check_port_in_use(9080)` before starting |
| Server command | `os.popen(f"python -m http.server --directory {RESEARCH_REPORTS} 9080")` |
| Server URL | `self.reports_url = "http://localhost:9080/"` |
| Report enumeration | `list_files_in_directory(RESEARCH_REPORTS, [".pdf"])` from `qbot.common.file_utils` |
| Default report | `【华泰金工】多因子10：因子合成方法实证分析20190104` |
| URL construction | `reports_url + yanbao_file + ".pdf"` |
| Fallback URL | Remote HTSC PDF if no local file is selected |

`check_port_in_use` (in `qbot/common/utils.py`) opens a TCP socket to `127.0.0.1:9080` with a 1-second timeout. If connection succeeds, the port is already in use and no new server is started.

Sources: [qbot/gui/panels/panel_zhiku.py:44-104](), [qbot/common/file_utils.py:25-31](), [qbot/common/utils.py:44-55]()

## Online Notebook Panel

The Online Notebook panel (`NotebookPanel`) provides an integrated Jupyter notebook environment for interactive code execution, data analysis, and strategy development directly within the Qbot platform.

### Features:

- Button to start a Jupyter notebook server
- Embedded browser for interacting with the notebook interface
- Access to Python environment with data analysis and trading libraries

### Usage:

1. Click "Run Online Notebook" to start the Jupyter server
2. Use the embedded browser to create, edit, and run notebooks
3. Develop and test trading strategies interactively
4. Analyze market data and visualize results

### Implementation Details

| Aspect | Detail |
|---|---|
| Notebook URL | `self.local_notebook_url = "http://localhost:8800/tree"` |
| Button label | `"运行在线Notebook"` |
| Button handler | `start_notebook(event)` calls `self.notebook_page.show_url(self.local_notebook_url)` |
| Server launch | `start_online_notebook()` runs `jupyter notebook --no-browser --port 8800 ./docs/notebook` |
| Default state | `self.iSNotebookActive = False`; the WebPanel is blank until the button is clicked |

Note: `start_notebook` only navigates the embedded `WebPanel` to the local URL. It does **not** automatically start the Jupyter process. The `start_online_notebook` method (which launches the process) must be called separately or the user must start Jupyter manually before clicking the button.

Sources: [qbot/gui/panels/panel_zhiku.py:107-146]()

## Data Flow and Integration

The Research & Knowledge Base integrates with other Qbot components through shared data and common interfaces. The research materials and analysis tools inform the development of trading strategies that can be tested in the Backtesting Interface and deployed through the Trading Interface.

### Integration with Qbot Workflow

```mermaid
graph LR
    A["ZhikuPanel<br>(Research & Knowledge Base)"] --> B["Market Research<br>(YanbaoPanel)"]
    A --> C["Strategy Development<br>(NotebookPanel)"]
    A --> D["Code Testing<br>(NotebookPanel)"]
    
    B --> E["PanelBacktest<br>(Backtesting Interface)"]
    C --> E
    D --> E
    
    E --> F["Strategy Refinement"]
    F --> E
    
    F --> G["Trading Interface"]
    
    subgraph "Research Process"
        A
        B
        C
        D
    end
    
    subgraph "Validation Process"
        E
        F
    end
    
    subgraph "Execution Process"
        G
    end
```

### Component Relationship Diagram

```mermaid
graph TD
    A["ZhikuPanel"] --> B["Research Reports<br>(YanbaoPanel)"]
    A --> C["Interactive Code<br>(NotebookPanel)"]
    A --> D["Documentation<br>(QbotHomePanel)"]
    
    B --> E["Strategy Ideas"]
    C --> F["Strategy Implementation"]
    D --> G["Platform Knowledge"]
    
    E --> H["PanelBacktest"]
    F --> H
    G --> H
    
    H --> I["Backtest Results<br>(HTML Reports)"]
    I --> J["Strategy Deployment"]
    
    classDef codeEntity fill:white,stroke:black
    class A,B,C,D,H codeEntity
```

Sources: [qbot/gui/panels/panel_zhiku.py:148-162](), [qbot/gui/panels/panel_backtest.py:31-67]()

## Directory Structure

The Research & Knowledge Base relies on specific directories for storing and accessing research materials:

| Directory | Purpose | Content |
|-----------|---------|---------|
| `RESEARCH_REPORTS` | Research report storage | PDF files of financial analyses and reports |
| `./docs/notebook` | Jupyter notebook files | Interactive code examples and analysis templates |
| `DATA_DIR_BKT_RESULT` | Backtesting results | HTML files of strategy performance results |

Sources: [qbot/gui/panels/panel_zhiku.py:70-72](), [qbot/gui/panels/panel_zhiku.py:137](), [qbot/gui/panels/panel_backtest.py:482]()


## Technical Implementation

### Key Dependencies

| Component | Role |
|---|---|
| `wx.Panel` | Base class for `ZhikuPanel`, `QbotHomePanel`, `YanbaoPanel`, `NotebookPanel` |
| `wx.Notebook` | Tab container inside `ZhikuPanel` (`self.tabs`) |
| `WebPanel` (`qbot.gui.widgets.widget_web`) | Embedded browser used in all three sub-panels |
| `wx.ComboBox` | Report selector (`self.combo_yanbao`) in `YanbaoPanel` |
| `wx.Button` | Notebook launcher (`start_btn`) in `NotebookPanel` |
| `python -m http.server` | Serves PDF files from `RESEARCH_REPORTS` on port 9080 |
| `jupyter notebook` | Runs interactive notebooks from `./docs/notebook` on port 8800 |
| `check_port_in_use` (`qbot.common.utils`) | Guards against double-starting the HTTP server |
| `list_files_in_directory` (`qbot.common.file_utils`) | Enumerates PDF files for `combo_yanbao` |
| `RESEARCH_REPORTS` (`qbot.common.config`) | Path constant for the research report directory |

### Technical Architecture

*Class and module relationships in `panel_zhiku.py`*

```mermaid
graph TD
    ZhikuPanel["ZhikuPanel\n(wx.Panel)"] --> tabs["self.tabs\n(wx.Notebook)"]

    tabs --> QbotHomePanel["QbotHomePanel\n(wx.Panel)"]
    tabs --> YanbaoPanel["YanbaoPanel\n(wx.Panel)"]
    tabs --> NotebookPanel["NotebookPanel\n(wx.Panel)"]

    QbotHomePanel --> homepage["homepage\n(WebPanel)\nshow_url()"]

    YanbaoPanel --> combo_yanbao["self.combo_yanbao\n(wx.ComboBox)"]
    YanbaoPanel --> page_view["self.page_view\n(WebPanel)\nshow_url()"]
    YanbaoPanel --> httpserver["http.server\nport 9080"]
    httpserver --> RESEARCH_REPORTS["RESEARCH_REPORTS\n(qbot.common.config)"]
    combo_yanbao --> list_files["list_files_in_directory()\n(qbot.common.file_utils)"]
    list_files --> RESEARCH_REPORTS

    NotebookPanel --> start_btn["start_btn\n(wx.Button)"]
    NotebookPanel --> notebook_page["self.notebook_page\n(WebPanel)\nshow_url()"]
    NotebookPanel --> jupyter["jupyter notebook\nport 8800"]
    jupyter --> docsnotebook["./docs/notebook"]

    start_btn --> start_notebook["start_notebook()\nhandler"]
    start_notebook --> notebook_page
```

### `WebPanel` Usage

`WebPanel` (from `qbot.gui.widgets.widget_web`) is the shared embedded browser widget used in all three sub-panels. Its `show_url(url)` method is called to navigate to a URL:

| Sub-panel | Instance name | URL loaded |
|---|---|---|
| `QbotHomePanel` | `homepage` | `https://ufund-me.github.io/Qbot` |
| `YanbaoPanel` | `self.page_view` | `http://localhost:9080/<filename>.pdf` |
| `NotebookPanel` | `self.notebook_page` | `http://localhost:8800/tree` |

Sources: [qbot/gui/panels/panel_zhiku.py:38-41](), [qbot/gui/panels/panel_zhiku.py:78-86](), [qbot/gui/panels/panel_zhiku.py:125-134](), [qbot/common/file_utils.py:25-31](), [qbot/common/utils.py:44-55]()

## Conclusion

The Research & Knowledge Base (Zhiku) panel serves as the central research hub in the Qbot platform, providing access to documentation, financial research reports, and interactive code development tools. This integrated approach allows users to seamlessly move from research to strategy development to backtesting within the Qbot environment.

By leveraging these research tools, users can develop informed trading strategies based on established financial research, test them interactively, and refine them through backtesting before deployment in live trading environments.

---

# Page: Trading Interface

# Trading Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/auto-trade.yml](.github/workflows/auto-trade.yml)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [env_setup.sh](env_setup.sh)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [pytrader/.gitignore](pytrader/.gitignore)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)
- [web/css/style.css](web/css/style.css)
- [web/js/handle.js](web/js/handle.js)
- [web/src/static/logo.ico](web/src/static/logo.ico)

</details>



The Trading Interface in Qbot provides the functionality for executing live and semi-automated trading operations. This page documents the structure and functionality of the trading interface, focusing on how users can interact with various market interfaces to execute trades across different asset classes.

For information about backtesting strategies instead of live trading, see [Backtesting Interface](#3.1).

## Architecture Overview

The Trading Interface is a core component of Qbot's system, providing the necessary tools to execute trading strategies in real markets. It integrates with the `MainEngine` class to handle order management and trade execution.

```mermaid
flowchart TD
    subgraph "User Interface"
        A["TradePanel"]
        B["Configuration Settings"]
    end

    subgraph "Trading Engine"
        C["MainEngine"]
        D["Context"]
        E["EventEngine"]
        F["QuotationEngine"]
    end

    subgraph "Market Interfaces"
        G["Stocks APIs"]
        H["Futures APIs"] 
        I["Crypto APIs"]
        J["ClockEngine"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    D --> H
    D --> I
    F --> J
```

Sources: [pytrader/easyquant/main_engine.py:36-276](), [pytrader/test_trader.py:6-30]()

## Trading Engine Components

The Trading Interface is powered by several key components that work together to enable trading functionality:

```mermaid
flowchart TD
    A["MainEngine"] --> B["Context"]
    A --> C["EventEngine"]
    A --> D["ClockEngine"]
    A --> E["QuotationEngine"]
    A --> F["Strategies"]

    B --> B1["balance()"]
    B --> B2["position()"]
    B --> B3["entrust()"]
    B --> B4["current_deal()"]
    B --> B5["buy()"]
    B --> B6["sell()"]

    C --> C1["register()"]
    C --> C2["unregister()"]
    C --> C3["start()"]
    C --> C4["stop()"]

    D --> D1["is_trade_date()"]
    D --> D2["is_tradetime()"]
    D --> D3["is_pause()"]
    D --> D4["is_closing()"]

    E --> E1["get_bars()"]
    E --> E2["fetch_minute_bars()"]
    
    F --> F1["strategy_listen_event()"]
    F --> F2["load_strategy()"]
    F --> F3["get_strategy()"]
```

Sources: [pytrader/easyquant/main_engine.py:36-276](), [pytrader/easyquant/context.py:11-173](), [pytrader/easyquant/easydealutils/time.py:21-109]()

## MainEngine and Context Integration

The Trading Interface communicates with the `MainEngine` class, which serves as the core component for executing trades. The engine provides a `Context` object that encapsulates trading functionality.

### MainEngine Class

The `MainEngine` class is responsible for initializing and coordinating all trading components:

```python
def __init__(self, broker=None, need_data=None, bar_type="5m", quotation="default", 
             log_handler=DefaultLogHandler(), tzinfo=None):
```

Key responsibilities:
- Initializing the trading account with broker credentials
- Setting up the event engine for event-driven architecture
- Managing the clock engine for time-based events
- Handling the quotation engine for market data
- Loading and managing trading strategies

Sources: [pytrader/easyquant/main_engine.py:39-64]()

### Context Object

The `Context` object is the central component that manages trading operations and provides methods for market interaction:

| Method/Property | Description |
|-----------------|-------------|
| `balance` | Retrieves account balance information |
| `position` | Gets current positions |
| `entrust` | Gets the list of current day's orders |
| `current_deal` | Retrieves the list of completed trades for the current day |
| `buy()` | Executes buy orders |
| `sell()` | Executes sell orders |
| `fetch_bars()` | Retrieves price bars for technical analysis |
| `fetch_minute_bars()` | Gets minute-level price data |
| `calculate_minute_rsi()` | Calculates RSI technical indicator |
| `is_trade_date()` | Checks if a date is a trading day |

Sources: [pytrader/easyquant/context.py:11-173]()

## Trade Execution Flow

The following diagram illustrates the flow of a trade from user input to market execution:

```mermaid
sequenceDiagram
    participant User
    participant MainEngine
    participant Context
    participant EventEngine
    participant QuotationEngine
    participant Broker

    User->>MainEngine: Initialize with broker info
    MainEngine->>Context: Create context with user and quotation
    MainEngine->>EventEngine: Start event engine
    MainEngine->>QuotationEngine: Start quotation engine
    User->>Context: Call buy() or sell()
    Context->>Broker: Transmit order to broker
    Broker-->>Context: Return order status
    Context-->>User: Return execution result
    QuotationEngine-->>EventEngine: Emit market data events
    EventEngine-->>MainEngine: Trigger strategy events
```

Sources: [pytrader/easyquant/main_engine.py:112-121](), [pytrader/easyquant/context.py:143-173]()

## Setting Up Trading Accounts

To use the Trading Interface, you need to configure your broker account settings. The implementation in Qbot uses the `MainEngine` class to initialize the trading environment:

```python
# Example from pytrader/test_trader.py
broker = "eastmoney"  # Broker identifier
need_data = "account.json"  # Path to account configuration file
log_handler = DefaultLogHandler(name="测试", log_type="file", filepath="logs.log")

# Initialize the main engine
m = easyquant.MainEngine(
    broker,
    need_data,
    quotation="online",  # Use online data source
    bar_type="1m",       # 1-minute K-line bars
    log_handler=log_handler,
)

# Enable dynamic strategy reloading
m.is_watch_strategy = True  

# Load trading strategies
m.load_strategy()

# Start the trading engine
m.start()
```

The account configuration file (`account.json`) should contain the broker credentials in the format expected by the broker's API.

Sources: [pytrader/test_trader.py:6-30](), [pytrader/easyquant/main_engine.py:39-64]()

## Trading Time Management

The Qbot system includes utilities in the `time.py` module to manage trading operations based on market hours:

| Function | Description |
|----------|-------------|
| `is_trade_date(now_time)` | Checks if the given date is a trading day |
| `is_weekend(now_time)` | Checks if the given date falls on a weekend |
| `is_tradetime(now_time)` | Determines if markets are currently open for trading |
| `is_pause(now_time)` | Checks if the market is in a mid-day break |
| `is_continue(now_time)` | Checks if the market is about to continue after a break |
| `is_closing(now_time, start)` | Detects if the market is approaching closing time |
| `get_next_trade_date(now_time)` | Returns the next available trading date |
| `get_all_trade_days()` | Returns a list of all trading days |

The module defines market hours constants:

```python
OPEN_TIME = (
    (datetime.time(9, 15, 0), datetime.time(11, 30, 0)),
    (datetime.time(13, 0, 0), datetime.time(15, 0, 0)),
)

PAUSE_TIME = ((datetime.time(11, 30, 0), datetime.time(12, 59, 30)),)

CONTINUE_TIME = ((datetime.time(12, 59, 30), datetime.time(13, 0, 0)),)

CLOSE_TIME = (datetime.time(15, 0, 0),)
```

These functions help ensure that trading operations occur only during appropriate market hours.

Sources: [pytrader/easyquant/easydealutils/time.py:21-109]()

## Market Data and Analysis

The `Context` class provides methods for retrieving and analyzing market data:

```mermaid
flowchart TD
    A["Context.fetch_bars()"] --> B["Context.fetch_minute_bars()"]
    B --> C["Technical Analysis"]
    C --> D["Trading Signals"]
    D --> E["Context.buy()/sell()"]
    
    C --> C1["Context.calculate_minute_rsi()"]
    C --> C2["Context.calculate_minute_cci()"]
    C --> C3["Context.calculate_rsi()"]
    C --> C4["Context.calculate_cci()"]
    
    D --> D1["Strategy.run()"]
    D --> D2["Strategy.clock()"]
    
    E --> E1["User.buy()"]
    E --> E2["User.sell()"]
```

The `fetch_bars()` method retrieves historical price data with configurable parameters:

```python
def fetch_bars(self, stock_code: str, max_num=120, unit="1d", 
               fields=["date", "open", "high", "low", "close"], end_dt=None):
    """
    Gets K-line data
    :param stock_code: Stock code
    :param max_num: Maximum number of bars
    :param unit: Time unit ('1m', '5m', '15m', '30m', '60m', '120m', '1d', '1w', '1M')
    :param fields: Data fields to retrieve
    :param end_dt: End datetime
    :return: Bar data
    """
```

Sources: [pytrader/easyquant/context.py:36-72](), [pytrader/easyquant/context.py:107-124]()

## Executing Trades

The `Context` class provides two primary methods for executing trades:

### Buy Operation

```python
def buy(self, security, price=0, amount=0, volume=0, entrust_prop=0):
    """Buy stocks
    :param security: Stock code
    :param price: Purchase price (0 for market orders)
    :param amount: Number of shares to buy
    :param volume: Total value to invest (alternative to amount)
    :param entrust_prop: Order properties
    """
    return self.user.buy(
        security,
        price=price,
        amount=amount,
        volume=volume,
        entrust_prop=entrust_prop,
    )
```

### Sell Operation

```python
def sell(self, security, price=0, amount=0, volume=0, entrust_prop=0):
    """Sell stocks
    :param security: Stock code
    :param price: Selling price (0 for market orders)
    :param amount: Number of shares to sell
    :param volume: Total value to divest (alternative to amount)
    :param entrust_prop: Order properties
    """
    return self.user.sell(
        security,
        price=price,
        amount=amount,
        volume=volume,
        entrust_prop=entrust_prop,
    )
```

These methods delegate to the underlying broker API (`self.user`) which handles the actual order submission.

Sources: [pytrader/easyquant/context.py:143-173]()

## Strategy Management

The `MainEngine` class provides methods for loading and managing trading strategies:

```python
def load_strategy(self, names=None):
    """Dynamically load strategies
    :param names: List of strategy names to load (by name attribute)
    """
```

```python
def strategy_listen_event(self, strategy, _type="listen"):
    """Register or unregister strategy event listeners
    :param strategy: Strategy instance
    :param _type: "listen" or "unlisten"
    """
```

```python
def get_strategy(self, name):
    """Get a strategy by name
    :param name: Strategy name
    :return: Strategy instance or None
    """
```

The engine can be configured to automatically reload strategies when their source files change:

```python
m.is_watch_strategy = True  # Enable dynamic strategy reloading
```

Sources: [pytrader/easyquant/main_engine.py:175-222](), [pytrader/test_trader.py:28]()

## Event-Driven Architecture

The trading system uses an event-driven architecture to handle market events and strategy execution:

```mermaid
sequenceDiagram
    participant MainEngine
    participant EventEngine
    participant Strategy
    participant QuotationEngine
    participant ClockEngine

    MainEngine->>EventEngine: start()
    MainEngine->>QuotationEngine: start()
    MainEngine->>ClockEngine: start()
    MainEngine->>Strategy: strategy_listen_event()
    
    QuotationEngine-->>EventEngine: Emit market data event
    EventEngine-->>Strategy: run()
    
    ClockEngine-->>EventEngine: Emit clock event
    EventEngine-->>Strategy: clock()
    
    Strategy-->>MainEngine: buy()/sell()
```

The `EventEngine` registers strategies to listen for specific events:

```python
func = {
    "listen": self.event_engine.register,
    "unlisten": self.event_engine.unregister,
}.get(_type)

# Register for quotation events
func(self.quotation_engine.EventType, strategy.run)

# Register for clock events
func(ClockEngine.EventType, strategy.clock)
```

This architecture allows strategies to react to market data and time-based events.

Sources: [pytrader/easyquant/main_engine.py:175-191](), [pytrader/easyquant/main_engine.py:112-121]()

## Shutdown Process

The `MainEngine` implements a comprehensive shutdown process to ensure clean termination of all components:

```python
def _shutdown(self, sig, frame):
    """
    Process handling before closing
    """
    self.log.debug("Starting process shutdown...")
    
    # Pre-shutdown triggers
    for st in self.before_shutdown:
        st()

    # Engine's own shutdown
    for st in self.main_shutdown:
        st()

    # Wait for all threads to close
    c = threading.active_count()
    while threading.active_count() != c:
        time.sleep(2)

    # Call strategy shutdown
    self.log.debug("Starting strategy shutdown...")
    for s in self.strategy_list:
        s.shutdown()

    # Post-shutdown triggers
    for st in self.after_shutdown:
        st()

    # Exit
    time.sleep(0.1)
    sys.exit(1)
```

The engine registers signal handlers for various termination signals:

```python
self.shutdown_signals = [
    signal.SIGINT,   # Keyboard signal
    signal.SIGTERM,  # kill command
]
if sys.platform != "win32":
    self.shutdown_signals.extend([signal.SIGHUP, signal.SIGQUIT])

for s in self.shutdown_signals:
    signal.signal(s, self._shutdown)
```

Sources: [pytrader/easyquant/main_engine.py:246-276](), [pytrader/easyquant/main_engine.py:96-108]()

## Configuration Options

The Trading Interface can be configured with various options:

| Option | Description |
|--------|-------------|
| `broker` | Broker/exchange to use for trading |
| `need_data` | Path to account configuration file |
| `quotation` | Data source for market quotes ("online" for live data) |
| `bar_type` | Timeframe for price bars (e.g., "1m" for 1-minute bars) |
| `log_handler` | Logger configuration for trade logging |
| `is_watch_strategy` | Whether to automatically reload strategies when they change |

Sources: [pytrader/test_trader.py:6-30](), [tests/test_trade.py:10-37]()

---

# Page: Trading Strategies

# Trading Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/_navbar.md](docs/_navbar.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [qbot/asserts/statics/sounds/alert-bells.wav](qbot/asserts/statics/sounds/alert-bells.wav)
- [qbot/asserts/statics/sounds/bell.wav](qbot/asserts/statics/sounds/bell.wav)
- [qbot/common/config.py](qbot/common/config.py)
- [qbot/common/logging/logger.py](qbot/common/logging/logger.py)
- [qbot/common/logging/utils.py](qbot/common/logging/utils.py)
- [qbot/common/macros.py](qbot/common/macros.py)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [qbot/gui/mainframe.py](qbot/gui/mainframe.py)
- [requirements.txt](requirements.txt)

</details>



This page provides a top-level overview of all trading strategy categories supported by Qbot, describes how strategies are organized in the codebase, and enumerates the available strategies by type. It covers the strategy taxonomy as reflected in the GUI's `strategy_choices` list and the documentation sidebar.

For details on implementing a custom strategy using `StrategyTemplate`, see [Strategy Development Guide](#4.4). For how strategies are executed by the trading engine at runtime, see [Trading Engines & Brokers](#5.2). For the backtesting UI where strategies are selected and run, see [Backtesting Interface](#3.1).

---

## Strategy Layer Overview

Strategies in Qbot sit between the **Data Layer** (market feeds, HDF5 files) and the **Trading Engine** (`MainEngine` / backtrader `cerebro`). Two parallel execution paths exist:

- **Backtrader path**: strategies in `qbot/strategy/` subclass backtrader's `Strategy` base class and are run via `cerebro` in the `PanelBacktest` GUI panel.
- **Easyquant path**: strategies in `pytrader/strategies/` subclass `StrategyTemplate` and are loaded dynamically by `MainEngine.load_strategy()` for live/simulated trading.

**Diagram: Strategy Execution Paths**

```mermaid
graph TD
    GUI["PanelBacktest\nqbot/gui/panels/panel_backtest.py"]
    BT_STRAT["Backtrader Strategies\nqbot/strategy/*.py"]
    EQ_STRAT["Easyquant Strategies\npytrader/strategies/*.py"]
    ME["MainEngine\npytrader/easyquant/main_engine.py"]
    CEREBRO["backtrader.Cerebro"]
    CTX["Context API\neasyquant/context.py"]
    DATA["Data Sources\nTushare / yFinance / AkShare"]
    BROKER["Broker / Simulator"]

    GUI -->|"strategy selection"| BT_STRAT
    BT_STRAT --> CEREBRO
    CEREBRO --> DATA
    CEREBRO --> BROKER

    ME -->|"load_strategy()"| EQ_STRAT
    EQ_STRAT --> CTX
    CTX --> DATA
    CTX --> BROKER
```

Sources: [qbot/gui/mainframe.py:141](), [qbot/common/macros.py:1-29]()

---

## Strategy Registry: `strategy_choices`

The list of strategies available in the GUI backtest panel is defined in `strategy_choices` inside [qbot/common/macros.py:1-29](). This is the canonical registry that populates the strategy dropdown in `PanelBacktest`.

| Category | Strategy Name | Key |
|---|---|---|
| Single-factor | RSI (相对强弱指数) | `单因子-相对强弱指数RSI` |
| Single-factor | StochRSI (随机相对强弱指数) | `单因子-随机相对强弱指数StochRSI` |
| Single-factor | RSRS Timing (预留B) | `单因子-RSRS择时` |
| Single-factor | MA + KDJ (预留C) | `单因子-移动均线+KDJ` |
| Single-factor | MACD + ADX (预留D) | `单因子-MACD和ADX指标` |
| Single-factor | Bollinger Band Mean Reversion (预留E) | `单因子-布林线均值回归` |
| Single-factor | Aroon Trend (预留F) | `单因子-阿隆指标(趋势交易)` |
| Single-factor | Simple EMA (预留G) | `单因子-简单移动均线` |
| Single-factor | ARBR Sentiment (预留H) | `单因子-情绪指标ARBR` |
| Single-factor | Undervalued Stocks (预留I) | `单因子-市场低估值策略` |
| Machine Learning | SSA Sparrow Optimization (预留J) | `机器学习-麻雀优化算法SSA` |
| Machine Learning | SVM | `机器学习-支持向量机SVM` |
| Machine Learning | LSTM Sequence Prediction (预留K) | `机器学习-LSTM时序预测` |
| Machine Learning | LightGBM Price Prediction | `机器学习-LGBM模型价格预测` |
| Machine Learning | Random Forest (预留L) | `机器学习-随机森林模型价格预测` |
| Machine Learning | Linear Regression (预留M) | `机器学习-线性回归价格预测` |
| Reinforcement Learning | RL Model (预留N) | `强化学习-RL模型价格预测` |
| Reinforcement Learning | Q-Learning (预留O) | `强化学习-Q-Leaning预测` |
| Traditional | Turtle Strategy (预留P) | `传统策略-海龟策略` |
| Traditional | Grid Strategy (预留Q) | `传统策略-网格策略` |
| Portfolio Optimization | Pairs Trading (预留R) | `组合优化-配对交易` |
| Portfolio Optimization | Kurtosis Portfolio (预留S) | `组合优化-Kurtosis Portfolio组合策略` |
| Multi-factor | ROC(20) Momentum Top1 | `多因子-ROC(20)动量信号周频Top1` |
| Multi-factor | Small Cap (预留T) | `多因子-小市值` |
| Multi-factor | alphalens Multi-factor (预留U) | `多因子-alphalens多因子交易` |

Sources: [qbot/common/macros.py:1-29]()

---

## Three Strategy Categories

Qbot organizes strategies into three major categories that map to distinct codebase subtrees.

**Diagram: Strategy Categories and Source Locations**

```mermaid
graph LR
    ROOT["qbot/strategy/"]

    ROOT --> CLASSIC["Classic / Technical\nSingle-factor indicators\nFactor combinations"]
    ROOT --> AIML["AI / ML\nGBDT, RNN, RL\nTransformer, LLM"]
    ROOT --> FUND["Fund Strategies\npyfunds/\nReact web app"]

    CLASSIC --> BT_BOLL["bt_boll.py\nBollinger Band"]
    CLASSIC --> BT_EMA["bigger_than_ema_bt.py\nSimple EMA Crossover"]
    CLASSIC --> STOCH["stoch_rsi_strategy.py\nStochRSI"]
    CLASSIC --> KLINES["klines_bt.py\nDual Moving Average"]
    CLASSIC --> ARBR["arbr_strategy.py\nARBR Sentiment"]
    CLASSIC --> AROON["aroon_strategy.py\nAroon Trend"]
    CLASSIC --> RSI_DEP["rsi_departure_strategy.py\nRSI Divergence"]
    CLASSIC --> MULTI["multi_strategy_bt.py\nMulti-factor"]
    CLASSIC --> UNDER["undervalued_stock_picking_strategy.py\nLow Valuation"]

    AIML --> LGB["lgb_strategy.py\nLightGBM"]
    AIML --> SVM["svm_strategy.py\nSVM"]
    AIML --> LSTM["lstm_strategy_bt.py\nLSTM"]
    AIML --> RL["rl_strategy_bt.py\nReinforcement Learning"]
    AIML --> SSA["ssa_strategy_bt.py\nSparrow Search"]
    AIML --> BENCH["benchmarks/\nXGBoost, ALSTM, Transformer, etc."]

    FUND --> PYFUNDS["pyfunds/fund-strategies/\n4433 rule, fixed investment\nstop-profit, repurchase"]
```

Sources: [README.md:241-373](), [docs/_sidebar.md:1-25]()

---

## Classic / Technical Strategies

These strategies are implemented as backtrader `Strategy` subclasses and reside in `qbot/strategy/`. They use technical indicators either from Ta-Lib or computed directly on OHLCV data.

| Strategy | File | Indicator(s) Used |
|---|---|---|
| Bollinger Band Mean Reversion | `qbot/strategy/bt_boll.py` (implied from docs) | BOLL upper/lower/mid bands |
| Simple EMA Crossover | `qbot/strategy/bigger_than_ema_bt.py` | EMA |
| Dual Moving Average | `qbot/strategy/klines_bt.py` | MA fast / MA slow |
| ARBR Sentiment | `qbot/strategy/arbr_strategy.py` | AR, BR |
| Aroon Trend | `qbot/strategy/aroon_strategy.py` | Aroon Up/Down |
| StochRSI | `qbot/strategy/stoch_rsi_strategy.py` | StochRSI %K / %D |
| RSI Divergence | `qbot/strategy/rsi_departure_strategy.py` | RSI |
| Undervalued Stock | `qbot/strategy/undervalued_stock_picking_strategy.py` | P/E, P/B |
| RSI + CCI Combined | `qbot/strategy/rsi_cci_strategy.py` | RSI, CCI |
| MACD + ADX Combined | `qbot/strategy/adx_strategy.py` | MACD, ADX |
| Multi-factor | `qbot/strategy/multi_strategy_bt.py` | Multiple |
| Multi-factor Auto Combine | `qbot/strategy/multi_factor_strategy.py` | Composite |

### Supported Technical Indicators / Factors

Qbot supports the following indicators natively. These form the building blocks of single-factor and combined-factor classic strategies:

```
EMA    MACD    KDJ     RSRS    RSI     StochRSI
BIAS   BOLL    OBV     SAR     VOL     PSY
ARBR   CR      BBI     EMV     TRIX    DMA
DMI    CCI     ROC     ENE     SKDJ    LWR
P/E    P/B
```

Also includes Alpha-101 and Alpha-191 factor sets, plus a DEAP-based automatic factor generation algorithm.

Sources: [README.md:495-539](), [qbot/common/macros.py:1-10]()

---

## AI / ML Strategies

AI strategies use trained machine learning models to generate buy/sell signals. They are organized into benchmark model directories under `qbot/strategy/benchmarks/` and also appear as standalone strategy files.

**Diagram: AI Strategy Model Families**

```mermaid
graph TD
    AI["AI Strategy Layer\nqbot/strategy/benchmarks/"]

    AI --> GBDT["GBDT Family"]
    AI --> RNN["RNN / Sequence Models"]
    AI --> ATTN["Attention / Transformer"]
    AI --> RL["Reinforcement Learning"]
    AI --> LLM["LLM Integration"]

    GBDT --> XGB["benchmarks/XGBoost\nKDD 2016"]
    GBDT --> LGB["benchmarks/LightGBM\nNIPS 2017\nlgb_strategy.py"]
    GBDT --> CAT["benchmarks/CatBoost\nNIPS 2018"]
    GBDT --> DE["benchmarks/DoubleEnsemble\nICDM 2020"]
    GBDT --> TAB["benchmarks/TabNet\nAAAI 2019"]
    GBDT --> LIN["benchmarks/Linear\nLinear Regression"]

    RNN --> MLP["benchmarks/MLP"]
    RNN --> GRU["benchmarks/GRU"]
    RNN --> LSTM["benchmarks/LSTM\nlstm_strategy_bt.py"]
    RNN --> ALSTM["benchmarks/ALSTM\nIJCAI 2022"]
    RNN --> ADARNN["benchmarks/ADARNN\nKDD 2021"]

    ATTN --> TF["benchmarks/Transformer\nNeurIPS 2017"]
    ATTN --> TCTS["benchmarks/TCTS\nICML 2021"]
    ATTN --> TRA["benchmarks/TRA\nKDD 2021"]
    ATTN --> TCN["benchmarks/TCN"]
    ATTN --> HIST["benchmarks/HIST"]
    ATTN --> LOCAL["benchmarks/Localformer"]

    RL --> RL_FILE["rl_strategy_bt.py"]
    RL --> QLEARN["q-learning.py"]
    RL --> SSA_FILE["ssa_strategy_bt.py\nSparrow Search Opt."]
    RL --> GAT["benchmarks/GATs"]
    RL --> TFT["benchmarks/TFT\nIJoF 2019"]

    LLM --> GPT["ChatGPT integration\n(ChatGPT panel in GUI)"]
    LLM --> FINGPT["FinGPT"]
```

Sources: [README.md:378-491](), [qbot/strategy/lgb_strategy.py](), [qbot/strategy/lstm_strategy_bt.py](), [qbot/strategy/rl_strategy_bt.py]()

### AI Strategy Benchmark Status

| Model | Framework | Status |
|---|---|---|
| MLP | PyTorch | ✓ implemented + benchmark |
| LSTM | PyTorch | ✓ implemented + benchmark |
| LightGBM | PyTorch | ✓ implemented + benchmark |
| GRU | PyTorch | ✓ implemented |
| SFM | PyTorch | ✓ implemented + benchmark |
| TFT | TensorFlow | ✓ implemented + benchmark |
| TabNet | PyTorch | ✓ implemented |
| DoubleEnsemble | LightGBM | ✓ implemented + benchmark |
| Transformer | PyTorch | ✓ implemented |
| Localformer | PyTorch | ✓ implemented |
| TRA | PyTorch | ✓ implemented |
| TCN | PyTorch | ✓ implemented |
| ADARNN | PyTorch | ✓ implemented |
| IGMTF | PyTorch | ✓ implemented |
| HIST | PyTorch | ✓ implemented |
| XGBoost | XGBoost | planned |
| GBDT (CatBoost) | CatBoost | planned |

The full model zoo is documented at `docs/03-智能策略/model_zoo.md` and covers 300+ models from 40+ papers. The reference workflow for running AI strategies is `backend/pytrader/strategies/workflow_by_code.py`.

Sources: [README.md:463-491]()

---

## Fund Investment Strategies

Fund strategies are implemented in the `pyfunds/` React web application, accessible as a tab in the GUI (`基金投资策略分析`). This tab loads `https://ufund-me.github.io/funds-web/#/` via an embedded `WebPanel`.

The documented fund strategies include:

| Strategy | Description |
|---|---|
| 4433 Rule (`4433法则`) | Fund selection screening rule based on performance ranking percentiles |
| Fixed Investment | Regular scheduled fund purchases |
| Stop-Profit Rule | Exit rule when cumulative return exceeds a threshold |
| Repurchase Strategy | Reinvestment after profit-taking |
| Hedge: Index + Bond | Offset equity risk with bond fund allocation |
| Multi-factor Allocation | Factor-weighted fund portfolio |
| Multi-timing Strategy | Combine multiple timing signals for fund entry |

For full details on the pyfunds subsystem and the `InvestmentStrategy` domain model, see [Fund Investment Strategies](#4.3).

Sources: [qbot/gui/mainframe.py:135-138](), [docs/_sidebar.md:13](), [README.md:353-370]()

---

## Strategy Selection in the GUI

The `strategy_choices` tuple from [qbot/common/macros.py:1-29]() is consumed by `PanelBacktest` to populate the strategy dropdown. The selected strategy name maps to a corresponding file in `qbot/strategy/`. Currently, not all strategies listed in `strategy_choices` have full backtest implementations (entries marked `预留` are reserved/placeholder).

**Diagram: GUI to Strategy File Resolution**

```mermaid
flowchart LR
    UI["PanelBacktest\npanel_backtest.py"]
    MACRO["strategy_choices\nmacros.py"]
    CHOICE["User-selected strategy\nstring key"]
    STRAT_FILE["qbot/strategy/*.py\nbacktrader Strategy subclass"]
    CEREBRO["cerebro.run()"]
    RESULT["HTML Report\nquantstats / backtrader_plotting"]

    UI -->|"reads"| MACRO
    MACRO -->|"populates dropdown"| UI
    UI -->|"on Run click"| CHOICE
    CHOICE -->|"dynamic import / file mapping"| STRAT_FILE
    STRAT_FILE --> CEREBRO
    CEREBRO --> RESULT
    RESULT -->|"rendered in"| WEBPANEL["WebPanel\nwidget_web.py"]
```

Sources: [qbot/common/macros.py:1-29](), [qbot/gui/mainframe.py:141]()

---

## Sub-pages

This section is the parent of the following detailed pages:

| Page | Topic |
|---|---|
| [Classic Strategies](#4.1) | Bollinger Band, EMA, KDJ, RSRS, ARBR, Aroon, StochRSI, Monte Carlo, Dual MA, Multi-factor |
| [AI Strategies](#4.2) | LSTM, GBDT, SVM, Random Forest, RL, Transformer, LLM, multi-factor signal fusion |
| [Fund Investment Strategies](#4.3) | pyfunds React app, 4433 rule, fixed investment, stop-profit, `InvestmentStrategy` domain model |
| [Strategy Development Guide](#4.4) | `StrategyTemplate`, `init()`, `on_bar()`, `Context` API, `load_strategy()` integration |

---

# Page: Classic Strategies

# Classic Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/scripts/format_check.sh](.github/scripts/format_check.sh)
- [.github/workflows/sonarqube-scan.yml](.github/workflows/sonarqube-scan.yml)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [pyfunds/fund-strategies/fund-pool/fund-pool-gen.json](pyfunds/fund-strategies/fund-pool/fund-pool-gen.json)
- [pyfunds/fund-strategies/fund-pool/myfund-pool.md](pyfunds/fund-strategies/fund-pool/myfund-pool.md)
- [pytrader/easyquant/main_engine.py](pytrader/easyquant/main_engine.py)
- [pytrader/strategies/StochRSI.py](pytrader/strategies/StochRSI.py)
- [pytrader/strategies/monte_carlo.py](pytrader/strategies/monte_carlo.py)
- [qbot/README.md](qbot/README.md)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [requirements.txt](requirements.txt)
- [scripts/collect_info.py](scripts/collect_info.py)
- [scripts/get_data.py](scripts/get_data.py)
- [scripts/statutory_holiday_process.py](scripts/statutory_holiday_process.py)

</details>



This page documents the built-in classic (non-AI) trading strategies shipped with Qbot, covering their signal logic, indicator dependencies, and how they are wired into the backtesting system. All strategy source files reside under `qbot/strategy/` (Backtrader-based) and `pytrader/strategies/` (standalone scripts). For AI and machine learning strategies (LSTM, GBDT, RL, Transformer, etc.), see [AI Strategies](#4.2). For fund-specific strategies (4433 rule, fixed investment), see [Fund Investment Strategies](#4.3). For instructions on writing your own strategy, see [Strategy Development Guide](#4.4).

---

## Strategy Directory Layout

All classic strategy files share two root paths:

| Path | Framework | Purpose |
|------|-----------|---------|
| `qbot/strategy/` | Backtrader (`bt_`) | Backtestable strategies using the `cerebro` pipeline |
| `pytrader/strategies/` | Standalone / easyquant | Signal-only or easyquant-integrated scripts |

The GUI backtest panel (`PanelBacktest`) exposes a strategy dropdown populated at runtime, which maps user-visible names to these files.

Sources: [README.md:249-249](), [qbot/README.md:1-19]()

---

## Strategy Taxonomy

**Strategy taxonomy — files to concepts:**

```mermaid
graph TD
  subgraph "qbot/strategy/"
    BT_BOLL["bt_boll.py\nBollinger Band Mean Reversion"]
    BT_EMA["bigger_than_ema_bt.py\nSimple EMA Crossover"]
    BT_KLINES["klines_bt.py\nDual Moving Average"]
    BT_ARBR["arbr_strategy.py\nARBR Sentiment"]
    BT_AROON["aroon_strategy.py\nAroon Trend"]
    BT_RSI_DEP["rsi_departure_strategy.py\nRSI Divergence"]
    BT_SSA["ssa_strategy_bt.py\nSSA Optimization"]
    BT_STOCHRSI["stoch_rsi_strategy.py\nStochRSI Reversion"]
    BT_UNDERVAL["undervalued_stock_picking_strategy.py\nUndervalued Stock Picking"]
    BT_RSI_CCI["rsi_cci_strategy.py\nRSI + CCI Combo"]
    BT_ADX["adx_strategy.py\nMACD + ADX Combo"]
    BT_MULTI["multi_strategy_bt.py\nMulti-Strategy Integration"]
    BT_MULTIFACT["multi_factor_strategy.py\nMulti-Factor Auto Combo"]
  end
  subgraph "pytrader/strategies/"
    PY_STOCHRSI["StochRSI.py\nStochRSI Signal Logic"]
    PY_MONTE["monte_carlo.py\nMonte Carlo Simulation"]
  end
  subgraph "Backtest Engine"
    CEREBRO["backtrader.Cerebro"]
  end
  BT_BOLL --> CEREBRO
  BT_EMA --> CEREBRO
  BT_KLINES --> CEREBRO
  BT_STOCHRSI --> CEREBRO
  BT_RSI_CCI --> CEREBRO
  BT_ADX --> CEREBRO
  BT_MULTI --> CEREBRO
  BT_MULTIFACT --> CEREBRO
```

Sources: [README.md:276-349]()

---

## Supported Technical Indicators

Classic strategies are built on the following indicator set. These are computed using Ta-Lib or Backtrader's built-in indicator library and are available to all strategy files.

| Indicator | Symbol | Description |
|-----------|--------|-------------|
| EMA | `EMA` | Exponential Moving Average |
| MACD | `MACD` | Moving Average Convergence Divergence |
| KDJ | `KDJ` | Stochastic Oscillator (K, D, J lines) |
| RSI | `RSI` | Relative Strength Index |
| StochRSI | `StochRSI` | Stochastic RSI (RSI of RSI) |
| BOLL | `BOLL` | Bollinger Bands (upper/middle/lower) |
| BIAS | `BIAS` | Price deviation from moving average |
| CCI | `CCI` | Commodity Channel Index |
| ARBR | `ARBR` | Sentiment / willingness indicator |
| AROON | `AROON` | Aroon Up/Down trend indicator |
| ADX | `ADX` | Average Directional Index |
| OBV | `OBV` | On-Balance Volume |
| RSRS | `RSRS` | Resistance/Support Relative Strength |

Sources: [README.md:498-539]()

---

## Single-Indicator Strategies

### Bollinger Band Mean Reversion — `bt_boll.py`

**Concept:** Price is expected to revert toward the moving average when it reaches the upper or lower Bollinger Band.

**Signal logic:**
- **Buy:** Close price touches or crosses below the lower band → price is oversold
- **Sell:** Close price touches or crosses above the upper band → price is overbought

**Parameters:** Band period (default 20), standard deviation multiplier (default 2.0).

**Backtest entry point:** `qbot/strategy/bt_boll.py` loaded into a `backtrader.Cerebro` instance via the GUI's `PanelBacktest`.

---

### EMA-Based Strategies — `bigger_than_ema_bt.py`, `klines_bt.py`

Two distinct EMA strategies are provided:

| File | Strategy | Signal Logic |
|------|----------|-------------|
| `bigger_than_ema_bt.py` | Simple EMA Crossover | Buy when close > EMA; sell when close < EMA |
| `klines_bt.py` | Dual Moving Average | Buy when short-period MA crosses above long-period MA (golden cross); sell on death cross |

The dual moving average strategy is a classic trend-following approach. It generates fewer signals than a single EMA strategy but reduces whipsawing.

---

### StochRSI Mean Reversion — `stoch_rsi_strategy.py`, `pytrader/strategies/StochRSI.py`

The standalone reference implementation is in `pytrader/strategies/StochRSI.py`. The Backtrader-integrated version is `qbot/strategy/stoch_rsi_strategy.py`.

**Computation chain:**

```mermaid
flowchart LR
  A["Close Prices"] --> B["calcRSI(data, P=14)\nSmoothed avg gain/loss"]
  B --> C["RSI Series"]
  C --> D["calcStochOscillator(data, N=14)\nRolling min/max of RSI"]
  D --> E["StochRSI = 100*(RSI - low_N)/(high_N - low_N)"]
  E --> F["StochRSIReversionStrategy()\nPosition assignment"]
  F --> G["position = 1 if StochRSI < buy_level(20)"]
  F --> H["position = -1 if StochRSI > short_level(80)"]
```

**Key functions in `pytrader/strategies/StochRSI.py`:**

| Function | Signature | Role |
|----------|-----------|------|
| `calcRSI` | `calcRSI(data, P=14)` | Computes smoothed RSI using exponential averaging |
| `calcStochOscillator` | `calcStochOscillator(data, N=14)` | Normalizes RSI over a rolling N-period window |
| `calcStochRSI` | `calcStochRSI(data, P=14, N=14)` | Chains RSI and stochastic oscillator |
| `StochRSIReversionStrategy` | `StochRSIReversionStrategy(data, P, N, short_level, buy_level, shorts)` | Assigns position based on StochRSI thresholds |
| `getStratStats` | `getStratStats(log_returns, risk_free_rate)` | Computes Sharpe, Sortino, max drawdown |

The strategy uses `yfinance` for data acquisition and outputs cumulative return plots and a statistics summary.

Sources: [pytrader/strategies/StochRSI.py:1-191]()

---

### RSI Divergence — `rsi_departure_strategy.py`

**Concept:** Detects divergence between price direction and RSI direction. A bearish divergence (price makes new high, RSI does not) signals a sell; a bullish divergence signals a buy. This is a counter-trend approach distinct from the raw RSI level strategies.

---

### ARBR Sentiment Indicator — `arbr_strategy.py`

**Concept:** ARBR consists of two sub-indicators:
- **AR (人气指标):** Measures market enthusiasm based on the ratio of high-to-open range to open-to-low range over a period.
- **BR (意愿指标):** Measures buyer/seller willingness based on the ratio of close-to-low to high-to-close range relative to the prior close.

**Signal logic:** High AR + high BR indicates overbought; low values indicate oversold.

---

### Aroon Trend Strategy — `aroon_strategy.py`

**Concept:** The Aroon indicator measures how recently the N-period high and low occurred.

- **Aroon Up:** `(N - periods since N-period high) / N * 100`
- **Aroon Down:** `(N - periods since N-period low) / N * 100`

**Signal logic:**
- Aroon Up crosses above Aroon Down → uptrend, buy
- Aroon Down crosses above Aroon Up → downtrend, sell or short

This is a trend-identification strategy suited for markets with sustained directional moves.

---

## Multi-Factor / Composite Strategies

These strategies combine two or more indicators to filter out noise and reduce false signals.

### RSI + CCI Combination — `rsi_cci_strategy.py`

Both RSI and CCI measure overbought/oversold conditions but via different mechanisms:
- RSI is momentum-based (relative to prior closes)
- CCI is deviation-based (relative to a simple moving average)

**Signal logic:** A buy signal requires both RSI to be below its oversold threshold and CCI to be below its oversold threshold (typically −100). Selling requires both to be overbought. Requiring confirmation from both indicators significantly reduces false positives.

---

### MACD + ADX Combination — `adx_strategy.py`

**Concept:** MACD identifies trend direction; ADX measures trend strength. ADX above 25 indicates a strong trend.

**Signal logic:**
- MACD histogram positive + ADX > 25 → strong uptrend, buy
- MACD histogram negative + ADX > 25 → strong downtrend, sell or short
- ADX < 25 → weak trend, no trade (avoids trading in sideways markets)

---

### Multi-Strategy Integration — `multi_strategy_bt.py`

Combines the signals of multiple individual strategies into a single position decision. This file serves as a signal aggregation layer within Backtrader. The combination logic (voting, weighting, etc.) is defined inside the `Strategy` class in the file.

---

### Multi-Factor Auto Combination — `multi_factor_strategy.py`

Automates the process of factor combination and portfolio optimization. Rather than a fixed rule set, this strategy:
1. Computes multiple factors from price/volume data
2. Applies a combination algorithm (e.g., equal weighting or learned weights) to score stocks
3. Selects the top-ranked stocks for the portfolio

This is the bridge between classic factor strategies and the multi-factor model approach described in [AI Strategies](#4.2).

Sources: [README.md:316-348]()

---

## Statistical Strategies

### Monte Carlo Simulation — `pytrader/strategies/monte_carlo.py`

This script models the distribution of future returns using historical CAGR and volatility.

**Computation steps in `pytrader/strategies/monte_carlo.py`:**

1. Download historical price data via `pandas_datareader.data.DataReader`
2. Compute CAGR: `((price[-1] / price[0]) ** (365.0 / days)) - 1`
3. Compute annualized volatility: `returns.std() * sqrt(252)`
4. Run Monte Carlo paths using the GBM (Geometric Brownian Motion) model

This is used for position sizing and risk scenario analysis rather than as a trade signal generator.

Sources: [pytrader/strategies/monte_carlo.py:1-23]()

---

### Small Cap Strategy

Documented in `docs/02-经典策略/01-股票/小市值.md`. The strategy selects stocks by market capitalization below a threshold. Low-market-cap stocks have historically outperformed large-cap in certain periods (the "small-cap premium"). The selection is periodically rebalanced.

---

### Undervalued Stock Picking — `undervalued_stock_picking_strategy.py`

Selects stocks based on valuation metrics:
- **P/E ratio (市盈率):** Price relative to earnings
- **P/B ratio (市净率):** Price relative to book value

Stocks below a composite valuation threshold are flagged as undervalued and entered as long positions.

---

### SSA (Sparrow Search Algorithm) Strategy — `ssa_strategy_bt.py`

Applies a metaheuristic optimization algorithm (Sparrow Search Algorithm) to optimize strategy parameters or portfolio weights. SSA is a swarm intelligence method. In this context it is used as a parameter tuner for technical indicator thresholds rather than as a signal generator itself.

---

## Backtesting Flow

All `bt_`-prefixed strategies in `qbot/strategy/` are designed to run through Backtrader's `cerebro` pipeline. The GUI's `PanelBacktest` panel configures and launches this pipeline.

**How a classic strategy is backtested:**

```mermaid
sequenceDiagram
  participant "PanelBacktest (GUI)" as GUI
  participant "backtrader.Cerebro" as CEREBRO
  participant "Strategy File (e.g. bt_boll.py)" as STRAT
  participant "Data Source (Tushare/yfinance)" as DATA

  GUI ->> DATA: "Fetch OHLCV for date range + symbol"
  DATA -->> CEREBRO: "pandas DataFrame → bt.feeds.PandasData"
  GUI ->> CEREBRO: "cerebro.addstrategy(StrategyClass)"
  GUI ->> CEREBRO: "cerebro.broker.setcash(initial_cash)"
  GUI ->> CEREBRO: "cerebro.broker.setcommission(commission)"
  CEREBRO ->> STRAT: "next() called per bar"
  STRAT -->> CEREBRO: "buy() / sell() / close() orders"
  CEREBRO -->> GUI: "HTML report via quantstats / backtrader_plotting"
```

**Backtest configuration parameters exposed in the GUI (from `PanelBacktest`):**

| Parameter | Description |
|-----------|-------------|
| Start date / End date | Historical data window |
| Stock code | Ticker symbol (e.g. `000001`) |
| Benchmark | Comparison index |
| Initial cash | Starting portfolio value |
| Commission | Round-trip fee per trade |
| Slippage | Simulated fill price offset |
| Strategy | Selection from `strategy_choices` list |

Sources: [README.md:672-704]()

---

## RSRS Timing Strategy

Documented in `docs/02-经典策略/01-股票/量化策略-RSRS择时.md`. RSRS (Resistance and Support Relative Strength, 阻力支撑相对强度) is a market-timing indicator. It regresses the daily high against the daily low over a rolling window and uses the regression slope (beta) as a signal for trend strength and direction. A normalized beta above a threshold signals an uptrend entry.

---

## Strategy Summary Table

| Strategy | File | Type | Primary Indicator(s) | Signal Basis |
|----------|------|------|----------------------|--------------|
| Bollinger Band Mean Reversion | `qbot/strategy/bt_boll.py` | Mean Reversion | BOLL | Price vs. bands |
| Simple EMA | `qbot/strategy/bigger_than_ema_bt.py` | Trend Following | EMA | Price vs. EMA |
| Dual Moving Average | `qbot/strategy/klines_bt.py` | Trend Following | MA (short + long) | MA crossover |
| StochRSI Reversion | `qbot/strategy/stoch_rsi_strategy.py` | Mean Reversion | StochRSI | Oversold/Overbought levels |
| RSI Divergence | `qbot/strategy/rsi_departure_strategy.py` | Counter-Trend | RSI | Price/RSI divergence |
| ARBR Sentiment | `qbot/strategy/arbr_strategy.py` | Sentiment | ARBR | AR/BR levels |
| Aroon Trend | `qbot/strategy/aroon_strategy.py` | Trend Following | AROON | Aroon crossover |
| RSI + CCI Combo | `qbot/strategy/rsi_cci_strategy.py` | Multi-factor | RSI, CCI | Dual confirmation |
| MACD + ADX Combo | `qbot/strategy/adx_strategy.py` | Trend + Strength | MACD, ADX | Direction + strength filter |
| Multi-Strategy | `qbot/strategy/multi_strategy_bt.py` | Ensemble | Multiple | Aggregated signals |
| Multi-Factor | `qbot/strategy/multi_factor_strategy.py` | Quantitative | Multiple factors | Factor score ranking |
| Undervalued Stock Picking | `qbot/strategy/undervalued_stock_picking_strategy.py` | Fundamental | P/E, P/B | Valuation threshold |
| SSA Optimization | `qbot/strategy/ssa_strategy_bt.py` | Meta-heuristic | SSA-tuned params | Optimized thresholds |
| Monte Carlo | `pytrader/strategies/monte_carlo.py` | Statistical | CAGR, Volatility | Scenario distribution |
| StochRSI (standalone) | `pytrader/strategies/StochRSI.py` | Mean Reversion | StochRSI | Level thresholds |

Sources: [README.md:276-350](), [pytrader/strategies/StochRSI.py:68-86](), [pytrader/strategies/monte_carlo.py:1-23]()

---

# Page: AI Strategies

# AI Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/workflows/sonarqube-scan.yml](.github/workflows/sonarqube-scan.yml)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [pyfunds/fund-strategies/fund-pool/fund-pool-gen.json](pyfunds/fund-strategies/fund-pool/fund-pool-gen.json)
- [pyfunds/fund-strategies/fund-pool/myfund-pool.md](pyfunds/fund-strategies/fund-pool/myfund-pool.md)
- [pytrader/strategies/StochRSI.py](pytrader/strategies/StochRSI.py)
- [pytrader/strategies/monte_carlo.py](pytrader/strategies/monte_carlo.py)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [qbot_main.py](qbot_main.py)
- [requirements.txt](requirements.txt)
- [tests/pync_test.py](tests/pync_test.py)
- [utils/push_local_sigal.py](utils/push_local_sigal.py)

</details>



This document provides a technical overview of the AI-based trading strategies supported by the Qbot platform. It covers the architecture of the AI strategy subsystem, types of supported models, strategy implementation details, and integration with other platform components. For traditional (non-AI) trading strategies, see page 4.1, and for information about strategy development, see page 4.4.

## AI Strategy Architecture

The AI strategy architecture in Qbot follows a modular design that enables seamless integration with the platform's data layer and trading engines. AI strategies leverage machine learning models to identify trading opportunities based on market data analysis.

```mermaid
flowchart TD
    subgraph "AI Strategy Layer"
        A["AI Strategy Manager"] --> B["Model Selection"]
        A --> C["Feature Engineering"]
        A --> D["Training Pipeline"]
        A --> E["Prediction Engine"]
        
        B --> B1["Model Zoo"]
        B1 --> B11["GBDT Models"]
        B1 --> B12["RNN Models"]
        B1 --> B13["RL Models"]
        B1 --> B14["Transformer Models"]
        B1 --> B15["LLM Models"]
        
        C --> C1["Feature Extraction"]
        C --> C2["Feature Normalization"]
        
        D --> D1["Model Training"]
        D --> D2["Hyperparameter Tuning"]
        D --> D3["Model Validation"]
        
        E --> E1["Signal Generation"]
        E --> E2["Position Sizing"]
    end
    
    subgraph "Data Layer"
        F["Market Data"] --> C
        F --> D
        F --> E
    end
    
    subgraph "Trading Engine"
        E --> G["Order Generation"]
        G --> H["Trade Execution"]
    end
    
    subgraph "Backtesting System"
        D3 --> I["Performance Evaluation"]
        I --> J["Strategy Optimization"]
    end
```

The AI strategy layer interacts with the data layer to receive market data for training and prediction. The strategies generate trading signals that are passed to the trading engine for execution. The performance of AI strategies can be evaluated through the backtesting system.

Sources: [README.md:50-64](), [qbot_main.py:37-39]()

## Model Categories and Types

Qbot supports a wide range of AI models for developing trading strategies. These models are organized into several categories based on their underlying architecture and learning approaches.

**AI Strategy Model Taxonomy**

```mermaid
graph TD
    subgraph "GBDT / Boosting"
        GB1["XGBoost\n(qbot/strategy/benchmarks/XGBoost)"]
        GB2["LightGBM\n(qbot/strategy/benchmarks/LightGBM)"]
        GB3["CatBoost\n(qbot/strategy/benchmarks/CatBoost)"]
        GB4["DoubleEnsemble\n(qbot/strategy/benchmarks/DoubleEnsemble)"]
        GB5["TabNet\n(qbot/strategy/benchmarks/TabNet)"]
        GB6["Linear Regression\n(qbot/strategy/benchmarks/Linear)"]
    end

    subgraph "RNN / Sequence Models"
        RN1["LSTM\n(qbot/strategy/benchmarks/LSTM)"]
        RN2["GRU\n(qbot/strategy/benchmarks/GRU)"]
        RN3["ALSTM\n(qbot/strategy/benchmarks/ALSTM)"]
        RN4["ADARNN\n(qbot/strategy/benchmarks/ADARNN)"]
        RN5["ADD\n(qbot/strategy/benchmarks/ADD)"]
        RN6["MLP\n(qbot/strategy/benchmarks/MLP)"]
    end

    subgraph "Temporal Attention / RL-Adjacent"
        RL1["TFT\n(qbot/strategy/benchmarks/TFT)"]
        RL2["GATs\n(qbot/strategy/benchmarks/GATs)"]
        RL3["SFM\n(qbot/strategy/benchmarks/SFM)"]
        RL4["Q-Learning\n(qbot/strategy/q-learning.py)"]
        RL5["rl_strategy_bt\n(qbot/strategy/rl_strategy_bt.py)"]
    end

    subgraph "Transformer-Based"
        TR1["Transformer\n(qbot/strategy/benchmarks/Transformer)"]
        TR2["TCTS\n(qbot/strategy/benchmarks/TCTS)"]
        TR3["TRA\n(qbot/strategy/benchmarks/TRA)"]
        TR4["TCN\n(qbot/strategy/benchmarks/TCN)"]
        TR5["IGMTF\n(qbot/strategy/benchmarks/IGMTF)"]
        TR6["HIST\n(qbot/strategy/benchmarks/HIST)"]
        TR7["Localformer\n(qbot/strategy/benchmarks/Localformer)"]
    end

    subgraph "LLM-Based"
        LM1["ChatGPT integration"]
        LM2["FinGPT"]
    end
```

The source code for benchmark model implementations lives under `qbot/strategy/benchmarks/`. Standalone strategy files (e.g. `lstm_strategy_bt.py`, `lgb_strategy.py`, `svm_strategy.py`, `rl_strategy_bt.py`, `q-learning.py`) are in `qbot/strategy/` and are directly selectable from the backtest UI.

Sources: [README.md:397-450](), [README.md:461-487]()

## Implementation Framework

AI strategies in Qbot operate in two modes:

- **Backtest mode** — strategy files under `qbot/strategy/` subclass `backtrader.Strategy` and are executed via the `backtrader` cerebro engine.
- **Live/real-time mode** — `qbot_main.py` runs a polling loop that calls indicator calculations and an LSTM model continuously, fusing signals from multiple sub-strategies into a final buy/sell/hold decision.

The benchmark model directories under `qbot/strategy/benchmarks/` contain model architecture code (PyTorch or TensorFlow), while the `pytrader/strategies/` directory hosts a workflow runner (`workflow_by_code.py`) that can execute benchmark strategies with the qlib data pipeline.

**AI Strategy Integration Points**

```mermaid
flowchart TD
    BT_UI["PanelBacktest\n(qbot/gui/mainframe.py)"]
    MACRO["strategy_choices\n(qbot/gui/macros.py)"]
    BT_RUNNER["backtrader cerebro"]
    STRAT_DIR["qbot/strategy/\n*.py files"]
    LIVE["qbot_main.py\nlive monitor loop"]
    LSTM_FILE["qbot/lstm_model.h5\nKeras saved model"]
    BENCH["qbot/strategy/benchmarks/\nbenchmark model dirs"]
    WORKFLOW["pytrader/strategies/\nworkflow_by_code.py"]
    TALIB["talib\nindicator calculations"]
    TUSHARE["tushare API\nts.get_hist_data / ts.get_realtime_quotes"]

    BT_UI --> MACRO
    MACRO --> BT_RUNNER
    BT_RUNNER --> STRAT_DIR
    STRAT_DIR --> BENCH

    LIVE --> TALIB
    LIVE --> LSTM_FILE
    LIVE --> TUSHARE

    BENCH --> WORKFLOW
```

Sources: [README.md:457-459](), [qbot_main.py:37-39](), [qbot_main.py:92-93]()

## LSTM Strategy Implementation

LSTM networks are used for time series price prediction in two places:

1. **`qbot/strategy/lstm_strategy_bt.py`** — defines an `LSTMPredict` class that is importable as a `backtrader` strategy, used in backtesting via the GUI.
2. **`qbot_main.py`** — loads a pre-trained Keras model (`qbot/lstm_model.h5`) at runtime and calls it in the live monitoring loop to predict the next price and compare it against the current market price.

**LSTM Signal Flow in `qbot_main.py`**

```mermaid
flowchart LR
    HIST["ts.get_hist_data(symbol)"]
    REALTIME["ts.get_realtime_quotes(symbol)\nlatest_price"]
    CONCAT["pd.concat data"]
    KERAS["load_model('./qbot/lstm_model.h5')\nkeras saved model"]
    PREDICT["lstm_model.predict(np.array([latest_price]))"]
    COMPARE{"latest_price < predic_price?"}
    BUY_SIG["buy_signal.append\nstrategy='LSTM'"]
    FUSION["cal_fusion_result(buy_signal)"]

    HIST --> CONCAT
    REALTIME --> CONCAT
    CONCAT --> KERAS
    KERAS --> PREDICT
    PREDICT --> COMPARE
    COMPARE -- "yes" --> BUY_SIG
    BUY_SIG --> FUSION
```

The `LSTMPredict` class from `qbot/strategy/lstm_strategy_bt.py` is imported directly in `qbot_main.py` [qbot_main.py:38](). The live loop loads the Keras model and runs single-step inference on the latest price, appending results to the shared `buy_signal` list consumed by the signal fusion function.

Sources: [qbot_main.py:37-39](), [qbot_main.py:257-265](), [README.md:284](), [README.md:422-428]()

## Signal Fusion Mechanism

A distinctive feature of the live monitoring system in `qbot_main.py` is the weighted signal fusion across multiple sub-strategies. Each sub-strategy appends a dict entry to a shared `buy_signal` or `sell_signal` list containing the originating strategy name. A final fusion function aggregates these to produce a consolidated buy/sell/hold decision.

**Default Weights**

| Strategy | Weight |
|----------|--------|
| BIAS     | 0.10   |
| KDJ      | 0.20   |
| RSI      | 0.15   |
| BOLL     | 0.25   |
| MACD     | 0.20   |
| LSTM     | 0.10   |

The weights are defined in `default_weights` at [qbot_main.py:79]().

**Fusion Decision Logic**

```mermaid
flowchart TD
    SUB1["BIAS crossover\nstrategy='BIAS'"]
    SUB2["MA crossover\nstrategy='MACD'"]
    SUB3["KDJ K/D cross\nstrategy='KDJ'"]
    SUB4["RSI threshold\nstrategy='RSI'"]
    SUB5["BOLL band breach\nstrategy='BOLL'"]
    SUB6["LSTM prediction\nstrategy='LSTM'"]

    BUY["buy_signal list"]
    SELL["sell_signal list"]

    SUB1 --> BUY
    SUB1 --> SELL
    SUB2 --> BUY
    SUB2 --> SELL
    SUB3 --> BUY
    SUB3 --> SELL
    SUB4 --> BUY
    SUB4 --> SELL
    SUB5 --> BUY
    SUB5 --> SELL
    SUB6 --> BUY

    BUY --> CAL["cal_fusion_result(buy_signal)\nsums default_weights for triggered strategies"]
    SELL --> CAL2["cal_fusion_result(sell_signal)"]
    DIST["get_weights_distribution(default_weights)\nmean of all 3-combination sums"]

    CAL --> DECIDE{"fusion_score > threshold?"}
    CAL2 --> DECIDE
    DIST --> DECIDE

    DECIDE -- "buy score wins" --> BUYORDER["BUY 500 stocks"]
    DECIDE -- "sell score wins" --> SELLORDER["SELL 500 stocks"]
    DECIDE -- "neither" --> HOLD["HOLDING, NO HANDLE"]
```

`cal_fusion_result` [qbot_main.py:105-113]() iterates the signal list and sums `default_weights[strategy_name]` for each fired signal. `get_weights_distribution` [qbot_main.py:115-118]() calculates the mean over all 3-element combinations of the weight values, using `itertools.combinations`, as the decision threshold.

Sources: [qbot_main.py:79-80](), [qbot_main.py:105-118](), [qbot_main.py:268-274]()

## Multi-Factor Model

Alongside the signal fusion approach in the live monitor, Qbot supports dedicated multi-factor strategy files for backtesting:

- **`qbot/strategy/multi_factor_strategy.py`** — automated multi-factor combination strategy for stock selection.
- **`qbot/strategy/multi_strategy_bt.py`** — multi-factor backtrader strategy integrating several indicator factors.
- **`qbot/strategy/rsi_cci_strategy.py`** — combines RSI and CCI.
- **`qbot/strategy/adx_strategy.py`** — combines MACD and ADX.

The factor library covers alpha-101 and alpha-191 style factors, plus DEAP-generated factors for automated factor mining (described in [README.md:497]()).

Sources: [README.md:242-248](), [README.md:317-326]()

## Strategy Training and Evaluation

AI strategies in Qbot require proper training and evaluation before deployment to live trading. The platform provides a comprehensive framework for this purpose.

```mermaid
flowchart LR
    A["Historical Data"] --> B["Data Preprocessing"]
    B --> C["Feature Engineering"]
    C --> D["Train-Test Split"]
    
    D --> E["Training Data"]
    D --> F["Validation Data"]
    D --> G["Test Data"]
    
    E --> H["Model Training"]
    H --> I["Hyperparameter Tuning"]
    I --> J["Model Validation"]
    
    F --> J
    J --> K["Model Selection"]
    
    G --> L["Backtesting"]
    K --> L
    
    L --> M["Performance Metrics"]
    M --> M1["Sharpe Ratio"]
    M --> M2["Maximum Drawdown"]
    M --> M3["Annualized Return"]
    M --> M4["Win Rate"]
    
    M --> N["Strategy Optimization"]
    N --> O["Deploy to Production"]
```

This diagram illustrates the end-to-end process for training and evaluating AI trading strategies in Qbot. The process starts with historical data collection and preprocessing, followed by feature engineering and model training. The trained models are validated and backtested before deployment to production.

Qbot uses libraries like `backtrader`, `quantstats`, and custom evaluation metrics to assess strategy performance. The platform supports both offline backtesting and online evaluation through paper trading.

Sources: [README.md:456-487](), [README.md:662-664](), [requirements.txt:3-4](), [requirements.txt:9]()

## Reinforcement Learning Strategies

Qbot provides two RL-related strategy files:

- **`qbot/strategy/rl_strategy_bt.py`** — a `backtrader`-compatible strategy using a trained RL model for signal generation.
- **`qbot/strategy/q-learning.py`** — a standalone Q-Learning implementation for stock prediction.

The README's strategy table also lists **TFT** (Temporal Fusion Transformer), **GATs** (Graph Attention Networks), and **SFM** (State Frequency Memory) under the RL column [README.md:434-436](); their benchmark implementations are at `qbot/strategy/benchmarks/TFT`, `qbot/strategy/benchmarks/GATs`, and `qbot/strategy/benchmarks/SFM` respectively. These are temporal/attention-based architectures that share design patterns with RL value estimation.

The `tensortrade` library ([requirements.txt:25]()) is listed as a dependency, providing a trading environment abstraction compatible with standard RL frameworks.

Sources: [README.md:284-286](), [README.md:397-401](), [requirements.txt:24-25]()

## Transformer-Based Strategies

Transformer models have shown promising results in financial time series prediction. Qbot implements several transformer-based strategies that leverage self-attention mechanisms to capture complex market patterns.

```mermaid
flowchart TD
    subgraph "Transformer Strategy"
        A["Market Data"] --> B["Feature Extraction"]
        B --> C["Embedding Layer"]
        C --> D["Self-Attention Layers"]
        D --> E["Feed-Forward Networks"]
        E --> F["Price/Direction Prediction"]
        F --> G["Trading Signal Generation"]
    end
    
    subgraph "Self-Attention Mechanism"
        H["Query"] --> I["Attention Weights"]
        J["Key"] --> I
        I --> K["Weighted Sum"]
        L["Value"] --> K
        K --> M["Attention Output"]
    end
    
    D -.-> H
    D -.-> J
    D -.-> L
    M -.-> E
```

Transformer-based strategies in Qbot process market data through self-attention mechanisms that can capture long-range dependencies in time series data. These models excel at identifying complex patterns that may be missed by traditional technical indicators or simpler models.

Qbot includes implementations of various transformer architectures, including the original Transformer, TCTS, TRA, TCN, IGMTF, HIST, and Localformer. These models are particularly effective for capturing long-range dependencies in financial time series data.

Sources: [README.md:438-446](), [README.md:440-446]()

## LLM-Based Strategies

Qbot exposes LLM-assisted strategy authoring through the GUI's **ChatGPT WebPanel** tab (see page 3), which embeds a ChatGPT interface for writing strategy code. Two integrations are referenced:

- **ChatGPT** — embedded via a hosted web interface in the GUI panel.
- **FinGPT** — referenced at `https://github.com/UFund-Me/FinGPT`, a fine-tuned financial language model for market analysis.

These are currently positioned as strategy-authoring aids and market sentiment tools rather than fully integrated signal generators within the backtest or live trading pipelines.

Sources: [README.md:447-450]()

## Model Benchmark Status

The following table summarizes the implementation and benchmark status of AI models as listed in the project [README.md:463-487]():

| Model | Status | Benchmark | Framework |
|-------|--------|-----------|-----------|
| GBDT (XGBoost) | ✗ | ✗ | XGBoost |
| GBDT (LightGBM) | ✗ | ✗ | LightGBM |
| GBDT (CatBoost) | ✗ | ✗ | CatBoost |
| MLP | ✓ | ✓ | PyTorch |
| LSTM | ✓ | ✓ | PyTorch |
| LightGBM (strategy) | ✓ | ✓ | PyTorch |
| GRU | ✓ | ✗ | PyTorch |
| ALSTM | ✗ | ✗ | PyTorch |
| GATs | ✗ | ✓ | PyTorch |
| SFM | ✓ | ✓ | PyTorch |
| TFT | ✓ | ✓ | TensorFlow |
| TabNet | ✓ | ✗ | PyTorch |
| DoubleEnsemble | ✓ | ✓ | LightGBM |
| TCTS | ✓ | ✗ | PyTorch |
| Transformer | ✓ | ✗ | PyTorch |
| Localformer | ✓ | ✗ | PyTorch |
| TRA | ✓ | ✗ | PyTorch |
| TCN | ✓ | ✗ | PyTorch |
| ADARNN | ✓ | ✗ | PyTorch |
| ADD | ✓ | ✗ | PyTorch |
| IGMTF | ✓ | ✗ | PyTorch |
| HIST | ✓ | ✗ | PyTorch |

The full benchmark workflow can be run via `pytrader/strategies/workflow_by_code.py` or the linked Binder notebook. Over 300 models from 40+ papers are claimed to be trainable via the model zoo (see `docs/03-智能策略/model_zoo.md`).

`quantstats` ([requirements.txt:9]()) is used to generate performance reports after backtesting, covering Sharpe ratio, maximum drawdown, win rate, and annualized returns.

Sources: [README.md:461-490](), [requirements.txt:9]()

## Strategy Development Process

Developing a new AI trading strategy in Qbot involves several steps, from data preparation to production deployment.

```mermaid
flowchart TD
    A["Idea Formulation"] --> B["Data Collection"]
    B --> C["Feature Engineering"]
    C --> D["Model Selection"]
    D --> E["Implementation"]
    E --> F["Training"]
    F --> G["Validation"]
    G --> H["Backtesting"]
    H --> I["Parameter Optimization"]
    I --> J["Paper Trading"]
    J --> K["Production Deployment"]
    
    G -- "Poor Performance" --> E
    H -- "Poor Performance" --> C
    J -- "Poor Performance" --> H
```

This diagram illustrates the iterative process of developing an AI trading strategy in Qbot. The process starts with idea formulation and data collection, followed by feature engineering and model selection. The implemented strategy is trained, validated, and backtested before being deployed to production.

Qbot provides a structured workflow for strategy development, with tools for data collection (using APIs like `tushare`, `akshare`, and `yfinance`), feature engineering, model training, backtesting, and deployment. The platform supports both code-based and no-code approaches to strategy development.

Sources: [README.md:242-258](), [requirements.txt:25-28](), [README.md:719-729]()

## Integration with Backtesting System

AI strategies in Qbot can be evaluated through the platform's backtesting system, which simulates trading with historical data to assess strategy performance.

```mermaid
flowchart LR
    subgraph "AI Strategy"
        A["Model"] --> B["Prediction"]
        B --> C["Signal Generation"]
    end
    
    subgraph "Backtesting Engine"
        D["Historical Data"] --> E["Data Feeding"]
        E --> F["Strategy Execution"]
        F --> G["Performance Analysis"]
        G --> H["Visualization"]
        
        C --> F
    end
    
    subgraph "Metrics"
        G --> I["Returns Analysis"]
        G --> J["Risk Analysis"]
        G --> K["Trade Analysis"]
        
        I --> I1["Total Return"]
        I --> I2["Annual Return"]
        I --> I3["Monthly Returns"]
        
        J --> J1["Sharpe Ratio"]
        J --> J2["Max Drawdown"]
        J --> J3["Volatility"]
        
        K --> K1["Win Rate"]
        K --> K2["Profit Factor"]
        K --> K3["Average Trade"]
    end
```

The backtesting system in Qbot provides a comprehensive framework for evaluating AI strategies. It simulates trading with historical data, analyzes performance, and generates detailed reports on returns, risk, and trade statistics.

Qbot uses `backtrader` as its primary backtesting engine, with additional functionality provided by `quantstats` for performance analysis and visualization. The system supports various data sources and can simulate realistic trading conditions, including slippage, commission, and market impact.

Sources: [README.md:662-668](), [README.md:681-704](), [requirements.txt:3-4](), [requirements.txt:9]()

## Available AI Strategy Files

The table below maps directly selectable AI strategy names to their source files under `qbot/strategy/`:

| Strategy | File | Notes |
|----------|------|-------|
| LSTM time-series prediction | `qbot/strategy/lstm_strategy_bt.py` | `LSTMPredict` class; also used in `qbot_main.py` |
| LightGBM prediction | `qbot/strategy/lgb_strategy.py` | Gradient boosting |
| SVM prediction | `qbot/strategy/svm_strategy.py` | Support vector machine |
| Reinforcement learning | `qbot/strategy/rl_strategy_bt.py` | backtrader-compatible RL strategy |
| Q-Learning prediction | `qbot/strategy/q-learning.py` | Tabular Q-Learning |
| Multi-factor auto-combination | `qbot/strategy/multi_factor_strategy.py` | Multi-factor portfolio |
| Sparrow Search Algorithm (SSA) | `qbot/strategy/ssa_strategy_bt.py` | Metaheuristic optimizer |

Sources: [README.md:280-287](), [qbot_main.py:38]()

## Summary

Qbot's AI strategies represent a sophisticated approach to quantitative trading, leveraging various machine learning models to identify trading opportunities. The platform provides a comprehensive framework for developing, training, evaluating, and deploying AI-based trading strategies. Users can choose from a wide range of models—from traditional GBDT approaches to cutting-edge transformer and LLM-based strategies—depending on their trading objectives and market conditions.

The modular architecture and standardized implementation framework make it easy to develop new strategies and integrate them with the broader Qbot ecosystem. The backtesting system provides rigorous evaluation capabilities to ensure strategies are thoroughly tested before deployment.

For practical implementation examples, users can refer to the strategy code in the `qbot/strategy` directory, which contains numerous implementations of various AI strategy types.

Sources: [README.md:50-64](), [README.md:242-258](), [README.md:362-450]()

---

# Page: Fund Investment Strategies

# Fund Investment Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/scripts/git_clone_stat.py](.github/scripts/git_clone_stat.py)
- [.github/workflows/repo-clone-stats.yml](.github/workflows/repo-clone-stats.yml)
- [.github/workflows/sonarqube-scan.yml](.github/workflows/sonarqube-scan.yml)
- [.github/workflows/tagging.yml](.github/workflows/tagging.yml)
- [pyfunds/README.md](pyfunds/README.md)
- [pyfunds/fund-strategies/fund-pool/fund-pool-gen.json](pyfunds/fund-strategies/fund-pool/fund-pool-gen.json)
- [pyfunds/fund-strategies/fund-pool/myfund-pool.md](pyfunds/fund-strategies/fund-pool/myfund-pool.md)
- [pytrader/README.md](pytrader/README.md)
- [pytrader/strategies/StochRSI.py](pytrader/strategies/StochRSI.py)
- [pytrader/strategies/monte_carlo.py](pytrader/strategies/monte_carlo.py)
- [web/fund/2.async.js](web/fund/2.async.js)
- [web/fund/2.chunk.css](web/fund/2.chunk.css)
- [web/fund/3.async.js](web/fund/3.async.js)
- [web/fund/3.chunk.css](web/fund/3.chunk.css)
- [web/fund/4.async.js](web/fund/4.async.js)

</details>



## Purpose and Scope

This document describes the **pyfunds** subsystem within Qbot, which provides a React-based web application for simulating, backtesting, and comparing mutual fund investment strategies. The application is built from sources in `pyfunds/fund-strategies/`, compiled via `npm build`, and its output is served from `web/fund/`. The GUI embeds this compiled app inside the "基金策略分析" `WebPanel` tab (see page 3 for the GUI overview).

For information about AI-powered trading strategies, see page 4.2. For guidance on creating custom strategy scripts, see page 4.4.

Sources: [pyfunds/README.md](), [web/fund/2.async.js](), [web/fund/3.async.js]()

## Overview

The pyfunds subsystem provides a React single-page application for backtesting and comparing mutual fund investment strategies. It fetches historical fund NAV data and market index data via EastMoney JSONP APIs, applies configurable investment rules day by day, and generates performance charts and comparison metrics.

### Key Features

- **4433 Rule Support**: Filter fund candidates based on quartile rankings across multiple time windows
- **Fixed Investment (定投)**: Dollar-cost averaging with weekly or monthly schedules
- **Stop-Profit Rules (止盈)**: Condition-based selling using position size, profit rate, Shanghai index level, and MACD signals
- **Repurchase Strategies (补仓)**: MACD-triggered additional buys from uninvested cash
- **Strategy Comparison**: Evaluate multiple saved configurations side by side

### Subsystem Architecture

The diagram below maps the major code modules to the systems they implement:

```mermaid
flowchart TD
    subgraph pyfunds["pyfunds/fund-strategies (React App Source)"]
        SRC["Source (TypeScript/React)"]
    end

    subgraph built["web/fund/ (Compiled Output)"]
        BUNDLE2["2.async.js\n(QeBL, I4l8 modules)"]
        BUNDLE3["3.async.js\n(duplicate bundle for route)"]
        BUNDLE4["4.async.js\n(fund title/layout)"]
        DATA["7CHm module\ngetFundData / getIndexFundData\ncalcMACD / txnByMacd"]
    end

    subgraph gui["GUI Integration"]
        WP["WebPanel\n基金策略分析 tab"]
    end

    subgraph eastmoney["EastMoney APIs (JSONP)"]
        E1["fund.eastmoney.com/pingzhongdata/{code}.js\nFund NAV history"]
        E2["60.push2his.eastmoney.com/.../kline/get\nIndex OHLCV"]
        E3["fundsuggest.eastmoney.com\nFund search"]
        E4["searchapi.eastmoney.com\nIndex search"]
    end

    SRC -->|"npm build"| built
    WP -->|"embeds"| built
    DATA --> E1
    DATA --> E2
    DATA --> E3
    DATA --> E4
```

Sources: [web/fund/2.async.js](), [web/fund/4.async.js](), [pyfunds/README.md]()

## Core Domain Model

The strategy simulation is built around two classes: `InvestmentStrategy` and `InvestDateSnapshot`, both defined in the `I4l8` webpack module within the compiled bundles.

**Domain model overview:**

```mermaid
classDiagram
    class InvestmentStrategy["InvestmentStrategy (I4l8 module)"] {
        +data: InvestDateSnapshot[]
        +dataMap: Object
        +fundJson: Object
        +buyFeeRate: 0.0015
        +sellFeeRate: 0.005
        +totalAmount: Number
        +salary: Number
        +buy(amount, date)
        +sell(amount, date)
        +fixedInvest(config)
        +shouldFixedInvest(config, date)
        +getSnapshotInstance(date)
        +getFundByDate(date, options)
        +annualizedRate()
        +onEachDay(date)
    }

    class InvestDateSnapshot["InvestDateSnapshot (I4l8 module)"] {
        +date: String
        +fundStrategy: InvestmentStrategy
        +curFund: Object
        +portion: Number
        +cost: Number
        +leftAmount: Number
        +dateBuyAmount: Number
        +dateSellAmount: Number
        +maxPrincipal: Number
        +maxAccumulatedProfit: Object
        +buy(amount)
        +sell(amount)
        +fulfillBuyTxn(txn)
        +fulfillSellTxn(txn)
        +operate()
        +income()
        +calcMaxPrincipal()
        +calcMaxAccumulatedProfit()
        +profitRate: Number
        +totalProfitRate: Number
        +fundGrowthRate: Number
        +totalAmount: Number
        +accumulatedProfit: Number
        +costAmount: Number
        +fundAmount: Number
    }

    InvestmentStrategy --> InvestDateSnapshot : "creates via getSnapshotInstance()"
    InvestDateSnapshot --> InvestmentStrategy : "references as fundStrategy"
```

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

### InvestmentStrategy

`InvestmentStrategy` manages the entire simulation timeline for a given fund and strategy configuration:

| Method | Purpose |
|--------|---------|
| `buy(amount, date)` | Purchase fund shares; fills in intermediate days automatically |
| `sell(amount, date)` | Sell fund shares; supports `"all"` to liquidate entirely |
| `fixedInvest(config)` | Run the fixed investment loop over a date range |
| `shouldFixedInvest(config, date)` | Returns true if the day matches the weekly/monthly schedule |
| `getSnapshotInstance(date)` | Returns (or creates) the `InvestDateSnapshot` for a date |
| `getFundByDate(date, options)` | Looks up NAV; walks backward one day if data is missing |
| `annualizedRate()` | CAGR computed as `(1 + finalRate)^(1/years) - 1` |
| `onEachDay(date)` | Hook for stop-profit and repurchase logic (provided by caller) |

Default fee rates: `buyFeeRate = 0.0015`, `sellFeeRate = 0.005`.

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

### InvestDateSnapshot

`InvestDateSnapshot` captures the complete financial state at one calendar day. It is instantiated by `InvestmentStrategy.getSnapshotInstance()` and updated by `operate()` which calls `income()` (monthly salary credit) and handles dividend/split adjustments.

| Property | Description |
|----------|-------------|
| `portion` | Shares currently held |
| `cost` | Average cost per share |
| `costAmount` | `cost × portion` |
| `fundAmount` | `curFund.val × portion` (market value) |
| `leftAmount` | Uninvested cash remaining |
| `totalAmount` | `leftAmount + fundAmount` |
| `profit` | `(curFund.val - cost) × portion` |
| `profitRate` | `curFund.val / cost - 1` |
| `accumulatedProfit` | `fundAmount - totalBuyAmount + totalSellAmount` |
| `totalProfitRate` | `accumulatedProfit / maxPrincipal` |
| `fundGrowthRate` | NAV growth from start, adjusted for dividend events |
| `maxPrincipal` | Highest `costAmount` reached; used as denominator for `totalProfitRate` |
| `maxAccumulatedProfit` | `{date, amount}` of the peak accumulated profit |
| `dateBuyAmount` / `dateSellAmount` | Amounts transacted on this specific day |

Transaction methods `fulfillBuyTxn` and `fulfillSellTxn` apply the fee rates and convert between amounts and portions. Dividend events adjust `cost` and `portion` to keep economic value constant.

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

## Strategy Types

The system supports multiple types of investment strategies that can be configured and combined. All strategy logic runs inside the `onEachDay` callback passed to `InvestmentStrategy`, and is wired together by the `createInvestStragegy` method in the `QeBL` module.

### 4433 Rule and Fund Pool

The **4433 rule** (四四三三法则) is a fund-selection criterion used to populate the fund pool at `pyfunds/fund-strategies/fund-pool/`. The rule screens funds based on multi-period quartile rankings:

| Condition | Criterion |
|-----------|-----------|
| 4-year return | Top 1/4 of category |
| 1-year return | Top 1/4 of category |
| Last 6 months | Top 1/3 of category |
| Last 3 months | Top 1/3 of category |

Funds passing this screen are recorded in `pyfunds/fund-strategies/fund-pool/myfund-pool.md`. Once a fund code is identified, it is entered into the web application for detailed backtesting.

Sources: [pyfunds/fund-strategies/fund-pool/myfund-pool.md](), [pyfunds/fund-strategies/fund-pool/fund-pool-gen.json]()

### Fixed Investment Strategies

Also known as dollar-cost averaging (定投), these strategies invest a fixed amount at regular intervals. The entry point is `InvestmentStrategy.fixedInvest()`.

**Fixed investment execution flow:**

```mermaid
sequenceDiagram
    participant Caller
    participant IS["InvestmentStrategy\n(fixedInvest)"]
    participant DS["InvestDateSnapshot\n(buy / operate)"]

    Caller->>IS: "fixedInvest({fixedInvestment, range})"
    loop "Each day in [range[0], range[1]]"
        IS->>IS: "shouldFixedInvest(config, day)"
        alt "Is scheduled investment day"
            IS->>DS: "buy(amount)"
        else "Not a scheduled day"
            IS->>DS: "buy(0)"
        end
        IS->>IS: "onEachDay(day) — stop-profit / repurchase logic"
    end
    IS->>Caller: "returns this (for chaining)"
```

Configuration parameters for `fixedInvestment`:

| Parameter | Description |
|-----------|-------------|
| `period` | `"monthly"` or `"weekly"` |
| `amount` | Fixed amount to invest each period |
| `dateOrWeek` | Day of month (1–31) for monthly; day of week (0–6 Sun–Sat) for weekly |

`shouldFixedInvest` checks `getDate() === dateOrWeek` for monthly, and `getDay() === dateOrWeek` for weekly.

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

### Stop-Profit Strategies (止盈)

Stop-profit logic runs inside `onEachDay` in the `QeBL` module's `createInvestStragegy` method. All conditions below must be satisfied simultaneously to trigger a sell:

**Stop-profit decision flow:**

```mermaid
flowchart TD
    A["onEachDay(date)"] --> B{"position > fundPosition/100?"}
    B -->|"No"| Z["Hold"]
    B -->|"Yes"| C{"szIndex.val > shCompositeIndex?"}
    C -->|"No"| Z
    C -->|"Yes"| D{"profitRate > profitRate/100?"}
    D -->|"No"| Z
    D -->|"Yes"| E{"sellAtTop? maxAccumulatedProfit.date == today?"}
    E -->|"No (condition fails)"| Z
    E -->|"Yes or disabled"| F{"sellMacdPoint? indexData.txnType == 'sell'?"}
    F -->|"No (condition fails)"| Z
    F -->|"Yes or disabled"| G["Calculate sellAmount"]
    G --> H{"sellUnit == 'amount'?"}
    H -->|"Yes"| I["sell sellNum yuan"]
    H -->|"No (fundPercent)"| J["sell sellNum% of fundAmount"]
    I --> K["InvestmentStrategy.sell(amount, date)"]
    J --> K
```

| Parameter | Description |
|-----------|-------------|
| `shCompositeIndex` | Shanghai Composite must exceed this value |
| `fundPosition` | Fund position as % of total assets must exceed this |
| `profitRate` | Minimum profit rate to trigger sell |
| `sellAtTop` | When true, only sell if today is a new peak (`maxAccumulatedProfit.date == date`) |
| `sellMacdPoint` | When set, only sell if MACD `txnType == "sell"` for the reference index |
| `sellNum` | Amount or percentage to sell |
| `sellUnit` | `"amount"` (yuan) or `"fundPercent"` (% of held shares) |

The `StopProfitForm` React component (in the `7R38` webpack module) renders the configuration UI for these parameters.

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

### MACD-Based Strategies and Repurchase (补仓)

MACD signals are computed by `calcMACD` and `txnByMacd` in the `7CHm` webpack module and applied to an index fund (default: Shanghai Composite `1.000001`). The results annotate each daily record with `txnType: "buy"` or `txnType: "sell"`.

**MACD calculation pipeline:**

```mermaid
flowchart LR
    A["getIndexFundData()\n7CHm module"] --> B["calcMACD()\n7CHm module"]
    B --> B1["ema12 = EMA(val, 12)"]
    B --> B2["ema26 = EMA(val, 26)"]
    B1 & B2 --> B3["diff = ema12 - ema26"]
    B3 --> B4["dea = EMA(diff, 9)"]
    B3 & B4 --> B5["macd = 2*(diff - dea)"]
    B5 --> C["txnByMacd(data, sellThreshold, buyThreshold)\n7CHm module"]
    C --> D["Group runs by MACD sign"]
    D --> E["Find peak abs(MACD) per run"]
    E --> F["Mark crossing point as txnType buy/sell"]
    F --> G["indexData[date].txnType annotated"]
```

**Signal usage in strategy:**

| MACD `txnType` | Strategy action |
|----------------|-----------------|
| `"sell"` | Triggers stop-profit sell if `sellMacdPoint` is configured |
| `"buy"` | Triggers repurchase (补仓) from `leftAmount` if `buyMacdPoint` is configured |

The repurchase logic in `onEachDay` (`QeBL` module):
- Checks `indexData[date].txnType === "buy"`
- Buys `buyAmountPercent` of `leftAmount` when ≤ 100, otherwise buys `buyAmountPercent` yuan directly
- Calls `InvestmentStrategy.buy(amount, date)`

Parameters:
- `buyMacdPoint`: Threshold percentage for buy signal detection (0–100%)
- `sellMacdPoint`: Threshold percentage for sell signal detection (0–100%)
- `buyAmountPercent`: Percentage of remaining cash to deploy on a buy signal

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

## Strategy Comparison System

The comparison system is implemented in the `EtUQ` (`CompareSearchForm`/`CompareForm`) and `Pdyw` (`CompareChart`) webpack modules. Saved strategy configurations are persisted in `localStorage` via `allSavedCondition` (from the `YTim` module), and the `CompareForm` renders checkboxes for each saved entry.

**Comparison flow:**

```mermaid
flowchart TD
    A["CompareForm (EtUQ module)"] --> B["Select saved strategies\nfrom allSavedCondition (YTim module)"]
    A --> C["Select metrics from keyTextMap (sn++ module)"]
    A --> D["Select date range"]
    B & C & D --> E["CompareChart (Pdyw module)"]
    E --> F["CommonFundLine (6N5B module)\nOne line chart per selected metric"]
    E --> G["ComparePosition (QxXQ module)\nBar charts for position efficiency"]
    G --> G1["avgPos vs maxPos grouped bar"]
    G --> G2["profitPerInvest bar"]
    G --> G3["profitAmountPerPos bar"]
```

Available metrics in `keyTextMap` (`sn++` module):

| Key | Meaning |
|-----|---------|
| `totalAmount` | Total assets (cash + fund) |
| `leftAmount` | Uninvested cash |
| `profitRate` | Current position profit rate |
| `profit` | Current position profit amount |
| `fundAmount` | Market value of fund holdings |
| `fundGrowthRate` | Raw fund NAV growth from start |
| `maxPrincipal` | Peak amount invested |
| `accumulatedProfit` | Realized + unrealized net gain |
| `totalProfitRate` | `accumulatedProfit / maxPrincipal` |
| `position` | Fund as % of total assets |

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

## Performance Visualization

All charts are rendered using the AntV G2 charting library (imported as `yP6+` in the bundles). Each chart component corresponds to a named webpack module.

**Visualization components and their data bindings:**

```mermaid
flowchart TD
    subgraph FundChart["FundChart (sn++ module)"]
        FVC["FundValChart\nLines: date*fundGrowthRate\ndate*profitRate\ndate*totalProfitRate\nPoints: txnType (fixedBuy/buy/sell)"]
        TAC["TotalAmountChart (PmdP module)\nLines: date*totalAmount\ndate*leftAmount\ndate*fundAmount"]
        RC["RateChart (Cvqf module)\nLine: date*accumulatedProfit"]
        MC["MACDChart (9dBp module)\nLine: date*val (index)\nHistogram: date*macd\nTime slider via DataSet"]
    end
```

### Fund Performance Trend (FundValChart)

`FundValChart` renders three overlaid lines plus transaction point markers:

| Series | Binding | Meaning |
|--------|---------|---------|
| Line 1 | `date * fundGrowthRate` | Raw NAV growth since start |
| Line 2 | `date * profitRate` | Current holding profit rate |
| Line 3 | `date * totalProfitRate` | Cumulative profit rate (`accumulatedProfit / maxPrincipal`) |
| Points | `txnType` | `fixedBuy`, `buy`, or `sell` markers |

The subtitle displays both `annualizedRate().fundGrowth` and `annualizedRate().totalProfit`.

### Asset Growth Chart (TotalAmountChart)

`TotalAmountChart` (`PmdP` module) shows `totalAmount`, `leftAmount`, and `fundAmount` with a shared Y-axis scale computed from the min/max across all three series.

### Accumulated Profit Trend (RateChart)

`RateChart` (`Cvqf` module) shows `accumulatedProfit` over time, useful for identifying the `maxAccumulatedProfit` peak visually.

### MACD Reference Chart (MACDChart)

`MACDChart` (`9dBp` module) renders:
- Index value as a line (`date * val`)
- MACD histogram (`date * macd`)
- An interactive time-range slider using `DataSet` view filtering

The slider defaults to showing the most recent year of data.

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

## Strategy Execution Pipeline

The `createInvestStragegy` method in the `QeBL` module orchestrates the full execution pipeline:

**Full strategy execution flow:**

```mermaid
sequenceDiagram
    participant Form["SearchForm (hQqI module)"]
    participant Page["QeBL component\ncreatInvestStragegy"]
    participant APIs["7CHm module\ngetFundData / getIndexFundData"]
    participant IS["InvestmentStrategy\n(I4l8 module)"]
    participant Charts["FundChart (sn++ module)"]

    Form->>Page: "getFundData(formParams)"
    Page->>APIs: "Promise.all([getFundData, getIndexFundData(ShangZheng), getIndexFundData(referIndex)])"
    APIs-->>Page: "[fundJson, szData, indexData]"
    Page->>APIs: "txnByMacd(indexData, sellMacdPoint, buyMacdPoint)"
    Page->>IS: "new InvestmentStrategy({totalAmount, salary, fundJson, onEachDay})"
    Page->>IS: "buy(purchasedFundAmount, dateRange[0])"
    Page->>IS: "fixedInvest({fixedInvestment, range})"
    note over IS: "Iterates every day in range\nCalls onEachDay each day\nStop-profit + repurchase logic fires"
    IS-->>Page: "strategy.data (InvestDateSnapshot[])"
    Page->>Charts: "setState({fundData: strategy.data})"
    Charts-->>Form: "Render FundValChart, TotalAmountChart, RateChart, MACDChart"
```

Form input parameters consumed by `createInvestStragegy`:

| Parameter | Role |
|-----------|------|
| `totalAmount` | Initial total cash budget |
| `purchasedFundAmount` | Pre-existing fund holding to seed with |
| `salary` | Monthly salary credit added on the 1st of each month |
| `fundId` | EastMoney fund code for NAV data |
| `dateRange` | `[startDate, endDate]` for simulation |
| `period` | `[periodType, dateOrWeek]` for fixed investment schedule |
| `fixedAmount` | Amount to invest each period |
| `fundPosition` | Stop-profit position threshold (%) |
| `shCompositeIndex` | Shanghai index threshold |
| `profitRate` | Minimum profit rate to trigger stop-profit |
| `sellAtTop` | Whether to require profit peak for selling |
| `sellMacdPoint` | MACD threshold for sell signals |
| `sellNum` + `sellUnit` | Sell amount and unit |
| `buyMacdPoint` | MACD threshold for repurchase signals |
| `buyAmountPercent` | % of cash to deploy on repurchase signal |
| `referIndex` | Secondary index code (default: `1.000001` Shanghai Composite) |

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

## Strategy Comparison Metrics

Computed by `CompareChart` (`Pdyw` module) and rendered by `ComparePosition` (`QxXQ` module):

| Metric | Property Key | Calculation |
|--------|-------------|-------------|
| Average position | `avgPos` | Mean of `position` across all days |
| Maximum position | `maxPos` | Peak `position` value |
| Profit per investment | `profitPerInvest` | `finalTotalProfitRate / avgPos` |
| Profit amount per position | `profitAmountPerPos` | `finalAccumulatedProfit / maxPos` |
| Annualized return | via `annualizedRate()` | `(1 + finalRate)^(1/years) - 1` |

`ComparePosition` renders three grouped bar charts: avg/max position comparison, profit-per-investment, and profit-amount-per-position. This makes capital efficiency differences between strategies immediately visible.

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

## EastMoney JSONP Data Sources

All data is fetched via `window["getJSONP"]` (injected at page load). There is no server-side proxy; requests go directly from the browser to EastMoney domains. The `7CHm` webpack module contains all data-fetching functions.

**Data source map:**

```mermaid
flowchart TD
    subgraph Module["7CHm module (web/fund/2.async.js)"]
        GFD["getFundData(code, dateRange)"]
        GIFD["getIndexFundData({code, range})"]
        SI["searchIndex(keyword)"]
        GFI["getFundInfo(keyword)"]
    end

    GFD -->|"JSONP"| E1["fund.eastmoney.com/pingzhongdata/{code}.js\nExposes: window.Data_netWorthTrend\nFields: x (timestamp ms), y (NAV), unitMoney (dividend)"]
    GIFD -->|"JSONP"| E2["60.push2his.eastmoney.com/api/qt/stock/kline/get\nParams: secid, beg, end, klt=101\nFields: date,open,close,high,low,vol,amount (CSV)"]
    SI -->|"JSONP"| E3["searchapi.eastmoney.com/api/suggest/get\nFilter: Classify=='Index'\nReturns: Code, Name, QuoteID"]
    GFI -->|"JSONP"| E4["fundsuggest.eastmoney.com/FundSearch/api/FundSearchAPI.ashx\nReturns: CODE, NAME"]
```

### getFundData

- Fetches `window.Data_netWorthTrend` after loading the JSONP script.
- Slices the result to the requested date range length.
- Returns `{all: {date → {date, val, bonus}}, bonus: {date → bonusRecord}}`.
- `unitMoney` strings starting with "拆分" set `isBonusPortion = true` (share splits vs cash dividends).

### getIndexFundData

- Fetches OHLCV data from the kline API. Each row is a comma-separated string; field index 2 is the closing price (`val`).
- Results are merged with any previously cached data in `localStorage` (key = `code`).
- After merging and sorting by date, `calcMACD` is applied to annotate all records.
- Returns a filtered map covering only the requested date range (plus one extra buffer day).

### Caching Behavior

Index data is cached in `localStorage` by `secid` code. On subsequent requests, only the missing date range is fetched and merged. Fund NAV data is **not** cached; it is always re-fetched.

Sources: [web/fund/2.async.js](), [web/fund/3.async.js]()

## Conclusion

The Fund Investment Strategies system provides a powerful framework for developing, testing, and comparing mutual fund investment approaches. By combining fixed investment plans with technical indicators and stop-profit rules, users can create sophisticated strategies tailored to different market conditions and investment goals.

The system's visualization tools and comparison metrics make it easy to evaluate strategy performance and identify the most effective approaches for long-term investing.

---

# Page: Strategy Development Guide

# Strategy Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/tagging.yml](.github/workflows/tagging.yml)
- [pyfunds/README.md](pyfunds/README.md)
- [pytrader/README.md](pytrader/README.md)
- [pytrader/analyser/model_test.py](pytrader/analyser/model_test.py)
- [pytrader/easyquant/context.py](pytrader/easyquant/context.py)
- [pytrader/easyquant/easydealutils/time.py](pytrader/easyquant/easydealutils/time.py)
- [pytrader/easyquant/main_engine.py](pytrader/easyquant/main_engine.py)
- [pytrader/test_backtrade.py](pytrader/test_backtrade.py)
- [pytrader/test_trader.py](pytrader/test_trader.py)
- [qbot/README.md](qbot/README.md)
- [scripts/collect_info.py](scripts/collect_info.py)
- [scripts/get_data.py](scripts/get_data.py)
- [tests/test_trade.py](tests/test_trade.py)

</details>



This page explains how to implement a custom trading strategy within the `easyquant` framework, covering the `StrategyTemplate` contract, the `Context` API, and how to register a strategy with `MainEngine`. For descriptions of the built-in strategies that ship with Qbot, see the Classic Strategies ([4.1](#4.1)), AI Strategies ([4.2](#4.2)), and Fund Strategies ([4.3](#4.3)) pages. For the trading engine internals that execute your strategy at runtime, see Trading Engines & Brokers ([5.2](#5.2)).

---

## Overview of the Strategy Contract

Every strategy in the `easyquant` framework is a Python class named `Strategy` that inherits from `StrategyTemplate`. It must be placed as a `.py` file inside the `strategies/` directory so that `MainEngine.load_strategy()` can discover and load it.

At runtime, the strategy is instantiated and two of its methods are registered with the event bus:

| Method | Registered to | Called when |
|---|---|---|
| `run(event)` | `QuotationEngine.EventType` | New market data (bar) arrives |
| `clock(event)` | `ClockEngine.EventType` | Each clock tick fires |

Within `run()`, the framework typically calls the user-facing `on_bar(context, data)` method. The `init()` method is called at construction and is where you register which stock codes the quotation engine should stream.

Sources: [pytrader/README.md:17-46](), [pytrader/easyquant/main_engine.py:175-192]()

---

## Strategy Lifecycle

**Strategy Lifecycle Diagram**

```mermaid
sequenceDiagram
    participant ME as "MainEngine"
    participant LS as "load_strategy()"
    participant SF as "strategies/*.py"
    participant ST as "Strategy (instance)"
    participant EE as "EventEngine"
    participant QE as "QuotationEngine"

    ME->>LS: "load_strategy(names=None)"
    LS->>SF: "importlib.import_module(strategy_module)"
    SF-->>LS: "Strategy class"
    LS->>ST: "Strategy(user, log_handler, main_engine)"
    ST->>ST: "init() → quotation_engine.watch(stock_code)"
    LS->>EE: "register(QuotationEngine.EventType, strategy.run)"
    LS->>EE: "register(ClockEngine.EventType, strategy.clock)"
    QE->>EE: "QuotationEvent (new bar)"
    EE->>ST: "strategy.run(event)"
    ST->>ST: "on_bar(context, data)"
```

Sources: [pytrader/easyquant/main_engine.py:123-173](), [pytrader/easyquant/main_engine.py:175-192](), [pytrader/easyquant/main_engine.py:193-208]()

---

## Writing a Strategy

### File and Class Layout

Create a file `strategies/my_strategy.py`. The file must define a class named exactly `Strategy`.

```
strategies/
    my_strategy.py     ← your file
    CCI.py             ← example built-in
    bigger_than_ema_bt.py
    ...
```

The expected class skeleton, inferred from the framework contract, is:

```
class Strategy(StrategyTemplate):
    name = "my_strategy"          # unique identifier
    watch_stocks = ["000001"]     # stock codes to subscribe to

    def init(self):
        ...

    def on_bar(self, context, data):
        ...

    def clock(self, event):
        ...

    def shutdown(self):
        ...
```

Sources: [pytrader/README.md:17-46](), [pytrader/easyquant/main_engine.py:163-173]()

### The `init()` Method

`init()` is called once during instantiation. Its primary responsibility is to tell the `QuotationEngine` which stock codes to stream by calling `self.quotation_engine.watch(stock_code)` for each code you want to receive bars for.

```
def init(self):
    for stock_code in self.watch_stocks:
        self.quotation_engine.watch(stock_code)
```

Sources: [pytrader/README.md:24-32]()

### The `on_bar()` Method

`on_bar()` is invoked each time a new bar arrives for any watched stock. Its signature is:

```
def on_bar(self, context: Context, data: Dict[str, DataFrame]):
    ...
```

- **`context`** — a `Context` instance exposing market data fetching, technical indicators, and order placement. See the Context API section below.
- **`data`** — a dictionary keyed by stock code. Each value is a `DataFrame` representing the most recent bar pushed by the quotation engine.

Sources: [pytrader/README.md:33-46](), [pytrader/easyquant/context.py:1-30]()

### The `clock()` Method

`clock(event)` fires on every `ClockEngine` tick. Use it for time-based logic such as placing orders at a specific time of day or checking whether the market is about to close.

The time utility functions in [pytrader/easyquant/easydealutils/time.py]() are useful here:

| Function | Description |
|---|---|
| `is_trade_date(now_time)` | Returns `True` if `now_time` is a Chinese A-share trading day |
| `is_tradetime(now_time)` | Returns `True` if `now_time` falls within a trading session |
| `is_closing(now_time)` | Returns `True` if market is in the closing window (14:54:30–15:00:00) |
| `is_pause(now_time)` | Returns `True` during the midday break (11:30–12:59:30) |

Trading sessions are defined by `OPEN_TIME` in [pytrader/easyquant/easydealutils/time.py:57-60]():

| Session | Start | End |
|---|---|---|
| Morning | 09:15:00 | 11:30:00 |
| Afternoon | 13:00:00 | 15:00:00 |

Sources: [pytrader/easyquant/easydealutils/time.py:30-113]()

### The `shutdown()` Method

`shutdown()` is called when the engine is stopping (e.g. on SIGINT or SIGTERM). Override it to release resources, flush logs, or cancel open orders. [pytrader/easyquant/main_engine.py:265-269]()

---

## Context API Reference

The `Context` class ([pytrader/easyquant/context.py]()) is the primary tool available inside `on_bar()` and `clock()`. It wraps both the quotation source and the broker connection.

**Context API Diagram**

```mermaid
graph TD
    ST["Strategy.on_bar(context, data)"]

    subgraph DataFetching["Data Fetching"]
        FB["context.fetch_bars(stock_code, max_num, unit, fields, end_dt)"]
        FMB["context.fetch_minute_bars(stock_code, minute, max_num)"]
    end

    subgraph Indicators["Technical Indicators"]
        CCI["context.calculate_cci(df, time_period)"]
        RSI["context.calculate_rsi(df, time_period)"]
        MCCI["context.calculate_minute_cci(stock_code, minute, max_num, time_period)"]
        MRSI["context.calculate_minute_rsi(stock_code, minute, max_num, time_period)"]
    end

    subgraph AccountInfo["Account State"]
        BAL["context.balance → List[Balance]"]
        POS["context.position → List[Position]"]
        ENT["context.entrust → List[Entrust]"]
        DEAL["context.current_deal → List[Deal]"]
    end

    subgraph Orders["Order Placement"]
        BUY["context.buy(security, price, amount, volume, entrust_prop)"]
        SELL["context.sell(security, price, amount, volume, entrust_prop)"]
    end

    ST --> DataFetching
    ST --> Indicators
    ST --> AccountInfo
    ST --> Orders
    FB --> FMB
    FMB --> CCI
    FMB --> RSI
```

Sources: [pytrader/easyquant/context.py:36-174]()

### Data Fetching Methods

| Method | Key Parameters | Returns |
|---|---|---|
| `fetch_bars(stock_code, max_num=120, unit='1d', fields=[...], end_dt=None)` | `unit`: `'1m'`, `'5m'`, `'15m'`, `'30m'`, `'60m'`, `'120m'`, `'1d'`, `'1w'`, `'1M'` | `DataFrame` |
| `fetch_minute_bars(stock_code, minute=5, max_num=80)` | `minute`: bar period in minutes | `DataFrame` |

Sources: [pytrader/easyquant/context.py:36-71]()

### Indicator Methods

| Method | Description |
|---|---|
| `calculate_cci(df, time_period=14)` | CCI from an existing bar DataFrame |
| `calculate_rsi(df, time_period=6)` | RSI from an existing bar DataFrame |
| `calculate_minute_cci(stock_code, minute=5, max_num=80, time_period=14)` | Fetches minute bars internally and returns CCI |
| `calculate_minute_rsi(stock_code, minute=5, max_num=80, time_period=6)` | Fetches minute bars internally and returns RSI |

Both `calculate_cci` and `calculate_rsi` delegate to TA-Lib functions `CCI` and `RSI` internally.

Sources: [pytrader/easyquant/context.py:73-123]()

### Order Placement

Both `buy()` and `sell()` delegate to the underlying `WebTrader` broker object stored in `context.user`.

```
context.buy(security, price=0, amount=0, volume=0, entrust_prop=0)
context.sell(security, price=0, amount=0, volume=0, entrust_prop=0)
```

- **`security`** — stock code string (e.g. `"000001"`)
- **`price`** — limit price; if zero, behavior depends on broker
- **`amount`** — number of shares
- **`volume`** — total value in CNY; used when `price` is zero to derive share count

Sources: [pytrader/easyquant/context.py:143-173]()

---

## Connecting to MainEngine

### Dynamic Loading (Live Trading)

`MainEngine.load_strategy()` scans the `strategies/` folder, imports every `.py` file (except `__init__.py`), and instantiates the `Strategy` class found in each. Registration with the event bus happens automatically via `strategy_listen_event()`.

```
m = easyquant.MainEngine(broker, need_data, quotation="online", bar_type="1m", ...)
m.is_watch_strategy = True   # auto-reload on file change (dev mode only)
m.load_strategy()            # loads all strategies in strategies/
m.start()
```

To load only specific strategies by name, pass a list of `Strategy.name` values:

```
m.load_strategy(names=["my_strategy"])
```

Setting `m.is_watch_strategy = True` enables a background thread that polls for file modification times and reloads changed strategy files automatically. This is not recommended for production use.

Sources: [pytrader/easyquant/main_engine.py:193-216](), [tests/test_trade.py:27-37](), [pytrader/test_trader.py:20-30]()

### Manual Instantiation (Backtest)

For backtesting, you can bypass `load_strategy()` and instantiate your strategy class directly:

```
from strategies.CCI import Strategy
strategy = Strategy(user=m.user, log_handler=log_handler, main_engine=m)
m.start_mock(mock_start_dt, mock_end_dt, strategy)
```

See [pytrader/test_backtrade.py]() for a complete example using `BackTestEngine`.

Sources: [pytrader/README.md:84-124](), [pytrader/test_backtrade.py:1-35]()

---

## Full Strategy Loading Flow

**MainEngine.load_strategy() Internals**

```mermaid
flowchart TD
    A["MainEngine.load_strategy(names)"]
    B["os.listdir('strategies/')"]
    C["filter .py files, exclude __init__.py"]
    D["load(names, strategy_file)"]
    E{"mtime changed?"}
    F["importlib.import_module(strategy_module_name)"]
    G["getattr(module, 'Strategy')"]
    H{"name in names?"}
    I["Strategy(user, log_handler, main_engine)"]
    J["strategy_listen_event(strategy, 'listen')"]
    K["EventEngine.register(QuotationEngine.EventType, strategy.run)"]
    L["EventEngine.register(ClockEngine.EventType, strategy.clock)"]
    M["skip (no change)"]

    A --> B --> C --> D
    D --> E
    E -->|"no"| M
    E -->|"yes"| F --> G --> H
    H -->|"no"| M
    H -->|"yes"| I --> J
    J --> K
    J --> L
```

Sources: [pytrader/easyquant/main_engine.py:123-208]()

---

## Minimal Example

The following illustrates the complete structure of a working strategy. Do not copy as-is; use it as a reference skeleton.

**File:** `strategies/ema_cross.py`

```
from typing import Dict
from pandas import DataFrame
from easyquant import StrategyTemplate
from easyquant.context import Context
from easyquant.easydealutils.time import is_tradetime

class Strategy(StrategyTemplate):
    name = "ema_cross"
    watch_stocks = ["000001", "600036"]

    def init(self):
        for code in self.watch_stocks:
            self.quotation_engine.watch(code)

    def on_bar(self, context: Context, data: Dict[str, DataFrame]):
        for code in self.watch_stocks:
            bars = context.fetch_bars(code, max_num=60, unit="5m")
            rsi = context.calculate_rsi(bars, time_period=6)
            last_rsi = rsi.iloc[-1]

            positions = context.position
            held = any(p.stock_code == code for p in positions)

            if last_rsi < 30 and not held:
                context.buy(code, price=bars.close.iloc[-1], amount=100)
            elif last_rsi > 70 and held:
                context.sell(code, price=bars.close.iloc[-1], amount=100)

    def clock(self, event):
        pass

    def shutdown(self):
        pass
```

**Launch script (live trading):**

```
import easyquant
from easyquant import DefaultLogHandler

log_handler = DefaultLogHandler(name="ema_cross", log_type="file", filepath="logs.log")
m = easyquant.MainEngine(
    broker="eastmoney",
    need_data="account.json",
    quotation="online",
    bar_type="5m",
    log_handler=log_handler,
)
m.load_strategy(names=["ema_cross"])
m.start()
```

Sources: [pytrader/README.md:50-82](), [tests/test_trade.py:27-37](), [pytrader/easyquant/context.py:108-173]()

---

## Checklist

| Requirement | Detail |
|---|---|
| File location | `strategies/<name>.py` inside the working directory |
| Class name | Must be exactly `Strategy` |
| `name` attribute | Unique string; used by `load_strategy(names=[...])` filter |
| `init()` | Must call `self.quotation_engine.watch(code)` for each stock |
| `on_bar(context, data)` | Main signal logic; `data` keys are stock code strings |
| `clock(event)` | Time-based logic; use `is_tradetime()` guards |
| `shutdown()` | Clean up resources on engine stop |
| Broker account | `account.json` must exist when using a real broker |

---

# Page: Automated Trading

# Automated Trading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/run_all.sh](.github/scripts/run_all.sh)
- [.github/scripts/update_national_holiday.sh](.github/scripts/update_national_holiday.sh)
- [.github/workflows/auto-trade.yml](.github/workflows/auto-trade.yml)
- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [pytrader/.gitignore](pytrader/.gitignore)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [requirements.txt](requirements.txt)
- [web/css/style.css](web/css/style.css)
- [web/js/handle.js](web/js/handle.js)
- [web/src/static/logo.ico](web/src/static/logo.ico)

</details>



This document provides a technical overview of Qbot's automated trading system architecture, including signal generation, trade execution, scheduling, and notification mechanisms. For information about specific trading strategy implementations, see [Trading Strategies](4), and for details on strategy testing, see [Backtesting Interface](3.1).

## System Overview

Qbot's automated trading system enables unattended trading based on pre-defined strategies and schedules. The system consists of several key components that work together to monitor markets, generate signals, make trading decisions, and execute trades automatically.

### Automated Trading Architecture

```mermaid
flowchart TD
    subgraph "Signal Generation"
        A1["MarketDataAcquisition"]
        A2["TechnicalIndicators"]
        A3["MLAIPrediction"]
        A1 --> A2
        A1 --> A3
        A2 --> A4["SignalGeneration"]
        A3 --> A4
    end
    
    subgraph "Decision Making"
        B1["cal_fusion_result()"]
        B2["TradingDecision"]
        A4 --> B1
        B1 --> B2
    end
    
    subgraph "Execution"
        C1["OrderManagement"]
        C2["TradeExecution"]
        B2 --> C1
        C1 --> C2
    end
    
    subgraph "Notifications"
        D1["send_signal_message_screen()"]
        D2["send_signal_sounds()"]
        D3["plivo/action-sms"]
        C2 --> D1
        C2 --> D2
        C2 --> D3
    end
    
    subgraph "Scheduling"
        E1["auto-trade.yml"]
        E2["run_all.sh"]
        E3["national_holidays.csv"]
        E1 --> C1
        E2 --> E1
        E3 --> E2
    end
```

Sources: [qbot_main.py:124-313](), [.github/workflows/auto-trade.yml:1-60](), [.github/scripts/run_all.sh:1-58]()

## Signal Generation and Decision Making

Qbot generates trading signals through technical analysis indicators and machine learning predictions. It then combines these signals through a weighted fusion mechanism to make trading decisions.

### Technical Indicators

```mermaid
flowchart LR
    A["Stock Price Data"] --> B1["BIAS Calculation"]
    A --> B2["Moving Average Calculation"]
    A --> B3["KDJ Calculation"]
    A --> B4["RSI Calculation"]
    A --> B5["Bollinger Bands Calculation"]
    A --> B6["LSTM Prediction"]
    
    B1 --> C1["BIAS Signal"]
    B2 --> C2["MA Signal"]
    B3 --> C3["KDJ Signal"]
    B4 --> C4["RSI Signal"]
    B5 --> C5["BOLL Signal"]
    B6 --> C6["LSTM Signal"]
    
    C1 --> D["Signal Fusion"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
    
    D --> E["Trading Decision"]
```

Qbot calculates the following technical indicators for signal generation:

| Indicator | Buy Signal | Sell Signal | Implementation | Weight |
|-----------|------------|-------------|----------------|--------|
| BIAS | BIAS1 > BIAS2 and BIAS1 > BIAS3 | BIAS1 < BIAS2 and BIAS1 < BIAS3 | [qbot_main.py:194-204]() | 0.1 |
| Moving Averages | MA5 > MA10 and MA5 > MA20 | MA5 < MA10 and MA5 < MA20 | [qbot_main.py:208-219]() | 0.1 |
| KDJ | K line crosses above D line and K < 80 | K line crosses below D line | [qbot_main.py:222-230]() | 0.2 |
| RSI | RSI > 80 | RSI < 20 | [qbot_main.py:232-239]() | 0.15 |
| Bollinger Bands | Price < Lower Band | Price > Upper Band | [qbot_main.py:242-251]() | 0.25 |
| LSTM | Current price < predicted price | Not implemented | [qbot_main.py:257-265]() | 0.1 |
| MACD | MACD line crosses above signal line | MACD line crosses below signal line | Not shown in provided code | 0.2 |

Sources: [qbot_main.py:157-265](), [qbot_main.py:79]()

### Signal Fusion Mechanism

```mermaid
flowchart LR
    subgraph "Technical Indicators"
        A1["BIAS"]
        A2["Moving Averages"]
        A3["Bollinger Bands"]
        A4["RSI"]
        A5["KDJ"]
        A6["MACD"]
        A7["LSTM Prediction"]
    end
    
    subgraph "Weighted Signals"
        B1["BIAS (0.1)"]
        B2["MA (0.1)"]
        B3["BOLL (0.25)"]
        B4["RSI (0.15)"]
        B5["KDJ (0.2)"]
        B6["MACD (0.2)"]
        B7["LSTM (0.1)"]
        A1 --> B1
        A2 --> B2
        A3 --> B3
        A4 --> B4
        A5 --> B5
        A6 --> B6
        A7 --> B7
    end
    
    subgraph "Decision"
        C1["Signal Fusion"]
        C2{"Threshold Check"}
        C3["Buy Decision"]
        C4["Sell Decision"]
        C5["Hold Decision"]
        B1 --> C1
        B2 --> C1
        B3 --> C1
        B4 --> C1
        B5 --> C1
        B6 --> C1
        B7 --> C1
        C1 --> C2
        C2 -->|"Above Buy Threshold"| C3
        C2 -->|"Above Sell Threshold"| C4
        C2 -->|"Neither"| C5
    end
```

Qbot uses a weighted approach for signal fusion, implemented in the `cal_fusion_result` function. Each strategy is assigned a weight in the `default_weights` dictionary, and the final decision is made by comparing the combined weight against a threshold.

```python
default_weights = {"BIAS": 0.1, "KDJ": 0.2, "RSI": 0.15, "BOLL": 0.25, "MACD": 0.2, "LSTM": 0.1}
```

Sources: [qbot_main.py:79](), [qbot_main.py:105-118](), [qbot_main.py:267-274]()

## Trading Execution Modes

Qbot supports two main execution modes: local execution and automated execution via GitHub Actions.

### Local Execution

In local execution mode, `qbot_main.py` continuously runs in a loop:
1. Fetches real-time stock data via Tushare API
2. Calculates technical indicators
3. Generates buy/sell signals for each indicator
4. Performs signal fusion to determine the final action
5. Executes trades based on the decision
6. Sends notifications
7. Updates visualization
8. Pauses and repeats

The main trading logic is implemented in the while loop from lines 124-313 in `qbot_main.py`.

```mermaid
sequenceDiagram
    participant Main as "qbot_main.py"
    participant API as "Tushare API"
    participant Indicators as "Technical Indicators"
    participant Fusion as "cal_fusion_result()"
    participant Execution as "Order Execution"
    participant Notify as "Notification System"
    
    loop Trading Loop
        Main->>API: Fetch real-time data
        API-->>Main: Return stock data
        Main->>Indicators: Calculate indicators (BIAS, MA, KDJ, RSI, BOLL)
        Indicators-->>Main: Return indicator signals
        Main->>Fusion: Combine signals with weights
        Fusion-->>Main: Return final decision
        alt Buy Signal
            Main->>Execution: Execute buy order
            Main->>Notify: Send buy notification
        else Sell Signal
            Main->>Execution: Execute sell order
            Main->>Notify: Send sell notification
        else Hold
            Main->>Main: No action
        end
        Main->>Main: Wait for next cycle
    end
```

Sources: [qbot_main.py:124-313]()

### Automated Execution via GitHub Actions

```mermaid
flowchart TD
    A["GitHub Repository"] --> B["auto-trade.yml Workflow"]
    B --> C["Scheduled Triggers"]
    C --> D["run_all.sh Script"]
    D --> E1["bigger_than_ema_bt.py"]
    D --> E2["boll_strategy_bt.py"]
    D --> E3["qbot_main.py"]
    E1 --> F["Trading Decisions"]
    E2 --> F
    E3 --> F
    F --> G["SMS Notification"]
    
    H["Trading Calendar"] --> C
    I["national_holidays.csv"] --> H
    J["update_national_holiday.sh"] --> I
```

For fully automated trading, Qbot leverages GitHub Actions with the following schedule:
- At minute 1 of every hour (`cron: '01 * * * *'`)
- At 9:25 AM and 1:25 PM on Monday to Friday (`cron: '25 9,13 * * 1,5'`)
- At 1:00 PM and 3:00 PM on Monday to Friday (`cron: '00 13,15 * * 1,5'`)

The system is configured to skip executions on weekends and national holidays through conditional checks in the workflow:

```yaml
- name: Not on weekend
  if: github.event.schedule != '30 5 * * 0,6'
  run: echo "This step will be skipped on weekend"
- name: Not on national holiday
  if: github.event.schedule != '30 5 * * 0,6'
  run: echo "This step will be skipped on weekend"
```

Sources: [.github/workflows/auto-trade.yml:16-44](), [.github/scripts/run_all.sh:39-43](), [.github/scripts/update_national_holiday.sh:16-37]()

## Notification System

Qbot implements a multi-channel notification system to alert users about trading signals and executed trades.

### Notification Architecture

```mermaid
flowchart TD
    A["Trading Signal"] --> B["Notification Router"]
    B --> C1["Desktop Notifications"]
    B --> C2["Sound Alerts"]
    B --> C3["SMS Notifications"]
    
    subgraph "Desktop Notifications"
        C1 --> D1["pync.notify()"]
        D1 --> E1["macOS Notification Center"]
    end
    
    subgraph "Sound Alerts"
        C2 --> D2["send_signal_sounds()"]
        D2 --> E2["OS Sound System"]
    end
    
    subgraph "SMS Notifications"
        C3 --> D3["plivo/action-sms"]
        D3 --> E3["Mobile Phone"]
    end
```

### Desktop Notifications

Desktop notifications are implemented using the `pync` library for macOS. When a trading signal is generated, a notification appears with the stock name, current price, and signal type.

```python
def send_signal_message_screen(symbol, price, type=default):
    pync.notify(
        f'{symbol}当前价格为{price}',
        title=f'Qbot - {symbol}{type}',
        open="https://ufund-me.github.io/",
        appIcon="./qbot/gui/imgs/logo.ico",
    )
```

Sources: [qbot_main.py:55-61](), [utils/push_local_sigal.py:32-38]()

### Sound Alerts

Sound alerts play when buy or sell signals are generated, providing audible notifications:

```python
def send_signal_sounds(type="buy"):
    if type == "buy":
        # if linux
        # os.system('play ./qbot/asserts/statics/sounds/alert-bells.wav')
        # if MacOs
        os.system(f"afplay {sounds_file}")
    elif type == "sell":
        os.system(f"afplay {sounds_file}")
```

Sources: [qbot_main.py:46-53](), [utils/push_local_sigal.py:23-30]()

### SMS Notifications

For automated trading via GitHub Actions, SMS notifications can be sent using the Plivo service:

```yaml
- name: 'Sending SMS Notification'
  uses: plivo/action-sms@v1
  with:
    fromPhoneNumber: ${{ secrets.FROM_NUMBER }}
    toPhoneNumber: ${{ secrets.TO_NUMBER }}
    message: '💡There has been new release to ${{ github.repository }}'
  env:
    PLIVO_AUTH_ID: ${{ secrets.PLIVO_AUTH_ID }}
    PLIVO_AUTH_TOKEN: ${{ secrets.PLIVO_AUTH_TOKEN }}
```

Sources: [.github/workflows/auto-trade.yml:51-59]()

## Configuration

Users can customize the trading system through several configuration parameters:

### Trading Parameters

Key parameters in `qbot_main.py` include:

| Parameter | Description | Default Value | Purpose |
|-----------|-------------|---------------|---------|
| `stocks_pool` | List of stocks to monitor | [{"code": "sz000063", "name": "中兴通讯", "min_threshold": "26", "max_threshold": "38"}, ...] | Defines trading universe |
| `ma_short`, `ma_mid`, `ma_long` | Moving average periods | 5, 10, 20 | Used for MA crossover signals |
| `boll_period` | Bollinger Bands period | 20 | Used for volatility-based signals |
| `default_weights` | Signal weights for fusion | {"BIAS": 0.1, "KDJ": 0.2, "RSI": 0.15, "BOLL": 0.25, "MACD": 0.2, "LSTM": 0.1} | Determines importance of each signal |

The weights in `default_weights` are particularly important as they control how much influence each technical indicator has on the final trading decision. Adjusting these weights allows for customization of the trading strategy without modifying the underlying code.

Sources: [qbot_main.py:65-80]()

### Broker Settings

Trading account parameters:

```python
broker_config = [{"setcash": 100000, "ballance": 100000, "stake": 100, "commission": 0.0005}]
```

- `setcash`: Initial capital (100,000)
- `stake`: Order size (100 shares per trade)
- `commission`: Commission rate (0.05%)

Sources: [qbot_main.py:80-86]()

## Trading Schedule Management

Qbot includes tools to manage trading schedules and avoid trading on non-market days:

```mermaid
flowchart LR
    A["national_holidays.csv"] --> B["update_national_holiday.sh"]
    B --> C["parse_holiday()"]
    C --> D["Update auto-trade.yml"]
    D --> E["Skip Trading on Holidays"]
```

The `update_national_holiday.sh` script reads holiday data from a CSV file and updates the GitHub Actions workflow to skip execution on these days. The script uses `parse_holiday()` function to extract holiday dates and format them as cron expressions:

```bash
function parse_holiday() {
  local cron_items=()
  cron_items+=("$(grep '2022' "${_file}" | awk -F ',' '{print $3, $4}' | awk -F '-' '{print $3, $2, $1, $4}' | awk -F ' ' '{print 00, 9, $4, $2}')" + " *")
  cron_items+=("$(grep '2022' "${_file}" | awk -F ',' '{print $3, $4}' | awk -F '-' '{print $3, $2, $1, $4}' | awk -F ' ' '{print 00, 9, $3, $1}')" + " *")

  line=$(grep -n "cron" "${TOP_DIR}/.github/workflows/auto_trade.yml" | cut -d ":" -f 1)
  echo "${line}"

  for cron_item in "${cron_items[@]}"; do
    sed -i "${line}c     - cron: '${cron_item}' " "${TOP_DIR}/.github/workflows/auto_trade.yml"
  done
}
```

Sources: [.github/scripts/update_national_holiday.sh:16-37](), [.github/workflows/auto-trade.yml:39-44](), [qbot/config/national_holidays.csv]()

## Risk Management

Qbot implements basic risk management, such as stopping trading when losses exceed a certain threshold:

```python
if broker_config[0]["ballance"] < broker_config[0]["ballance"] * 0.16:
    print("⚠️ 亏损大于 16%，停止交易程序。")
    exit()
```

This stops the trading system if losses exceed 16% of the initial balance.

Sources: [qbot_main.py:126-128]()

---

# Page: Market Monitoring

# Market Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/auto-trade.yml](.github/workflows/auto-trade.yml)
- [.github/workflows/ci-release.yml](.github/workflows/ci-release.yml)
- [.github/workflows/qbot-release.yml](.github/workflows/qbot-release.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [monitoring.py](monitoring.py)
- [pytrader/.gitignore](pytrader/.gitignore)
- [qbot_main.py](qbot_main.py)
- [tests/pync_test.py](tests/pync_test.py)
- [utils/push_local_sigal.py](utils/push_local_sigal.py)
- [web/css/style.css](web/css/style.css)
- [web/js/handle.js](web/js/handle.js)
- [web/src/static/logo.ico](web/src/static/logo.ico)

</details>



The Market Monitoring component is responsible for continuously monitoring financial markets in real-time, calculating technical indicators, generating trading signals, and making trading decisions through a signal fusion process. This module serves as the core detection system for the Qbot automated trading platform, identifying potential trading opportunities based on various technical analysis strategies.

For information about the execution of trades based on these signals, see [Trading Engines & Brokers](#5.2).

## Market Data Acquisition Process

Qbot acquires real-time market data primarily using the Tushare API, along with other data sources like akshare, yfinance, and efinance. The data acquisition process continuously fetches current market information for analysis.

### Market Data Flow

```mermaid
flowchart TD
    A["Market Data Sources"] --> B["Data Acquisition Module"]
    B --> C["Data Processing"]
    C --> D["Technical Analysis Engine"]
    
    A --> A1["Tushare API"]
    A --> A2["Akshare API"]
    A --> A3["YFinance API"]
    A --> A4["EFinance API"]
    
    B --> B1["Historical Data Retrieval"]
    B --> B2["Real-time Quote Fetching"]
    
    C --> C1["Data Cleaning & Formatting"]
    C --> C2["Time Series Processing"]
    
    D --> D1["Technical Indicator Calculation"]
    D --> D2["Signal Generation"]
```

Sources: [qbot_main.py:91-146]()

In the implementation, Qbot fetches real-time stock quotes using `ts.get_realtime_quotes()` and historical data with `ts.get_hist_data()`. The system then processes this data by converting string values to float types and merging real-time data with historical data for analysis.

The system also checks for statutory holidays to determine trading days:

```mermaid
flowchart LR
    A["Time Utilities"] --> B["Trading Day Checks"]
    B --> C["Trade Execution Window"]
    
    B --> B1["get_statutory_holiday()"]
    B --> B2["statutory_holiday_info_to_csv()"]
    B --> B3["is_trade_date()"]
    
    C --> C1["Allow Trading"]
    C --> C2["Prevent Trading"]
```

Sources: [scripts/statutory_holiday_process.py:37-180]()

## Technical Indicators

Qbot calculates multiple technical indicators to generate trading signals:

| Indicator | Description | Implementation | Code Reference |
|-----------|-------------|----------------|---------------|
| Moving Averages | MA5, MA10, MA20 for trend detection | talib.SMA() | qbot_main.py:157-159 |
| BIAS | Price deviation from moving averages | (close - MA) / MA * 100 | qbot_main.py:163-165 |
| Bollinger Bands | Volatility-based channels | talib.BBANDS() | qbot_main.py:168 |
| RSI | Relative Strength Index for momentum | talib.RSI() | qbot_main.py:170 |
| KDJ | Stochastic oscillator for overbought/oversold | talib.STOCH() | qbot_main.py:171-177 |
| MACD | Moving Average Convergence Divergence | talib.MACD() | qbot_main.py:184 |
| LSTM | Machine learning price predictions | load_model('./qbot/lstm_model.h5') | qbot_main.py:258 |

### Technical Indicator Calculation Process

```mermaid
flowchart TD
    A["Stock Price Data"] --> B["Technical Analysis Engine"]
    B --> C["Indicator Calculation"]
    C --> D["Signal Generation"]
    
    C --> C1["Moving Averages"]
    C --> C2["BIAS Indicators"]
    C --> C3["Bollinger Bands"]
    C --> C4["KDJ Oscillator"]
    C --> C5["RSI Momentum"]
    C --> C6["MACD"]
    C --> C7["LSTM Prediction"]
    
    C1 --> D
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    C6 --> D
    C7 --> D
```

Sources: [qbot_main.py:150-185](), [qbot/qbot.py:42-50]()

## Signal Generation Rules

Each technical indicator has specific rules for generating buy or sell signals:

### Signal Generation Logic

```mermaid
flowchart TD
    A["Technical Indicators"] --> B["Signal Generation Rules"]
    B --> C["Trading Signals"]
    
    B --> B1["BIAS Rules"]
    B --> B2["MA Cross Rules"]
    B --> B3["KDJ Rules"]
    B --> B4["RSI Rules"]
    B --> B5["BOLL Rules"]
    B --> B6["LSTM Rules"]
    
    B1 --> B1a["Buy: BIAS1 > BIAS2 & BIAS3"]
    B1 --> B1b["Sell: BIAS1 < BIAS2 & BIAS3"]
    
    B2 --> B2a["Buy: MA5 > MA10 & MA20"]
    B2 --> B2b["Sell: MA5 < MA10 & MA20"]
    
    B3 --> B3a["Buy: K line crosses above D"]
    B3 --> B3b["Sell: K line crosses below D"]
    
    B4 --> B4a["Buy: RSI > 80"]
    B4 --> B4b["Sell: RSI < 20"]
    
    B5 --> B5a["Buy: Price < Lower Band"]
    B5 --> B5b["Sell: Price > Upper Band"]
    
    B6 --> B6a["Buy: Current < Predicted Price"]
    
    C --> C1["buy_signal Array"]
    C --> C2["sell_signal Array"]
    C --> C3["Hold (No Signal)"]
```

The implementation in `qbot_main.py` uses multiple strategy blocks to evaluate different technical indicators and append signals to either the `buy_signal` or `sell_signal` arrays:

1. **BIAS Strategy** (lines 194-205): Compares BIAS1, BIAS2, and BIAS3 values
2. **Moving Average Strategy** (lines 208-218): Checks if MA5 is above/below MA10 and MA20
3. **KDJ Strategy** (lines 222-230): Monitors K line crossing above/below D line
4. **RSI Strategy** (lines 232-238): Checks if RSI is above 80 or below 20
5. **Bollinger Bands Strategy** (lines 242-251): Compares price to upper and lower bands
6. **LSTM Strategy** (lines 257-265): Compares current price to predicted price

Each signal is stored with metadata including timestamp, price, strategy name, and stock symbol.

Sources: [qbot_main.py:188-265](), [qbot/qbot.py:55-69]()

## Signal Fusion Process

A key feature of Qbot's market monitoring is its signal fusion system that combines signals from multiple indicators using a weighted approach:

### Signal Fusion Architecture

```mermaid
flowchart LR
    A["Individual Signals"] --> B["Signal Fusion Engine"]
    B --> C["Trading Decision"]
    
    A --> A1["BIAS Signal"]
    A --> A2["BOLL Signal"]
    A --> A3["KDJ Signal"]
    A --> A4["RSI Signal"]
    A --> A5["MACD Signal"]
    A --> A6["LSTM Signal"]
    
    A1 -- "Weight: 0.1" --> B
    A2 -- "Weight: 0.25" --> B
    A3 -- "Weight: 0.2" --> B
    A4 -- "Weight: 0.15" --> B
    A5 -- "Weight: 0.2" --> B
    A6 -- "Weight: 0.1" --> B
    
    B --> B1["cal_fusion_result()"]
    B --> B2["get_weights_distribution()"]
    
    C --> D["Buy Decision"]
    C --> E["Sell Decision"]
    C --> F["Hold Decision"]
```

The default weights for each indicator are defined in `qbot_main.py`:

```
default_weights = {"BIAS": 0.1, "KDJ": 0.2, "RSI": 0.15, "BOLL": 0.25, "MACD": 0.2, "LSTM": 0.1}
```

The signal fusion process works as follows:

1. The `cal_fusion_result()` function (lines 105-113) calculates the sum of weights for all triggered signals
2. The `get_weights_distribution()` function (lines 115-118) determines the threshold by calculating the mean of sums of combinations of weights
3. If the fusion result for buy signals exceeds the threshold, a buy decision is made
4. If the fusion result for sell signals exceeds the threshold, a sell decision is made
5. Otherwise, a hold decision is maintained

This weighted approach helps reduce false signals by requiring confirmation from multiple indicators before making a trading decision.

Sources: [qbot_main.py:79-118](), [qbot_main.py:267-274]()

## Alert and Notification System

When Qbot detects trading signals, it notifies users through multiple channels:

### Notification System Architecture

```mermaid
flowchart TD
    A["Trading Signal Detection"] --> B["Notification System"]
    
    B --> C["Sound Alerts"]
    B --> D["Desktop Notifications"]
    B --> E["Message Notifications"]
    
    C --> C1["send_signal_sounds()"]
    D --> D1["send_signal_message_screen()"]
    E --> E1["LarkBot API"]
    
    C1 --> C1a["Buy Signal Sound (afplay bell.wav)"]
    C1 --> C1b["Sell Signal Sound (afplay bell.wav)"]
    
    D1 --> D1a["pync.notify()"]
    
    E1 --> E1a["bot.send()"]
```

The notification system includes:

1. **Sound alerts** (`send_signal_sounds()`) - Plays audio alerts using system commands:
   - For macOS: `afplay ./qbot/asserts/statics/sounds/bell.wav`
   - For Linux: `play ./qbot/asserts/statics/sounds/alert-bells.wav` (commented out)

2. **Desktop notifications** (`send_signal_message_screen()`) - Shows pop-up notifications with trade details using the `pync` library:
   ```
   pync.notify(
       f'{symbol}当前价格为{price}',
       title=f'Qbot - {symbol}{type}',
       open="https://ufund-me.github.io/",
       appIcon="./qbot/gui/imgs/logo.ico",
   )
   ```

3. **Message notifications** - Can send messages through LarkBot API (commented out in the current implementation)

Sources: [qbot_main.py:46-61](), [utils/push_local_sigal.py:23-38](), [tests/pync_test.py:7-25]()

## Visualization System

Qbot provides real-time visualization of market data and trading signals:

### Visualization Components

```mermaid
flowchart TD
    A["Market Data & Signals"] --> B["Visualization System"]
    
    B --> C["Price Chart"]
    B --> D["Technical Indicators"]
    B --> E["Signal Markers"]
    
    C --> C1["Closing Prices (data['close'])"]
    C --> C2["Moving Averages (ma_short_data, ma_mid_data, ma_long_data)"]
    
    D --> D1["BIAS Lines (bias1, bias2, bias3)"]
    D --> D2["Bollinger Bands (upper, middle, lower)"]
    D --> D3["RSI Line (rsi)"]
    D --> D4["KDJ Lines (kdj_k, kdj_d)"]
    
    E --> E1["Buy Signal Markers ('^', green)"]
    E --> E2["Sell Signal Markers ('v', red)"]
    
    B --> F["matplotlib Rendering"]
    F --> F1["plt.plot()"]
    F --> F2["plt.draw()"]
    F --> F3["plt.pause(10)"]
```

The visualization system uses matplotlib to create an interactive chart that updates in real-time every 10 seconds. The implementation in `qbot_main.py` includes:

1. Setting up matplotlib configuration (lines 31-35):
   ```python
   mpl.rcParams['font.sans-serif'] = ['SimHei']
   mpl.rcParams['axes.unicode_minus'] = False
   plt.rcParams['font.family'] = ['Arial Unicode MS']
   ```

2. Initializing the interactive plot (line 96):
   ```python
   plt.ion()
   ```

3. Drawing the chart with all components (lines 276-311):
   ```python
   plt.clf()
   plt.plot(data['close'].iloc[-1], label='Close')
   plt.plot(ma_short_data.iloc[-1], label='MA5')
   # ... more plots for other indicators
   
   # Marking buy/sell signals
   for buy_sig in buy_signal:
       plt.plot(buy_sig[0]["index"], str(buy_sig[0]["values"]), '^', markersize=8, color='green', label='Buy Signal')
       break
   for sell_sig in sell_signal:
       plt.plot(sell_sig[0]["index"], str(sell_sig[0]["values"]), 'v', markersize=8, color='red', label='Sell Signal')
       break
   ```

4. Updating the display (lines 311-312):
   ```python
   plt.draw()
   plt.pause(10)
   ```

This visualization provides traders with a comprehensive view of market conditions and trading signals in real-time.

Sources: [qbot_main.py:31-35](), [qbot_main.py:96](), [qbot_main.py:276-312]()

## Risk Management

The market monitoring system includes basic risk management features:

### Risk Management Framework

```mermaid
flowchart TD
    A["Account Monitoring"] --> B["Risk Management Rules"]
    
    B --> C["Loss Threshold Check"]
    C --> D{"broker_config[0]['ballance'] < broker_config[0]['ballance'] * 0.16?"}
    
    D -- "Yes" --> E["print('⚠️ 亏损大于 16%，停止交易程序。')"]
    D -- "Yes" --> E1["exit()"]
    D -- "No" --> F["Continue Trading"]
    
    A --> A1["broker_config"]
    A1 --> A1a["setcash: 100000"]
    A1 --> A1b["ballance: 100000"]
    A1 --> A1c["stake: 100"]
    A1 --> A1d["commission: 0.0005"]
```

The risk management system is implemented in `qbot_main.py` with a simple but effective approach:

1. Initial account configuration is set in `broker_config` (lines 79-80):
   ```python
   broker_config = [{"setcash": 100000, "ballance": 100000, "stake": 100, "commission": 0.0005}]
   ```

2. Before each trading cycle, the system checks if losses exceed the threshold (lines 126-128):
   ```python
   if broker_config[0]["ballance"] < broker_config[0]["ballance"] * 0.16:
       print("⚠️ 亏损大于 16%，停止交易程序。")
       exit()
   ```

If losses exceed 16% of the initial balance, the system will automatically stop trading to prevent further losses. This simple circuit breaker mechanism provides basic protection against catastrophic losses.

Sources: [qbot_main.py:79-80](), [qbot_main.py:126-128]()

## Integration with Trading Engine

The Market Monitoring component connects to the Trading Engine ([Trading Engines & Brokers](#5.2)) through a straightforward flow:

### Trading Engine Integration

```mermaid
flowchart LR
    A["Market Monitoring (qbot_main.py)"] --> B["Signal Generation"]
    B --> C["Decision Making"]
    C --> D["Trading Engine"]
    
    B --> B1["Technical Indicators (talib)"]
    B --> B2["Machine Learning Predictions (LSTM)"]
    
    C --> C1["Signal Fusion (cal_fusion_result())"]
    C --> C2["Decision Threshold (get_weights_distribution())"]
    
    D --> D1["Order Management"]
    D --> D2["Position Tracking (broker_config)"]
    D --> D3["Broker API Interface"]
```

The integration between market monitoring and trading execution is implemented in `qbot_main.py` through the final decision-making process (lines 267-274):

```python
print("\n\n\nFusion Result:")
if cal_fusion_result(buy_signal) > get_weights_distribution(default_weights):
    print(f"BUY. {stack_name}, 500 stocks, {data['datetime'].iloc[-1]}")
elif cal_fusion_result(sell_signal) > get_weights_distribution(default_weights):
    print(f"SELL. {stack_name}, 500 stocks, {data['datetime'].iloc[-1]}")
else:
    print("HOLDING, NO HANDLE ...")
```

When a buy or sell decision is made, the system outputs the trading instruction which can be captured by the trading engine for execution. The current implementation primarily focuses on signal generation and decision-making, with the actual trade execution handled by separate components.

Sources: [qbot_main.py:267-274]()

## Sample Implementation

A simplified implementation of the market monitoring logic can be found in `qbot/qbot.py`, which demonstrates the core functionality:

1. Fetch historical data
2. Calculate technical indicators
3. Generate signals based on indicator rules
4. Make trading decisions
5. Calculate returns

This implementation serves as a reference for understanding the fundamental principles of Qbot's market monitoring system.

Sources: [qbot/qbot.py:28-82]()

---

# Page: Trading Engines & Brokers

# Trading Engines & Brokers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [pytrader/analyser/model_test.py](pytrader/analyser/model_test.py)
- [pytrader/easyquant/context.py](pytrader/easyquant/context.py)
- [pytrader/easyquant/easydealutils/time.py](pytrader/easyquant/easydealutils/time.py)
- [pytrader/easyquant/main_engine.py](pytrader/easyquant/main_engine.py)
- [pytrader/test_backtrade.py](pytrader/test_backtrade.py)
- [pytrader/test_trader.py](pytrader/test_trader.py)
- [qbot/README.md](qbot/README.md)
- [qbot/engine/trade/engine_apis/venv/README.md](qbot/engine/trade/engine_apis/venv/README.md)
- [requirements.txt](requirements.txt)
- [scripts/collect_info.py](scripts/collect_info.py)
- [scripts/get_data.py](scripts/get_data.py)

</details>



This page documents the runtime execution layer of Qbot's automated trading system: the `MainEngine` and its sub-engines (`EventEngine`, `ClockEngine`, `QuotationEngine`), the `Context` API exposed to strategies, the `WebTrader` broker abstraction, and the full set of supported real and simulated brokers.

For how strategies are *written* to use the `Context` API, see [Strategy Development Guide](#4.4). For the scheduling logic that decides when to invoke a trade run, see [Scheduling & Holiday Management](#5.3). For the monitoring loop that sits above these engines, see [Market Monitoring](#5.1).

---

## MainEngine

`MainEngine` is the central coordinator of the live trading subsystem. It is defined in [pytrader/easyquant/main_engine.py]() and is responsible for:

- Authenticating with a broker via `easytrader`
- Instantiating and wiring together the three sub-engines
- Dynamically loading strategy modules from a `strategies/` directory
- Dispatching shutdown signals cleanly

### Construction Parameters

| Parameter | Type | Default | Purpose |
|---|---|---|---|
| `broker` | `str` | `None` | Broker identifier string passed to `easytrader.use()` |
| `need_data` | `str` | `None` | Path to the account credentials JSON file |
| `bar_type` | `str` | `"5m"` | Bar interval passed to `QuotationEngine` |
| `quotation` | `str` | `"default"` | Quotation source identifier passed to `use_quotation()` |
| `log_handler` | object | `DefaultLogHandler()` | Logging backend |
| `tzinfo` | tzinfo | `None` | Timezone passed to `ClockEngine` |

When both `broker` and `need_data` are provided, `MainEngine.__init__` calls `easytrader.use(broker)` and then `self.user.prepare(need_data)` to authenticate [pytrader/easyquant/main_engine.py:55-63](). If either is `None`, `self.user` is set to `None` and trading commands are disabled.

### Startup Sequence

Calling `MainEngine.start()` starts the three sub-engines in order [pytrader/easyquant/main_engine.py:112-122]():

1. `EventEngine.start()`
2. `QuotationEngine.start()`
3. `ClockEngine.start()`

Each engine's `stop()` method is registered into `self.main_shutdown` so it is called during graceful shutdown.

**Startup Sequence Diagram**

```mermaid
sequenceDiagram
    participant "test_trader.py" as caller
    participant "MainEngine" as ME
    participant "easytrader" as ET
    participant "EventEngine" as EE
    participant "QuotationEngine" as QE
    participant "ClockEngine" as CE

    caller->>ME: "MainEngine(broker, need_data, ...)"
    ME->>ET: "easytrader.use(broker)"
    ET-->>ME: "WebTrader instance (self.user)"
    ME->>ME: "Context(self.user, self.quotation)"
    ME->>EE: "EventEngine()"
    ME->>CE: "ClockEngine(event_engine, context, tzinfo)"
    ME->>QE: "QuotationEngine(quotation, event_engine, bar_type)"
    caller->>ME: "load_strategy()"
    caller->>ME: "start()"
    ME->>EE: "start()"
    ME->>QE: "start()"
    ME->>CE: "start()"
```

Sources: [pytrader/easyquant/main_engine.py:36-122](), [pytrader/test_trader.py]()

---

## Internal Engines

The three sub-engines operate in separate threads and communicate exclusively through the `EventEngine`.

**Engine Interaction Diagram**

```mermaid
graph TD
    subgraph "MainEngine (main_engine.py)"
        ME["MainEngine"]
        CTX["Context\n(context.py)"]
        ME --> CTX
    end

    subgraph "Event Bus"
        EE["EventEngine\n(event_engine.py)"]
    end

    subgraph "Push Engines"
        CE["ClockEngine\n(clock_engine.py)\nClockEngine.EventType"]
        QE["QuotationEngine\n(quotation_engine.py)\nQuotationEngine.EventType"]
    end

    subgraph "Strategy Layer"
        ST1["strategy.clock()"]
        ST2["strategy.run()"]
    end

    CE -->|"ClockEvent"| EE
    QE -->|"QuotationEvent"| EE
    EE -->|"dispatch ClockEngine.EventType"| ST1
    EE -->|"dispatch QuotationEngine.EventType"| ST2
```

Sources: [pytrader/easyquant/main_engine.py:68-73](), [pytrader/easyquant/main_engine.py:175-191]()

### EventEngine

`EventEngine` is the central event dispatch bus. Strategies register handler functions against event type strings via `EventEngine.register(event_type, handler)`. Events are dispatched by the push engines and consumed by all registered handlers for that type.

### ClockEngine

`ClockEngine` fires periodic `ClockEvent` messages into the `EventEngine`. It receives a reference to the shared `Context` object at construction time, allowing it to check trading time status. Every registered strategy's `clock()` method is called on each clock tick.

### QuotationEngine

`QuotationEngine` wraps the quotation source (configured via `use_quotation(quotation)`) and emits `QuotationEvent` messages whenever new bar data arrives. The `bar_type` parameter controls the polling interval (e.g., `"1m"`, `"5m"`, `"1d"`). Every registered strategy's `run()` method is called on each quotation event.

Sources: [pytrader/easyquant/main_engine.py:68-73]()

---

## Strategy Lifecycle

Strategies are discovered and loaded from a `strategies/` directory by `MainEngine.load_strategy()`.

**Strategy Load and Event Binding Diagram**

```mermaid
flowchart TD
    LS["MainEngine.load_strategy(names=None)"]
    SCAN["os.listdir('strategies/')\nfilter .py files"]
    LOAD["MainEngine.load(names, strategy_file)"]
    IMPORT["importlib.import_module('.strategy_name', 'strategies')"]
    GETCLASS["getattr(module, 'Strategy')"]
    INST["Strategy(user, log_handler, main_engine)"]
    LISTEN["MainEngine.strategy_listen_event(strategy, 'listen')"]
    REG1["EventEngine.register(QuotationEngine.EventType, strategy.run)"]
    REG2["EventEngine.register(ClockEngine.EventType, strategy.clock)"]

    LS --> SCAN --> LOAD --> IMPORT --> GETCLASS --> INST --> LISTEN
    LISTEN --> REG1
    LISTEN --> REG2
```

Key behaviors:

- `is_watch_strategy = True` enables a background thread (`_watch_thread`) that polls for file changes and hot-reloads modified strategies [pytrader/easyquant/main_engine.py:206-208]().
- When a strategy file changes, the old strategy instance is unregistered (`strategy_listen_event(old_strategy, "unlisten")`) before the new one is loaded [pytrader/easyquant/main_engine.py:148-156]().
- Each strategy module must expose a class named `Strategy` with a `name` attribute.

Sources: [pytrader/easyquant/main_engine.py:123-208]()

---

## Context API

The `Context` class ([pytrader/easyquant/context.py]()) is the primary API surface that strategy code interacts with at runtime. It wraps the broker connection (`WebTrader`) and the quotation source (`Quotation`), and exposes a unified interface for data fetching, indicator calculation, and order placement.

### Market Data Methods

| Method | Parameters | Returns |
|---|---|---|
| `fetch_bars(stock_code, max_num, unit, fields, end_dt)` | stock code, max bars, period unit | OHLCV DataFrame |
| `fetch_minute_bars(stock_code, minute, max_num)` | stock code, minute interval, max bars | OHLCV DataFrame |

The `unit` parameter for `fetch_bars` supports: `'1m'`, `'5m'`, `'15m'`, `'30m'`, `'60m'`, `'120m'`, `'1d'`, `'1w'`, `'1M'` [pytrader/easyquant/context.py:36-59]().

### Indicator Calculation Methods

| Method | Delegates To |
|---|---|
| `calculate_cci(df, time_period=14)` | `CCI(df.high, df.low, df.close, ...)` |
| `calculate_rsi(df, time_period=6)` | `RSI(df.close, ...)` |
| `calculate_minute_cci(stock_code, minute, max_num, time_period)` | `fetch_minute_bars()` then `calculate_cci()` |
| `calculate_minute_rsi(stock_code, minute, max_num, time_period)` | `fetch_minute_bars()` then `calculate_rsi()` |

### Account Properties

These properties proxy directly to the underlying `WebTrader` instance [pytrader/easyquant/context.py:125-141]():

| Property | Return Type | Description |
|---|---|---|
| `balance` | `List[Balance]` | Current account balance |
| `position` | `List[Position]` | Open positions |
| `entrust` | `List[Entrust]` | Today's pending orders |
| `current_deal` | `List[Deal]` | Today's executed trades |

### Order Methods

```
context.buy(security, price=0, amount=0, volume=0, entrust_prop=0)
context.sell(security, price=0, amount=0, volume=0, entrust_prop=0)
```

`volume` specifies a total cash amount; the engine computes `floor(volume / price)` shares. If `price` is specified directly, `volume` is ignored. Both delegate to `self.user.buy()` / `self.user.sell()` [pytrader/easyquant/context.py:143-173]().

**Context API Dependency Diagram**

```mermaid
graph LR
    Strategy["strategy.run(context, data)"]
    CTX["Context\n(context.py)"]
    QUO["Quotation\n(quotation.py)"]
    WT["WebTrader\n(easytrader.webtrader)"]

    Strategy --> CTX
    CTX -->|"fetch_bars() / fetch_minute_bars()"| QUO
    CTX -->|"buy() / sell()"| WT
    CTX -->|"balance / position / entrust"| WT
```

Sources: [pytrader/easyquant/context.py]()

---

## WebTrader Broker Abstraction

Qbot uses the `easytrader` library as its broker abstraction layer. `easytrader.use(broker)` returns a `WebTrader` subclass instance specific to the broker string. The `WebTrader` interface is then wrapped by `Context`.

Account credentials are stored in a JSON file (e.g., `account.json`) with fields like `user` and `password`. The path is passed as `need_data` to `MainEngine` [pytrader/test_trader.py:14]().

An example initialization for the EastMoney (东方财富) broker:

```
# From pytrader/test_trader.py
broker = "eastmoney"
need_data = "account.json"
m = easyquant.MainEngine(broker, need_data, quotation="online", bar_type="1m")
```

Sources: [pytrader/easyquant/main_engine.py:55-63](), [pytrader/test_trader.py]()

---

## Trading Time Utilities

All trading-hours logic is centralized in [pytrader/easyquant/easydealutils/time.py](). It reads a JSON file of valid trade days at module load time to support `is_trade_date()`.

### Trading Session Constants

| Constant | Value | Purpose |
|---|---|---|
| `OPEN_TIME` | `(09:15–11:30, 13:00–15:00)` | Normal trading windows |
| `PAUSE_TIME` | `(11:30–12:59:30)` | Lunch break — no trading |
| `CONTINUE_TIME` | `(12:59:30–13:00)` | Pre-open resume window |
| `CLOSE_TIME` | `(15:00,)` | Market close |

### Utility Functions

| Function | Signature | Purpose |
|---|---|---|
| `is_trade_date(now_time)` | `datetime` → `bool` | Checks the trade days JSON |
| `is_tradetime(now_time)` | `datetime` → `bool` | True if within `OPEN_TIME` windows |
| `is_pause(now_time)` | `datetime` → `bool` | True during `PAUSE_TIME` |
| `is_continue(now_time)` | `datetime` → `bool` | True during `CONTINUE_TIME` |
| `is_closing(now_time, start=14:54:30)` | `datetime` → `bool` | True in the near-close window |
| `get_next_trade_date(now_time)` | `datetime` → `date` | Walks forward to next trade day |
| `is_weekend(now_time)` | `datetime` → `bool` | `weekday() >= 5` |

Trade day data is loaded from `pytrader/easyquant/easydealutils/trade_days.json` at import time [pytrader/easyquant/easydealutils/time.py:8-13]().

Sources: [pytrader/easyquant/easydealutils/time.py]()

---

## Supported Brokers

### Real Brokers

| Asset Class | Broker / System |
|---|---|
| **Futures** | CTP, CTPMini, Femas (飞马), 艾克朗科 (multicast data only), 易达 (Yida) |
| **Options** | CTPOpt, 金证期权 maOpt, QWIN |
| **Stocks** | 中泰 XTP, 中泰 XTPXAlgo, 华鑫奇点, 华锐 ATP, 宽睿 OES, 同花顺, 东方财富, 华泰证券, 国泰君安, 中汇亿达, 恒生 UFT, 掘金, 顶点飞创, 通达信 |
| **Crypto** | OKEx (欧易), Binance (币安), Huobi (火币) |

The stock broker list above covers systems accessed via `easytrader`. Brokers are selected by passing a string identifier to `MainEngine(broker=...)`.

### Simulation / Paper Trading Platforms

| API / Platform | Asset Classes | Supported OS |
|---|---|---|
| `qbot_pro` | Stocks, Futures, Funds, Crypto | Win, Linux, Mac |
| JueJin simulation (掘金仿真) | Stocks, Funds, Futures | Win, Linux, Mac |
| 极星量化 | Futures | Win, Mac |
| WonderTrader | Stocks, Futures | Win, Linux |
| TradingView | Crypto | Win, Linux, Mac |
| OKEx / Binance / Huobi | Crypto | Win, Linux, Mac |

Sources: [README.md:565-608](), [pytrader/easyquant/main_engine.py:55-63]()

---

## Shutdown Handling

`MainEngine` registers signal handlers for `SIGINT`, `SIGTERM`, and (on non-Windows) `SIGHUP` and `SIGQUIT` [pytrader/easyquant/main_engine.py:99-108](). The `_shutdown()` method runs three ordered phases:

1. **`before_shutdown`** hooks — user-supplied pre-shutdown logic
2. **`main_shutdown`** hooks — engine stop methods (`EventEngine.stop`, `QuotationEngine.stop`, `ClockEngine.stop`)
3. **`after_shutdown`** hooks — user-supplied post-shutdown logic

Between phases 2 and 3, `_shutdown` waits for the thread count to stabilize, then calls `strategy.shutdown()` on every loaded strategy [pytrader/easyquant/main_engine.py:246-276]().

Sources: [pytrader/easyquant/main_engine.py:224-276]()

---

# Page: Scheduling & Holiday Management

# Scheduling & Holiday Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/format_check.sh](.github/scripts/format_check.sh)
- [.github/scripts/run_all.sh](.github/scripts/run_all.sh)
- [.github/scripts/update_national_holiday.sh](.github/scripts/update_national_holiday.sh)
- [.github/workflows/auto-trade.yml](.github/workflows/auto-trade.yml)
- [pytrader/.gitignore](pytrader/.gitignore)
- [scripts/statutory_holiday_process.py](scripts/statutory_holiday_process.py)
- [web/css/style.css](web/css/style.css)
- [web/js/handle.js](web/js/handle.js)
- [web/src/static/logo.ico](web/src/static/logo.ico)

</details>



This page describes how Qbot's automated trading pipeline accounts for Chinese national holidays and market closures. It covers the cron-based trigger configuration in the GitHub Actions workflow, the data pipeline that fetches holiday dates from the Chinese government website, and the shell tooling that injects those dates into the scheduler. For the broader automated trading workflow this scheduler drives, see [Automated Trading](#5). For the trading engines that execute once the scheduler fires, see [Trading Engines & Brokers](#5.2).

---

## Cron Schedule Configuration

The automated trading job is defined in [.github/workflows/auto-trade.yml](), triggered by three cron expressions:

| Cron Expression | UTC Time | Market Event |
|---|---|---|
| `'01 * * * *'` | Every hour at :01 | Hourly heartbeat / status check |
| `'25 9,13 * * 1,5'` | 09:25 and 13:25 Mon & Fri | Pre-open and pre-afternoon session |
| `'00 13,15 * * 1,5'` | 13:00 and 15:00 Mon & Fri | Afternoon session open and close |

> **Note:** GitHub Actions cron times are UTC. The Chinese stock market (CST, UTC+8) opens at 09:30 and closes at 15:00 local time, corresponding to 01:30–07:00 UTC.

The `on.schedule` block is defined at [.github/workflows/auto-trade.yml:16-21]().

---

## Weekday Skip Logic

The workflow contains two named steps that are conditionally skipped for weekends and national holidays:

[.github/workflows/auto-trade.yml:39-48]()

```yaml
- name: Not on weekend
  if: github.event.schedule != '30 5 * * 0,6'
  run: echo "This step will be skipped on weekend"
- name: Not on national holiday
  if: github.event.schedule != '30 5 * * 0,6'
  run: echo "This step will be skipped on weekend"
```

Both steps use the `if:` condition to compare against a cron string `'30 5 * * 0,6'`. Since none of the active cron expressions in the workflow match that pattern, these steps currently function as annotated placeholders. The actual runtime execution of `run_all.sh` occurs unconditionally in the `Every trade day` step. The `update_national_holiday.sh` mechanism (described below) is the intended mechanism for blocking holiday execution by removing holiday-matching cron lines from the workflow file.

---

## National Holiday Data Pipeline

**Holiday Management Data Flow**

```mermaid
flowchart TD
    GOV["gov.cn\nHoliday Announcement Search API"]
    SCRAPE["get_statutory_holiday_info_url()\nscripts/statutory_holiday_process.py"]
    ANNOUNCE["Holiday Announcement Page\n(HTML from gov.cn)"]
    PARSE["get_statutory_holiday_info()\n+ get_date_info()"]
    CSV["national_holidays.csv\nqbot/config/"]
    SH["update_national_holiday.sh\n.github/scripts/"]
    CRON["auto-trade.yml\n.github/workflows/"]
    RUNNER["GitHub Actions Runner\nauto-trade job"]

    GOV -->|"HTTP GET GOV_OPEN_INFO_URL"| SCRAPE
    SCRAPE -->|"URL regex match"| ANNOUNCE
    ANNOUNCE -->|"STATUTORY_HOLIDAY_TEXT_PATTERN"| PARSE
    PARSE -->|"statutory_holiday_info_to_csv()"| CSV
    CSV -->|"grep + awk"| SH
    SH -->|"sed -i cron injection"| CRON
    CRON -->|"schedule trigger"| RUNNER
```

Sources: [scripts/statutory_holiday_process.py](), [.github/scripts/update_national_holiday.sh](), [.github/workflows/auto-trade.yml]()

---

### `statutory_holiday_process.py`

This script, located at [scripts/statutory_holiday_process.py](), is the core data-fetching component. It performs three tasks: locate the current year's holiday announcement, parse dates from its HTML, and write the results to CSV.

#### Module-Level Constants

| Constant | Purpose |
|---|---|
| `GOV_OPEN_INFO_URL` | Search endpoint on `sousuo.gov.cn` querying for holiday notices |
| `URL_PATTERN` | Regex to extract the specific announcement URL for the current year |
| `STATUTORY_HOLIDAY_TEXT_PATTERN` | Regex to extract `(holiday_name, date_text)` pairs from HTML `<p>` tags |
| `CHINA_STATUTORY_HOLIDAY` | Allowlist of 7 holiday names: `元旦`, `春节`, `清明节`, `劳动节`, `端午节`, `中秋节`, `国庆节` |
| `STATUTORY_HOLIDAY_PATH` | Output directory, resolves to `../config/` relative to the script |

Sources: [scripts/statutory_holiday_process.py:18-34]()

#### Date Parsing Patterns

The Chinese government announcement text uses several date formats. `get_date_info()` tries each in priority order:

[scripts/statutory_holiday_process.py:20-25]()

| Pattern Constant | Format Matched | Example |
|---|---|---|
| `Y_M_D_BETWEEN_PATTERN` | Full year range | `2022年1月1日至2022年1月3日` |
| `M_D_BETWEEN_PATTERN` | Month-day range, same year | `1月1日至1月3日` |
| `M_D_BETWEEN_PATTERN2` | Abbreviated end-day range | `1月1日至3日` |
| `Y_M_D_PATTERN` | Single date with year | `2022年1月1日` |
| `M_D_PATTERN` | Single month-day | `1月1日` |

`get_date_info()` returns a dict with `start_date` and `end_date` keys in `YYYY-MM-DD` format. It pads single-digit months and days with a leading zero. [scripts/statutory_holiday_process.py:49-117]()

#### Function Call Hierarchy

**`statutory_holiday_process.py` Function Hierarchy**

```mermaid
flowchart TD
    MAIN["__main__ entry\nstatutory_holiday_process.py:183"]
    GSH["get_statutory_holiday()\n:167"]
    SHITCSV["statutory_holiday_info_to_csv()\n:150"]
    GSHI["get_statutory_holiday_info()\n:120"]
    GSHIURL["get_statutory_holiday_info_url()\n:37"]
    GDI["get_date_info(text)\n:49"]

    MAIN -->|"if CSV missing"| SHITCSV
    MAIN -->|"if CSV exists"| GSH
    GSH -->|"if year not found in CSV"| SHITCSV
    SHITCSV --> GSHI
    GSHI --> GSHIURL
    GSHI --> GDI
```

Sources: [scripts/statutory_holiday_process.py:37-188]()

#### CSV Output Format

`statutory_holiday_info_to_csv()` writes to `national_holidays.csv` with these columns:

[scripts/statutory_holiday_process.py:150-164]()

| Column | Content | Example |
|---|---|---|
| `name` | Holiday name (Chinese) | `春节` |
| `startDate` | Start date, `MM-DD` only | `01-21` |
| `endDate` | End date, `MM-DD` only | `01-27` |
| `year` | Calendar year as string | `2023` |

The `MM-DD` values are extracted as the last 5 characters of a full `YYYY-MM-DD` string (`info["start_date"][-5:]`).

---

### `update_national_holiday.sh`

Located at [.github/scripts/update_national_holiday.sh](), this script bridges the CSV data into the GitHub Actions workflow file.

**Holiday Injection Logic**

```mermaid
flowchart LR
    A["main()"]
    B["python statutory_holiday_process.py\n(write national_holidays.csv)"]
    C["parse_holiday()"]
    D["grep '2022' national_holidays.csv"]
    E["awk: reformat to cron date fields"]
    F["grep -n 'cron' auto-trade.yml\n(find line numbers)"]
    G["sed -i line replacement\nauto-trade.yml"]

    A --> B
    A --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [.github/scripts/update_national_holiday.sh:16-37]()

The `parse_holiday()` function:
1. Reads `national_holidays.csv` with `grep '2022'` to filter to the target year [.github/scripts/update_national_holiday.sh:18]()
2. Uses a pipeline of `awk` calls to reorder date fields from `YYYY-MM-DD` into cron-compatible `minute hour day month weekday` format
3. Uses `grep -n "cron"` to find the line numbers of existing cron entries in `auto-trade.yml` [.github/scripts/update_national_holiday.sh:21]()
4. Calls `sed -i "${line}c ..."` to replace those lines with the new holiday-exclusion cron expressions [.github/scripts/update_national_holiday.sh:25]()

The CSV file path is resolved as:

[.github/scripts/update_national_holiday.sh:14]()

```
${TOP_DIR}/qbot/config/national_holidays.csv
```

where `TOP_DIR` is the repository root.

> **Note:** The `updates` job in `auto-trade.yml` that would call `update_national_holiday.sh` automatically is currently commented out [.github/workflows/auto-trade.yml:61-71](). The update script must be run manually or re-enabled as a separate scheduled job.

---

## Execution Entry Points

The following table summarizes all entry points in the scheduling system:

| Entry Point | File | Trigger | Effect |
|---|---|---|---|
| `auto-trade.yml` cron schedules | [.github/workflows/auto-trade.yml:18-21]() | GitHub Actions scheduler | Runs `run_all.sh --test` |
| `run_all.sh --test` | [.github/scripts/run_all.sh:39-43]() | Called by workflow | Executes strategy scripts and `qbot_main.py` |
| `update_national_holiday.sh` | [.github/scripts/update_national_holiday.sh:29-36]() | Manual / commented-out job | Refreshes CSV and patches workflow cron lines |
| `statutory_holiday_process.py` (CLI) | [scripts/statutory_holiday_process.py:183-188]() | Called by `update_national_holiday.sh` | Fetches and writes `national_holidays.csv` |
| `get_statutory_holiday()` | [scripts/statutory_holiday_process.py:167-180]() | Programmatic import | Returns JSON of holidays for current year |

---

## Complete Pipeline Overview

**Full Scheduling and Holiday Management Pipeline**

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions Scheduler"
    participant WF as "auto-trade.yml"
    participant SH as "run_all.sh"
    participant PY as "statutory_holiday_process.py"
    participant GOV as "sousuo.gov.cn"
    participant CSV as "national_holidays.csv"
    participant UPD as "update_national_holiday.sh"

    Note over GH,WF: Scheduled trading run
    GH->>WF: "cron trigger fires"
    WF->>WF: "evaluate weekend/holiday if: conditions"
    WF->>SH: "./.github/scripts/run_all.sh --test"
    SH->>SH: "run strategy scripts"

    Note over UPD,CSV: Annual holiday update (manual)
    UPD->>PY: "python statutory_holiday_process.py"
    PY->>GOV: "GET GOV_OPEN_INFO_URL"
    GOV-->>PY: "HTML with announcement URL"
    PY->>GOV: "GET announcement page"
    GOV-->>PY: "HTML with holiday date text"
    PY->>PY: "get_date_info() regex parsing"
    PY->>CSV: "statutory_holiday_info_to_csv()"
    UPD->>CSV: "grep + awk date extraction"
    UPD->>WF: "sed -i cron line replacement"
```

Sources: [.github/workflows/auto-trade.yml](), [.github/scripts/run_all.sh](), [.github/scripts/update_national_holiday.sh](), [scripts/statutory_holiday_process.py]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/workflows/ci-release.yml](.github/workflows/ci-release.yml)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/qbot-release.yml](.github/workflows/qbot-release.yml)
- [.gitignore](.gitignore)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [env_setup.sh](env_setup.sh)
- [monitoring.py](monitoring.py)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



This page is the entry point for contributors and developers working on the Qbot codebase. It covers the development environment setup, repository structure, and the overall development workflow. For detailed information on specific topics, see the sub-pages:

- **Building & Releasing** — CI/CD pipelines, PyInstaller packaging, and version tagging: see [Building & Releasing](#6.1)
- **Code Quality & Testing** — linting, type checking, formatting, and test execution: see [Code Quality & Testing](#6.2)
- **Project Documentation** — Docsify documentation site structure: see [Project Documentation](#6.3)

---

## Architecture Overview

Qbot is designed around a layered, event-driven architecture. The design is documented in [DEVELOPMENT.md]() and maps directly to the directory structure of the repository.

**Layered Design — Directory to Layer Mapping**

```mermaid
graph TD
    subgraph "Qbot Layers"
        DL["Data Layer\nqbot/data/"]
        SL["Strategy Layer\nqbot/strategy/"]
        EL["Engine Layer\nqbot/engine/"]
        IL["Interface Layer\nqbot/engine/trading/"]
        NL["Notification Layer\nqbot/notify/"]
        AL["Analysis Layer\nqbot/analyser/"]
        XL["Extension Layer\nqbot/extension/"]
    end

    DL --> SL
    SL --> EL
    EL --> IL
    EL --> NL
    EL --> AL
    XL -.->|"investool (Go)\nfund-strategies (JS)"| EL
```

Sources: [DEVELOPMENT.md]()

**Frontend / Backend Separation**

| Concern | Technology | Location |
|---|---|---|
| Desktop client UI | wxPython | `qbot/gui/` |
| Trading engine | Python (easyquant) | `pytrader/easyquant/` |
| Fund analysis web app | React / JavaScript | `pyfunds/fund-strategies/` |
| Stock analysis tool | Go | `investool/` |
| Browser extension | JavaScript | `frontend/web-extension/` |

Sources: [DEVELOPMENT.md]()

---

## Development Languages

| Component | Language |
|---|---|
| Core application, strategies, engine | Python |
| GUI framework | wxPython |
| Fund strategies web app | JavaScript (React) |
| investool analysis tool | Go |

Sources: [DEVELOPMENT.md:32-34]()

---

## Environment Setup

The `env_setup.sh` script automates the full local environment bootstrap for Linux and macOS.

**What `env_setup.sh` does, step by step:**

```mermaid
flowchart TD
    A["Download Anaconda3-5.3.1"] --> B["Install Anaconda"]
    B --> C["Add anaconda3/bin to PATH\nsource ~/.bashrc"]
    C --> D["conda create -n qbot python=3.9"]
    D --> E["conda activate qbot"]
    E --> F["pip install -r requirements.txt"]
    F --> G["pip install -U wxpy"]
    G --> H["Export credential env vars\nUSER_ID, PASSWORD, MAIL_LICENSE"]
    H --> I{"uname check"}
    I -->|"Darwin"| J["pythonw main.py"]
    I -->|"Linux"| K["python main.py"]
    I -->|"MINGW32_NT"| L["Warning: not supported on Windows"]
```

Sources: [env_setup.sh:1-84]()

The script also runs a quick sanity-check backtest at the end:

```
cd pytrader
python test_backtrade.py
```

[env_setup.sh:65-66]()

### Manual Setup Steps

If you prefer to set up manually without the script:

1. Create the conda environment:
   ```
   conda create -n qbot python=3.9
   conda activate qbot
   ```
2. Install Python dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Set required environment variables (`USER_ID`, `PASSWORD`, `MAIL_LICENSE`).
4. Launch the application:
   - macOS: `pythonw main.py`
   - Linux: `python main.py`

Sources: [env_setup.sh:10-82]()

---

## Repository Structure

**Top-level directories and their roles:**

```mermaid
graph TD
    ROOT["Qbot/ (root)"]

    ROOT --> MAIN["main.py\nApplication entry point"]
    ROOT --> QBOT["qbot/\nGUI + plugins"]
    ROOT --> PYTRADER["pytrader/\nBacktest + easyquant engine"]
    ROOT --> PYFUNDS["pyfunds/fund-strategies/\nReact fund analysis app"]
    ROOT --> INVESTOOL["investool/\nGo-based analysis tool"]
    ROOT --> DATA["data/\nLocal HDF5 / CSV datasets"]
    ROOT --> SCRIPTS["scripts/\nShell utilities (format, release)"]
    ROOT --> UTILS["utils/\nShared Python utilities"]
    ROOT --> DOCS["docs/\nDocsify documentation site"]
    ROOT --> GITHUB[".github/\nCI/CD workflows + issue templates"]

    QBOT --> GUI["gui/\nwxPython panels"]
    QBOT --> STRATEGIES["strategies/\nBacktrader strategy files"]
    QBOT --> PLUGINS["plugins/\nauto_monitor.py etc."]

    PYTRADER --> EASYQUANT["easyquant/\nMainEngine, EventEngine"]
    PYTRADER --> PT_STRATS["strategies/\nEasyquant strategy files"]
```

Sources: [DEVELOPMENT.md](), [env_setup.sh](), [.gitignore]()

**Key files at the root level:**

| File | Purpose |
|---|---|
| `main.py` | wxPython `wx.App` and `MainFrame` entry point |
| `requirements.txt` | Python package dependencies |
| `env_setup.sh` | Full environment bootstrap script |
| `scripts/qbot_release.sh` | Local PyInstaller packaging |
| `scripts/format.sh` | Code formatting orchestrator |
| `DEVELOPMENT.md` | Architecture design document |
| `CONTRIBUTING.md` | Contributor guidelines |

---

## Development Workflow

The recommended workflow for contributors, as described in [CONTRIBUTING.md]():

```mermaid
flowchart LR
    A["Read DEVELOPMENT.md\nUnderstand architecture"] --> B["Identify issue / feature\nfrom GitHub Issues or TODO"]
    B --> C["Implement changes\nwith good code style"]
    C --> D["Run formatter\n./scripts/format.sh --git"]
    D --> E["Write unit tests\n(pytest)"]
    E --> F["Submit Pull Request"]
    F --> G["CI gates run\npylint.yml + python-app.yml"]
    G --> H["Review + merge"]
```

Sources: [CONTRIBUTING.md:1-14]()

### Code Formatting

The project uses `./scripts/format.sh --git` as the formatting entry point. This is enforced at the CI level by `.github/workflows/pylint.yml`, which runs `.github/scripts/format_check.sh` on all pushes to `main` and all pull requests.

See [Code Quality & Testing](#6.2) for the full list of formatters and linters used per language.

---

## CI/CD Workflow Overview

All automation runs through GitHub Actions. The workflows are located in `.github/workflows/`.

**CI/CD Workflow Map**

```mermaid
graph TD
    subgraph "Triggers"
        PUSH["push to main"]
        TAG["push v* tag"]
        PR["pull_request to main"]
    end

    subgraph "Quality Gates"
        PYLINT[".github/workflows/pylint.yml\nformat_check.sh"]
        PYAPP[".github/workflows/python-app.yml\nflake8 + mypy + nbqa + pytest"]
    end

    subgraph "Release Pipeline"
        REL[".github/workflows/qbot-release.yml\nor ci-release.yml"]
        FSR["fund_strategy_release\nnpm build pyfunds/fund-strategies"]
        IAR["investool_app_release\ngo build investool/"]
        QB["qbot_build\npyinstaller main.py"]
        QP["qbot_package\nbundle all artifacts"]
    end

    PUSH --> PYLINT
    PUSH --> PYAPP
    PR --> PYLINT
    PR --> PYAPP

    TAG --> REL
    PUSH --> REL

    REL --> FSR
    REL --> IAR
    REL --> QB
    FSR --> QP
    IAR --> QP
    QB --> QP
```

Sources: [.github/workflows/qbot-release.yml](), [.github/workflows/ci-release.yml](), [.github/workflows/pylint.yml](), [.github/workflows/python-app.yml]()

The `qbot_build` job uses PyInstaller to package `main.py` into a standalone executable:

[.github/workflows/qbot-release.yml:223-225]()

```
pyinstaller -F -w --clean \
  --add-data gui/bkt_result/bkt_result.html:gui/bkt_result/bkt_result.html \
  --add-data gui/imgs/wechat.png:gui/imgs/wechat.png \
  main.py -n qbot --icon=./gui/imgs/logo.ico
```

See [Building & Releasing](#6.1) for the full breakdown of every CI job and release artifact.

---

## Utility Infrastructure

The `utils/` directory contains shared helpers used across the codebase. The `BaseService` class in `utils/common/BaseService.py` provides a reusable base for any service that makes HTTP requests.

**`BaseService` responsibilities:**

| Method | Purpose |
|---|---|
| `get()` | HTTP GET with retry logic |
| `post()` | HTTP POST with retry logic |
| `parse()` | HTML parsing via `parsel.Selector` |
| `trading_time()` | Returns trading session status (open/closed/noon break) |
| `is_weekday()` | Weekday check for scheduling guards |
| `jsonp2json()` | Strips JSONP wrapper from EastMoney API responses |
| `notify()` | Placeholder for WeChat message notifications |

Sources: [utils/common/BaseService.py:29-241]()

---

## VS Code Configuration

A `.vscode/settings.json` is committed to the repository with recommended editor settings:

| Setting | Value |
|---|---|
| Python formatter | `black` |
| Import sorter | `isort` with `--profile black` |
| TypeScript/JavaScript formatter | `prettier` (print width 120, single quotes) |
| Python linter | `flake8` (max line length 88) |
| Format on save | Enabled for Python, TypeScript, JavaScript, JSON, YAML |

Sources: [.vscode/settings.json:1-69]()

---

## Sub-pages

| Section | Content |
|---|---|
| [Building & Releasing](#6.1) | `qbot-release.yml`, `ci-release.yml`, PyInstaller, Go cross-compilation, npm build |
| [Code Quality & Testing](#6.2) | `pylint.yml`, `python-app.yml`, flake8, mypy, nbqa, pytest, SonarCloud, coverage |
| [Project Documentation](#6.3) | Docsify site, `_sidebar.md`, `_coverpage.md`, plugin stack |

---

# Page: Building & Releasing

# Building & Releasing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/scripts/run_all.sh](.github/scripts/run_all.sh)
- [.github/scripts/update_national_holiday.sh](.github/scripts/update_national_holiday.sh)
- [.github/workflows/ci-release.yml](.github/workflows/ci-release.yml)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [.github/workflows/qbot-release.yml](.github/workflows/qbot-release.yml)
- [.github/workflows/tagging.yml](.github/workflows/tagging.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [env_setup.sh](env_setup.sh)
- [monitoring.py](monitoring.py)
- [pyfunds/README.md](pyfunds/README.md)
- [pyfunds/fund-strategies/README.md](pyfunds/fund-strategies/README.md)
- [pytrader/README.md](pytrader/README.md)
- [scripts/qbot_release.sh](scripts/qbot_release.sh)
- [utils/common/BaseService.py](utils/common/BaseService.py)

</details>



This page documents the build and release pipeline for Qbot: the GitHub Actions workflows that produce distributable artifacts, the individual build jobs for each subsystem, the local packaging script, and the automated version tagging workflow.

For information about code quality checks and linting that run alongside these pipelines, see [6.2](#6.2). For the automated trading schedule that also runs in CI, see [5.3](#5.3).

---

## Pipeline Overview

Qbot's release system is composed of two GitHub Actions workflow files and one local helper script:

| File | Purpose |
|------|---------|
| `.github/workflows/qbot-release.yml` | Primary release pipeline; builds all three subsystems and bundles them |
| `.github/workflows/ci-release.yml` | Consolidated single-job release for macOS and Ubuntu |
| `.github/workflows/tagging.yml` | Automated semantic version tag on PR merge |
| `scripts/qbot_release.sh` | Local developer packaging script (PyInstaller) |

The primary pipeline `qbot-release.yml` is split into distinct jobs that can run in parallel before being merged in a final bundling step.

**Release pipeline job dependency diagram:**

```mermaid
graph TD
    TAG["push v* tag\nor push to main"]

    TAG --> FSR["fund_strategy_release\nnpm build pyfunds/fund-strategies"]
    TAG --> REL["release\ncreate draft GitHub Release"]

    REL --> IAR["investool_app_release\ngo build investool (mac/linux/win)"]
    REL --> QB["qbot_build\npyinstaller main.py → qbot executable"]

    IAR --> QP["qbot_package\nbundle all artifacts into final tar.gz"]
    QB --> QP
    FSR --> QP
```

Sources: [.github/workflows/qbot-release.yml:1-18](), [.github/workflows/qbot-release.yml:253-295]()

---

## Workflow Triggers

### `qbot-release.yml`

Triggers on:
- Push to `main` (excluding `**.md`, `**.spec.js`, IDE config, Docker files, and most `.github/**` files)
- Any tag matching `v*`

### `ci-release.yml`

Triggers on:
- Push to `master` (excluding READMEs and most YAML files)
- Pull requests to `master`
- Tags matching `v*`

### `tagging.yml`

Triggers on:
- Closed pull requests targeting the `dev` branch (only when the PR is merged)

Sources: [.github/workflows/qbot-release.yml:3-17](), [.github/workflows/ci-release.yml:3-17](), [.github/workflows/tagging.yml:1-7]()

---

## Build Jobs (`qbot-release.yml`)

### Job: `release` — Create Draft GitHub Release

Runs on `macos-11.0` with Python 3.8. Uses `actions/create-release@v1` to create a **draft, pre-release** GitHub Release, and exposes `upload_url` as a job output consumed by downstream jobs.

```
outputs:
  upload_url: ${{ steps.create_release.outputs.upload_url }}
```

Sources: [.github/workflows/qbot-release.yml:70-93]()

---

### Job: `fund_strategy_release` — React Fund Strategy Web App

Builds the `pyfunds/fund-strategies` React application (documented in [4.3](#4.3)).

| Step | Command |
|------|---------|
| Setup | Node.js 14, `npm install` inside `pyfunds/fund-strategies` |
| Build | `npm run build` |
| Artifact | Uploads `dist/` as `release_on_<os>`, retained 5 days |

Matrix: `macos-latest` and `ubuntu-latest`, Python 3.8.

The `GITHUB_TOKEN` secret is passed as an environment variable to the build step.

Sources: [.github/workflows/qbot-release.yml:20-68]()

---

### Job: `investool_app_release` — Go Cross-Compilation

Runs on `ubuntu-latest`, depends on the `release` job. Builds the `investool` Go binary for three target platforms using cross-compilation. Go 1.18 is used.

| Platform | Build command | Output |
|----------|--------------|--------|
| macOS (amd64) | `CGO_ENABLED=0 GOOS=darwin GOARCH=amd64 go build ...` | `investool_app_mac` |
| Linux | `CGO_ENABLED=0 GOOS=linux go build ...` | `investool_app_linux` |
| Windows (amd64) | `CGO_ENABLED=0 GOOS=windows GOARCH=amd64 go build ...` | `investool_app_win` |

The version string embedded via `-ldflags` is set to the current Asia/Shanghai timestamp:

```
-X github.com/axiaoxin-com/investool/version.Version=`TZ=Asia/Shanghai date +'%y%m%d%H%M'`
```

After building, `config.toml` is modified to set `env = "prod"` (replacing the `localhost` default), then each binary is archived with `config.toml` into a `.tar.gz`.

The macOS archive (`investool_app_mac.tar.gz`) is uploaded to the GitHub Release via `actions/upload-release-asset@v1` using the `upload_url` from the `release` job.

Sources: [.github/workflows/qbot-release.yml:95-194]()

---

### Job: `qbot_build` — PyInstaller Packaging

Depends on the `release` job. Runs on a matrix of `ubuntu-20.04`, `macos-11.0`, and `windows-2019`, all with Python 3.8.

**Steps:**

1. Install dependencies: `pip install -r requirements.txt && pip install pyinstaller`
2. Run PyInstaller:

```
pyinstaller -F -w --clean
  --add-data gui/bkt_result/bkt_result.html:gui/bkt_result/bkt_result.html
  --add-data gui/imgs/wechat.png:gui/imgs/wechat.png
  main.py -n qbot --icon=./gui/imgs/logo.ico
```

| PyInstaller flag | Effect |
|-----------------|--------|
| `-F` | Single-file executable |
| `-w` | Windowed mode (no console) |
| `--clean` | Clean PyInstaller cache before build |
| `--add-data` | Bundle HTML and image assets |
| `-n qbot` | Name the output executable `qbot` |
| `--icon` | Set application icon |

3. Package the `dist/` folder: `tar -zcvf ${release_name}.tar.gz ./dist`
4. Upload the tarball to the GitHub Release.

Sources: [.github/workflows/qbot-release.yml:196-251]()

---

### Job: `qbot_package` — Final Bundle

Depends on `qbot_build`, `investool_app_release`, and `fund_strategy_release`. Runs on the same OS matrix as `qbot_build`.

Moves all `.tar.gz` and `.zip` artifacts into a per-OS directory and re-archives them:

```
mv *.tar.gz *.zip qbot_<os>_release
tar -zcvf qbot_<os>_release_${release_name}.tar.gz qbot_<os>_release/*
```

The result is uploaded to the GitHub Release.

Sources: [.github/workflows/qbot-release.yml:253-294]()

---

## Consolidated Release Workflow (`ci-release.yml`)

`ci-release.yml` collapses most of the build steps into a single `ci_release` job for simplicity (macOS and Ubuntu matrix). It performs all three builds in sequence:

**Build sequence diagram:**

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions Runner"
    participant PY as "Python (pyinstaller)"
    participant NODE as "Node.js (npm)"
    participant GO as "Go compiler"
    participant PKG as "Package step"

    GH->>PY: "pip install -r requirements.txt pyinstaller"
    PY->>GH: "pyinstaller main.py -n qbot"
    GH->>NODE: "npm install (pyfunds/fund-strategies)"
    NODE->>GH: "npm run build → dist/"
    GH->>GO: "go build investool (darwin/amd64)"
    GO->>GH: "investool_app_mac + config.toml → tar.gz"
    GH->>PKG: "mv artifacts → package/"
    PKG->>GH: "tar -zcvf qbot_release_mac_v1.tar.gz"
```

The final artifact `qbot_release_mac_v1.tar.gz` is uploaded both as a workflow artifact (7-day retention) and as a GitHub Release asset.

The `package/` directory structure assembled:

```
package/
├── fund-strategies/   ← from pyfunds/fund-strategies/dist/
├── investool/         ← from investool/
└── qbot               ← from dist/ (pyinstaller output)
```

Sources: [.github/workflows/ci-release.yml:50-137]()

---

## Automated Version Tagging (`tagging.yml`)

When a pull request targeting `dev` is **merged**, `tagging.yml` runs the `Application Tagging` job.

| Step | Tool / Action |
|------|--------------|
| Compute next version | `haya14busa/action-bumpr@v1` (reads `bump:major`, `bump:minor`, `bump:patch` PR labels) |
| Update version file | `reedyuk/npm-version@1.1.1` (writes new version, skips git tag) |
| Commit and push tag | `git commit -a -m "ci(version): level up version"` then `git tag -f <version>` |

The tag pushed by this workflow can then trigger `qbot-release.yml` (which listens on `v*` tags).

Sources: [.github/workflows/tagging.yml:1-37]()

---

## Local Release Script (`scripts/qbot_release.sh`)

For developers building locally without CI, `scripts/qbot_release.sh` automates the PyInstaller packaging step.

**What it does:**

1. Runs `pip install -r requirements.txt`
2. Checks whether PyInstaller is installed; installs it if missing
3. Runs PyInstaller for macOS:

```
pyinstaller -w --clean \
  -p gui/bkt_result/bkt_result.html \
  -p pytrader/strategies/workflow_by_code.ipynb \
  main.py
```

4. Runs `pyinstaller main.spec` (for spec-based builds)

The Windows equivalent command (commented out in the script) uses `-F` for a single-file build.

Sources: [scripts/qbot_release.sh:1-33]()

---

## Build Artifacts Reference

The following table summarizes all artifacts produced by the release pipeline and their origins:

| Artifact | Built by | Tool | Platforms |
|----------|----------|------|-----------|
| `qbot` executable | `qbot_build` | PyInstaller | Ubuntu, macOS, Windows |
| `investool_app_mac.tar.gz` | `investool_app_release` | Go cross-compile | macOS (amd64) |
| `investool_app_linux.tar.gz` | `investool_app_release` | Go cross-compile | Linux |
| `investool_app_win.tar.gz` | `investool_app_release` | Go cross-compile | Windows (amd64) |
| `dist/` (fund-strategies) | `fund_strategy_release` | npm / React | macOS, Ubuntu |
| `qbot_<os>_release_*.tar.gz` | `qbot_package` | shell tar | Ubuntu, macOS, Windows |
| `qbot_release_mac_v1.tar.gz` | `ci_release` | shell tar | macOS, Ubuntu |

---

## Key Build Dependencies

| Component | Language | Version pinned in CI |
|-----------|----------|---------------------|
| Python | Python | 3.8 |
| PyInstaller | Python tool | latest (`pip install pyinstaller`) |
| Node.js | JavaScript | 14 |
| Go | Go | 1.18 |
| `actions/checkout` | GH Action | v2 |
| `actions/setup-python` | GH Action | v2 |
| `actions/setup-node` | GH Action | v2 |
| `actions/setup-go` | GH Action | v2 |
| `actions/upload-artifact` | GH Action | v3 |
| `actions/upload-release-asset` | GH Action | v1 |

Sources: [.github/workflows/qbot-release.yml:25-26](), [.github/workflows/qbot-release.yml:107-110](), [.github/workflows/qbot-release.yml:209-211](), [.github/workflows/ci-release.yml:62-78]()

---

# Page: Code Quality & Testing

# Code Quality & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [.clang-tidy](.clang-tidy)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/scripts/format_check.sh](.github/scripts/format_check.sh)
- [.github/workflows/coverage.yml](.github/workflows/coverage.yml)
- [.github/workflows/pylint.yml](.github/workflows/pylint.yml)
- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.github/workflows/sonarqube-scan.yml](.github/workflows/sonarqube-scan.yml)
- [.gitignore](.gitignore)
- [.style.cfg](.style.cfg)
- [pyfunds/fund-strategies/fund-pool/fund-pool-gen.json](pyfunds/fund-strategies/fund-pool/fund-pool-gen.json)
- [pyfunds/fund-strategies/fund-pool/myfund-pool.md](pyfunds/fund-strategies/fund-pool/myfund-pool.md)
- [pytrader/strategies/StochRSI.py](pytrader/strategies/StochRSI.py)
- [pytrader/strategies/monte_carlo.py](pytrader/strategies/monte_carlo.py)
- [scripts/clang_format.sh](scripts/clang_format.sh)
- [scripts/format.sh](scripts/format.sh)
- [scripts/format_extra_check.sh](scripts/format_extra_check.sh)
- [scripts/normalize_includes.py](scripts/normalize_includes.py)
- [scripts/statutory_holiday_process.py](scripts/statutory_holiday_process.py)
- [tests/test_backtest.py](tests/test_backtest.py)
- [tests/test_unit.py](tests/test_unit.py)

</details>



This page describes the code quality tooling, CI workflows, and test infrastructure used in the Qbot repository. It covers linting, static analysis, formatting enforcement, coverage reporting, and unit testing. For information about the release pipeline that runs after quality gates pass, see [Building & Releasing](#6.1). For the scheduled auto-trade workflow that runs after merge, see [Automated Trading](#5).

---

## Overview

Qbot uses a layered approach to code quality: formatting is enforced before code is reviewed, static analysis runs on every push and pull request, and test execution validates core data pipeline functionality. The tooling spans multiple languages — Python, Go, Bash, and C/C++ — each with its own formatter and linter.

**Quality gate summary:**

| Layer | Tool(s) | Trigger | File |
|---|---|---|---|
| Format check | `format_check.sh` + `format.sh` | push/PR to `main` | `pylint.yml` |
| Python lint | `flake8` | push/PR to `main` | `python-app.yml` |
| Python type check | `mypy` | push/PR to `main` | `python-app.yml` |
| Notebook lint | `nbqa black`, `nbqa pylint` | push/PR to `main` | `python-app.yml` |
| Unit tests | `pytest` | push/PR to `main` | `python-app.yml` |
| Coverage reporting | `orgoro/coverage`, cobertura | PR to `main` | `coverage.yml` |
| Static analysis | SonarCloud | push/PR to `main` | `sonarqube-scan.yml` |

---

## CI Workflow Details

The following diagram shows how the four quality-gate workflows map to their triggers and tools.

**CI Quality Gate Workflow Map**

```mermaid
graph TD
    PUSH["push to main"] --> PYLINT_WF["pylint.yml"]
    PUSH --> PYAPP_WF["python-app.yml"]
    PUSH --> SONAR_WF["sonarqube-scan.yml"]

    PR["pull_request to main"] --> PYLINT_WF
    PR --> PYAPP_WF
    PR --> SONAR_WF
    PR --> COV_WF["coverage.yml"]

    PYLINT_WF --> FORMAT_CHECK["format_check.sh"]
    FORMAT_CHECK --> FORMAT_SH["scripts/format.sh --git"]

    PYAPP_WF --> FLAKE8["flake8\n(E9, F63, F7, F82 errors)"]
    PYAPP_WF --> MYPY["mypy qlib\n--install-types"]
    PYAPP_WF --> NBQA["nbqa black + nbqa pylint\n(Jupyter notebooks)"]
    PYAPP_WF --> PYTEST["pytest"]
    PYAPP_WF --> NBCONVERT["jupyter nbconvert\nworkflow_by_code.ipynb"]

    COV_WF --> DOTNET_TEST["dotnet test\n--collect XPlat Code Coverage"]
    COV_WF --> COBERTURA["coverage.cobertura.xml\nirongut/CodeCoverageSummary"]
    COV_WF --> PR_COMMENT["marocchino/sticky-pull-request-comment"]

    SONAR_WF --> SONARCLOUD["sonarsource/sonarcloud-github-action\norg: UFund\nproject: ufund-me"]
```

Sources: [.github/workflows/pylint.yml](), [.github/workflows/python-app.yml](), [.github/workflows/sonarqube-scan.yml](), [.github/workflows/coverage.yml]()

---

### `pylint.yml` — Format Gate

[.github/workflows/pylint.yml]() runs on Python 3.9 and has a single step relevant to gate enforcement:

```
./.github/scripts/format_check.sh
```

Despite the workflow name, the `pylint` analysis step itself is commented out [.github/workflows/pylint.yml:38-40](). The actual enforcement is the format diff check (described below). The workflow is skipped for changes under `docs/` and `*.md` files.

Sources: [.github/workflows/pylint.yml]()

---

### `python-app.yml` — Lint, Type Check, and Tests

[.github/workflows/python-app.yml]() installs `flake8` and `pytest` plus the full `requirements.txt`, then runs four sequential checks:

1. **`flake8` (syntax errors):** Fails the build on `E9`, `F63`, `F7`, `F82` codes — syntax errors and undefined names. A second pass at `--exit-zero` reports all other warnings with `--max-complexity=18` and `--max-line-length=127`.

2. **`mypy` (type checking):** Targets the `qlib` module. Runs with `--install-types --non-interactive` first to populate stubs, then reruns with `--verbose`. Failures are tolerated (`|| true` on first pass) [.github/workflows/python-app.yml:42-44]().

3. **`nbqa` (notebook quality):** Checks Jupyter notebooks using `nbqa black . -l 120 --check --diff` and `nbqa pylint` with an extensive disabled-rule list [.github/workflows/python-app.yml:48-49]().

4. **`pytest`:** Runs the test suite discovered automatically.

5. **`nbconvert`:** Executes `pytrader/strategies/workflow_by_code.ipynb` as a post-data-download validation.

6. **Qlib workflow CLI:** Runs `python .github/scripts/qlib_workflow_cli.py` against the LightGBM Alpha158 YAML config.

Sources: [.github/workflows/python-app.yml]()

---

### `sonarqube-scan.yml` — SonarCloud Analysis

[.github/workflows/sonarqube-scan.yml]() uses `sonarsource/sonarcloud-github-action@master` with a full clone (`fetch-depth: 0`). Configuration parameters passed:

| Parameter | Value |
|---|---|
| `sonar.organization` | `UFund` |
| `sonar.projectKey` | `ufund-me` |
| `sonar.python.coverage.reportPaths` | `coverage.xml` |
| `sonar.verbose` | `true` |

The workflow reads `SONAR_TOKEN` from repository secrets. It runs on push to `main` and on all PR events (`opened`, `synchronize`, `reopened`).

Sources: [.github/workflows/sonarqube-scan.yml]()

---

### `coverage.yml` — Coverage Reporting

[.github/workflows/coverage.yml]() contains two jobs:

- **`coverage`:** Uses `orgoro/coverage@v3` to read a `coverage.xml` file and post results.
- **`Update_Coverage`:** Runs `dotnet test` with the `XPlat Code Coverage` collector to produce `coverage.cobertura.xml`, summarizes it using `irongut/CodeCoverageSummary@v1.3.0`, and posts the result as a sticky PR comment via `marocchino/sticky-pull-request-comment@v2`.

> **Note:** The scheduled cron trigger for `Update_Coverage` is commented out [.github/workflows/coverage.yml:6-8](). It currently only runs on PRs to `main`.

Sources: [.github/workflows/coverage.yml]()

---

## Code Formatting

### `format.sh` — Orchestrator

`scripts/format.sh` is the central formatting entry point. It dispatches to language-specific sub-scripts based on file extension and CLI flags.

**Format orchestrator dispatch logic:**

```mermaid
flowchart TD
    FORMAT_SH["scripts/format.sh"]

    FORMAT_SH --> GIT_MODE{"--git flag?"}
    GIT_MODE -->|"yes"| DIFF["git diff HEAD~1\n(changed files only)"]
    GIT_MODE -->|"no"| EXPLICIT["explicit paths"]

    DIFF --> RUN_FORMAT["run_format() per file"]
    EXPLICIT --> RUN_FORMAT

    RUN_FORMAT --> EXT{"file extension"}

    EXT -->|"*.py"| PYFMT["scripts/pyfmt.sh\n(-S flag in CI mode)"]
    EXT -->|"*.sh / *.bash"| SHFMT["scripts/shfmt.sh"]
    EXT -->|"*.go"| GOFMT["scripts/gofmt.sh"]
    EXT -->|"*.h *.cc *.cpp *.cu *.proto"| CLANG["scripts/clang_format.sh"]

    FORMAT_SH --> EXTRA["scripts/format_extra_check.sh\n(shellcheck + proto lint)"]
```

Sources: [scripts/format.sh](), [scripts/clang_format.sh]()

**CLI flags for `scripts/format.sh`:**

| Flag | Effect |
|---|---|
| `--git` | Format only files changed since `HEAD~1` |
| `-p` / `--python` | Python only |
| `-c` / `--cpp` | C/C++/CUDA/Proto only |
| `-b` / `--bash` | Bash only |
| `-g` / `--go` | Go only |
| `-a` / `--all` | All languages |
| `-S` / `--skip-str-norm-py` | Skip string quote normalization in Python |

In CI mode (`IS_CI=true`), the `-S` flag is always passed to `pyfmt` [scripts/format.sh:79-81]().

Sources: [scripts/format.sh:41-54](), [scripts/format.sh:73-110]()

---

### Language-Specific Formatters

| Script | Tool | Targets |
|---|---|---|
| `scripts/clang_format.sh` | `clang-format -i -style=file` | `*.h *.c *.hpp *.cpp *.hh *.cc *.hxx *.cxx *.cu *.proto *.pb.txt` |
| `scripts/pyfmt.sh` | `yapf` (configured via `.style.cfg`) | `*.py` |
| `scripts/shfmt.sh` | `shfmt` | `*.sh *.bash` |
| `scripts/gofmt.sh` | `gofmt` | `*.go` |

**`clang_format.sh`** calls `clang-format -i -style=file`, which reads `.clang-format` in the repo root. It parallelizes with `-P 8` when processing directories [scripts/clang_format.sh:51-52]().

**Python style** is governed by `.style.cfg`. Key settings:

| Setting | Value |
|---|---|
| `column_limit` | `79` |
| `indent_width` | `2` |
| `continuation_indent_width` | `2` |
| `split_before_logical_operator` | `True` |
| `split_before_bitwise_operator` | `True` |

Sources: [scripts/clang_format.sh](), [.style.cfg:1-10](), [.clang-format]()

---

### `format_check.sh` — Merge Commit Gate

[.github/scripts/format_check.sh]() is invoked by `pylint.yml`. It performs two checks:

1. **`check_merge_commit()`** [.github/scripts/format_check.sh:38-53](): Inspects the commit range `HEAD~1..HEAD` (or `CI_MERGE_REQUEST_DIFF_BASE_SHA..HEAD` in GitLab CI) for merge commits. If any exist, the check fails with the message: *"Merge commit should not exist in dev branch, please squash it first."*

2. **`check_code_formatted()`** [.github/scripts/format_check.sh:8-36](): After running `format.sh --git`, it inspects `git diff` for changes to `*.h`, `*.cc`, `*.cpp`, `*.cu`, `*.proto`, `*.py`, `*.sh`, and Bazel files. If any diffs remain, the check fails and prints instructions to run `scripts/format.sh --git` or `scripts/format.sh <files>` locally.

**`format_extra_check.sh`** is called at the end of `format.sh --git` [scripts/format.sh:207]() and adds:
- `run_shellcheck()`: runs `shellcheck -x` on any changed `.sh` files.
- `run_proto_lint()`: runs `buf lint` on changed `.proto` files, failing on unused imports.
- `proto_specific_dirs_check()`: ensures proto directories contain only `.proto`, `BUILD`, or `.md` files.

Sources: [.github/scripts/format_check.sh](), [scripts/format_extra_check.sh]()

---

## Static Analysis Configuration

### `.clang-tidy`

[.clang-tidy]() applies to C++ code. It enables a focused set of checks:

| Category | Checks |
|---|---|
| Performance | `performance-*` (all) |
| Readability | `readability-function-size`, `readability-identifier-naming` |
| Bugprone | `bugprone-use-after-move`, `bugprone-argument-comment`, `bugprone-assignment-in-if-condition`, and ~10 others |

Notable constraints:
- `readability-function-size.LineThreshold`: 300 lines
- `readability-function-size.StatementThreshold`: 300 statements
- Naming conventions: `CamelCase` for classes/structs, `lower_case` for variables/parameters, `k`-prefixed `CamelCase` for constants
- `WarningsAsErrors: "*"` — all enabled checks are treated as errors

Header filter: `*/Qbot/[core|engine|third_party|tests|]/*`

Sources: [.clang-tidy]()

---

## Test Suite

**Test infrastructure overview:**

```mermaid
graph TD
    PYTEST["pytest\n(python-app.yml)"]

    PYTEST --> TEST_UNIT["tests/test_unit.py\nTestDumpData(unittest.TestCase)"]
    PYTEST --> TEST_BT["tests/test_backtest.py\n(easyquant integration smoke test)"]

    TEST_UNIT --> SETUP["setUpClass()\nGetData().csv_data_cn(SOURCE_DIR)\nDumpDataAll(csv_path, qlib_dir)"]
    TEST_UNIT --> T0["test_0_dump_bin()\nDUMP_DATA.dump()"]
    TEST_UNIT --> T1["test_1_dump_calendars()\nD.calendar() vs day.txt"]
    TEST_UNIT --> T2["test_2_dump_instruments()\nD.list_instruments() vs SOURCE_DIR *.csv"]
    TEST_UNIT --> T3["test_3_dump_features()\nD.features(STOCK_NAMES, QLIB_FIELDS)"]
    TEST_UNIT --> T4["test_4_dump_features_simple()\nDumpDataFix + D.features([stock])"]
    TEST_UNIT --> TEARDOWN["tearDownClass()\nshutil.rmtree(DATA_DIR)"]

    TEST_BT --> ME["easyquant.MainEngine\nbroker=eastmoney\nquotation=online\nbar_type=1m"]
    TEST_BT --> LS["m.load_strategy()"]
    TEST_BT --> START["m.start()"]
```

Sources: [tests/test_unit.py](), [tests/test_backtest.py]()

### `tests/test_unit.py` — `TestDumpData`

[tests/test_unit.py]() is a `unittest.TestCase` subclass that tests the Qlib data pipeline end-to-end. It works in a temporary directory under `tests/test_dump_data/`.

**Test execution order** (prefixed numbers ensure ordering):

| Method | What it validates |
|---|---|
| `test_0_dump_bin` | `DumpDataAll.dump()` completes without error |
| `test_1_dump_calendars` | Calendar dates in `calendars/day.txt` match `D.calendar()` |
| `test_2_dump_instruments` | Instrument names from CSVs match `D.list_instruments()` |
| `test_3_dump_features` | `D.features()` returns non-empty DataFrame with correct columns |
| `test_4_dump_features_simple` | `DumpDataFix` produces same feature count and values as `DumpDataAll` |

The `setUpClass` method calls `GetData().csv_data_cn(SOURCE_DIR)` to fetch sample data, then initializes `qlib` with `expression_cache=None` and `dataset_cache=None` [tests/test_unit.py:47-51]().

Sources: [tests/test_unit.py]()

### `tests/test_backtest.py` — Integration Smoke Test

[tests/test_backtest.py]() is a smoke test that instantiates a full `easyquant.MainEngine` with `broker='eastmoney'`, `quotation='online'`, and `bar_type='1m'`, then calls `load_strategy()` and `start()`. It verifies that the engine initializes and strategy loading completes without throwing exceptions. It reads credentials from `account.json` (excluded from version control via `.gitignore`).

Sources: [tests/test_backtest.py]()

---

## Workflow Trigger Summary

```mermaid
graph LR
    subgraph "push to main"
        P1["pylint.yml\nformat_check.sh"]
        P2["python-app.yml\nflake8 + mypy + nbqa + pytest"]
        P3["sonarqube-scan.yml\nSonarCloud"]
    end

    subgraph "pull_request to main"
        PR1["pylint.yml"]
        PR2["python-app.yml"]
        PR3["sonarqube-scan.yml"]
        PR4["coverage.yml\ncobertura + PR comment"]
    end
```

Sources: [.github/workflows/pylint.yml:3-13](), [.github/workflows/python-app.yml:7-10](), [.github/workflows/sonarqube-scan.yml:6-11](), [.github/workflows/coverage.yml:7-11]()

---

# Page: Project Documentation

# Project Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COMMUNITY.md](COMMUNITY.md)
- [LICENSE](LICENSE)
- [docs/FQA.md](docs/FQA.md)
- [docs/Install_guide.md](docs/Install_guide.md)
- [docs/_coverpage.md](docs/_coverpage.md)
- [docs/_navbar.md](docs/_navbar.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/index.html](docs/index.html)
- [docs/statics/imgs/config_setting.jpg](docs/statics/imgs/config_setting.jpg)
- [docs/statics/imgs/email_config.jpg](docs/statics/imgs/email_config.jpg)
- [docs/statics/imgs/win_powershell.png](docs/statics/imgs/win_powershell.png)
- [scripts/gofmt.sh](scripts/gofmt.sh)

</details>



This page describes the structure, tooling, and deployment of the Qbot documentation website hosted at `ufund-me.github.io/Qbot`. It covers the Docsify site shell, navigation files, plugin stack, and the comment system. For information about CI/CD pipelines that build and release the application itself, see [6.1](#6.1). For code quality tooling, see [6.2](#6.2).

---

## Overview

The documentation is a static site powered by [Docsify](https://docsify.js.org/), a runtime Markdown renderer. There is no build step: `docs/index.html` is the single-page application shell that loads Markdown files from the repository on demand and renders them in the browser. The site is served by GitHub Pages from the `docs/` directory.

The entire doc site configuration lives in three places:

| File | Role |
|---|---|
| `docs/index.html` | Docsify app shell, all plugin script tags, `window.$docsify` config object |
| `docs/_coverpage.md` | Landing cover page content |
| `docs/_sidebar.md` | Left-hand navigation tree |
| `docs/_navbar.md` | Top navigation bar links |

Sources: [docs/index.html:1-338](), [docs/_coverpage.md:1-26](), [docs/_sidebar.md:1-25](), [docs/_navbar.md:1-6]()

---

## Site Shell: `docs/index.html`

The shell file performs three jobs: loads CSS, configures the Docsify runtime via `window.$docsify`, and loads all JavaScript plugins.

### `window.$docsify` Configuration

The configuration object is defined at [docs/index.html:115-191]().

| Option | Value | Effect |
|---|---|---|
| `name` | `'🤖 Qbot'` | Sidebar header title |
| `loadSidebar` | `true` | Reads `_sidebar.md` for navigation |
| `loadNavbar` | `true` | Reads `_navbar.md` for top bar |
| `coverpage` | `true` | Shows `_coverpage.md` as landing |
| `onlyCover` | `true` | Home URL shows only the cover, not the README underneath |
| `maxLevel` | `4` | Maximum heading depth extracted from documents |
| `subMaxLevel` | `3` | Maximum TOC depth in the sidebar |
| `auto2top` | `true` | Scrolls to top on page navigation |
| `topMargin` | `60` | Offset for fixed navbar |
| `externalLinkTarget` | `'_blank'` | All external links open in a new tab |
| `mergeNavbar` | `true` | On small screens, navbar collapses into sidebar |

**Route Aliasing**

The `alias` option [docs/index.html:122-125]() prevents Docsify from looking for per-directory sidebar/navbar files and always falls back to the root-level files:

```
'/.*/_sidebar.md' → '/_sidebar.md'
'/.*/_navbar.md'  → '/_navbar.md'
```

**Search Configuration**

Full-text search is configured at [docs/index.html:133-146]() with:
- `paths: 'auto'` — indexes all loaded pages
- Bilingual placeholders (Chinese and English)
- `maxAge: 86400000` — 24-hour cache for the search index
- `depth: 6` — indexes headings down to H6

Sources: [docs/index.html:115-191]()

---

## Navigation Files

### `_sidebar.md`

The sidebar defines the documentation taxonomy. It is a nested Markdown list of links. The current structure as of the checked-in file:

```
简介
序言
  └─ AI量化交易之美
01 新手指引
  └─ 安装手册
02 经典策略
  ├─ 布林线均值回归
  ├─ 多因子选股
  ├─ 小市值 / 指数增强 / 趋势指标 / Alpha对冲
  ├─ 基金4433法则
  ├─ 双均线策略 / 网络交易
03 智能策略
  ├─ 拐点交易 / 网格交易 / 涨停开板策略
  └─ AI模型库
04 常见问题
```

Sources: [docs/_sidebar.md:1-25]()

### `_navbar.md`

The top navigation bar provides five links [docs/_navbar.md:1-6]():

| Label | Target |
|---|---|
| 🏡 首页 | `README.md` |
| GitHub | `https://github.com/UFund-Me/Qbot` |
| 📕 关于 | `book_preface.md` |
| ⛷ 微信交流群 | WeChat group link |
| 🌌 Qbot Universe | `https://github.com/UFund-Me` |

Sources: [docs/_navbar.md:1-6]()

### `_coverpage.md`

The cover page [docs/_coverpage.md:1-26]() contains:
- An embedded YouTube iframe (`9eLR_GP1doM`) — the v1.0 introduction video
- The product tagline
- A `busuanzi` page-view and unique-visitor counter
- Two call-to-action links: **GitHub** and **Get Started** (pointing to `README.md`)

Sources: [docs/_coverpage.md:1-26]()

---

## Plugin Stack

The following diagram maps each runtime capability to the script that provides it.

**Docsify Plugin Dependency Map**

```mermaid
graph TD
    shell["docs/index.html"]

    subgraph "CSS"
        vuecss["docsify/lib/themes/vue.css"]
        gitalk_css["gitalk/dist/gitalk.css"]
        katex_css["katex@latest/dist/katex.min.css"]
        darklight_css["docsify-darklight-theme style.min.css"]
        sweetalert_css["sweetalert.min.css"]
    end

    subgraph "Core"
        docsify_js["docsify.min.js"]
    end

    subgraph "Plugins"
        search["search.min.js"]
        pagination["docsify-pagination"]
        katex_js["docsify-katex.js"]
        copy_code["docsify-copy-code"]
        zoom["zoom-image.min.js"]
        count["docsify-count"]
        darklight_js["docsify-darklight-theme index.min.js"]
        ga["ga.min.js"]
        busuanzi["busuanzi.pure.mini.js"]
        prism_bash["prism-bash.min.js"]
        prism_md["prism-markdown.min.js"]
        prism_nginx["prism-nginx.min.js"]
        prism_python["prism-python.js"]
        gitalk_js["gitalk.min.js"]
        sweetalert_js["sweetalert.min.js"]
        pwa["pwa.js"]
        carbon["docsify-plugin-carbon"]
    end

    shell --> vuecss
    shell --> gitalk_css
    shell --> katex_css
    shell --> darklight_css
    shell --> sweetalert_css
    shell --> docsify_js
    shell --> search
    shell --> pagination
    shell --> katex_js
    shell --> copy_code
    shell --> zoom
    shell --> count
    shell --> darklight_js
    shell --> ga
    shell --> busuanzi
    shell --> prism_bash
    shell --> prism_md
    shell --> prism_nginx
    shell --> prism_python
    shell --> gitalk_js
    shell --> sweetalert_js
    shell --> pwa
    shell --> carbon
```

Sources: [docs/index.html:11-20](), [docs/index.html:194-336]()

### Plugin Summary Table

| Plugin | CDN / Package | Capability |
|---|---|---|
| `docsify` | `unpkg.com/docsify` | Core Markdown-to-HTML runtime |
| `docsify-darklight-theme` | `cdn.jsdelivr.net` | Dark/light mode toggle button |
| `docsify-katex` | `cdn.jsdelivr.net` | LaTeX math rendering via KaTeX |
| `docsify/lib/plugins/search` | `cdn.jsdelivr.net` | Full-text search across all pages |
| `docsify-pagination` | `cdn.jsdelivr.net` | PREVIOUS / NEXT page navigation |
| `docsify-copy-code` | `cdn.jsdelivr.net` | Copy-to-clipboard button on code blocks |
| `docsify/lib/plugins/zoom-image` | `cdn.jsdelivr.net` | Click-to-zoom for images |
| `docsify-count` | `unpkg.com` | Word count display |
| `gitalk` | `unpkg.com/gitalk` | GitHub Issues-backed comment threads |
| `prismjs` | `unpkg.com` | Syntax highlighting (bash, markdown, nginx, Python) |
| `busuanzi` | `ibruce.info` | Page-view and unique-visitor counters |
| `sweetalert` | `cdn.bootcss.com` | "Copied!" toast on text copy |
| `docsify/lib/plugins/ga` | `cdn.jsdelivr.net` | Google Analytics (UA-164658031-2) |
| Service Worker `pwa.js` | local | Offline caching |

Sources: [docs/index.html:194-336]()

---

## Comment System (Gitalk)

The site uses **Gitalk**, which stores comments as GitHub Issues. Two separate Gitalk instances are configured in the shell, serving different purposes.

**Gitalk Instance Relationship**

```mermaid
graph LR
    subgraph "docs/index.html"
        cfg1["gitalkConfig\n(lines 104-113)"]
        cfg2["Gitalk constructor\n(lines 229-244)"]
        hook["hook.doneEach callback\n(lines 165-188)"]
    end

    subgraph "GitHub Repos"
        repo_cpp["Charmve/CppMaster\nissues"]
        repo_qbot["UFund-Me/Qbot\nissues"]
    end

    hook -- "renders per-page\ngitalk-container-{label}" --> cfg1
    cfg1 -- "clientID c41595e..." --> repo_cpp
    cfg2 -- "clientID 5946897..." --> repo_qbot
```

### Instance 1: Per-Page Comments via `hook.doneEach`

Defined at [docs/index.html:104-113]() and rendered by the `hook.doneEach` callback at [docs/index.html:165-188]().

| Property | Value |
|---|---|
| `clientID` | `c41595e0999dd2834af4` |
| `repo` | `CppMaster` |
| `owner` | `Charmve` |
| `admin` | `['Charmve']` |
| `id` | `location.pathname` (unique per URL path) |

The `hook.doneEach` callback:
1. Reads the current route's leaf path component as `label`.
2. Removes any existing `.gitalk-container` elements.
3. Creates a new `div#gitalk-container-{label}`.
4. Appends it to `.content`.
5. Instantiates and renders a new `Gitalk` with `id` set to `label` or `"home"`.

This mechanism ensures each Markdown page gets its own isolated GitHub Issue thread.

### Instance 2: Hash-Based Comments

Defined at [docs/index.html:229-253]().

| Property | Value |
|---|---|
| `clientID` | `5946897f0bdd40ed547b` |
| `repo` | `Qbot` |
| `owner` | `UFund-Me` |
| `admin` | `['Charmve']` |
| `id` | Extracted from `location.hash` via regex `/#(.*?)([?]|$)/` |
| `labels` | `['Gitalk']` |
| `perPage` | `50` |

A `window.onhashchange` handler reloads the page whenever the base URL changes (not just the hash fragment), preventing a stale Gitalk instance from persisting across full page navigations.

Sources: [docs/index.html:104-113](), [docs/index.html:165-188](), [docs/index.html:229-253]()

---

## Dark/Light Theme Toggle

The dark/light toggle button is styled at [docs/index.html:80-96]() using the CSS custom property `--toogleImage` (sic, upstream package name). The button is positioned absolutely at `left: 10px; top: 2px` and uses `background-image` for the toggle icon with a CSS transition.

The JavaScript entrypoint for the theme is loaded last, at [docs/index.html:332]():

```
//cdn.jsdelivr.net/npm/docsify-darklight-theme@latest/dist/index.min.js
```

Sources: [docs/index.html:80-96](), [docs/index.html:332]()

---

## Copy Notification

Whenever the user copies text from the page, `document.body.oncopy` fires at [docs/index.html:259-264]() and triggers a SweetAlert modal asking users to preserve attribution and link to the GitHub repository.

Sources: [docs/index.html:259-264]()

---

## PWA / Offline Support

A service worker is registered at [docs/index.html:326-330]():

```javascript
if (typeof navigator.serviceWorker !== 'undefined') {
  navigator.serviceWorker.register('pwa.js')
}
```

This enables offline reading of previously visited pages. The `pwa.js` file must exist at `docs/pwa.js` relative to the site root.

Sources: [docs/index.html:326-330]()

---

## Documentation Content Layout

The following diagram shows how the navigation files relate to the Markdown content files they reference.

**Navigation to Content Mapping**

```mermaid
graph TD
    index["docs/index.html\n(Docsify shell)"]

    index -- "loadSidebar" --> sidebar["docs/_sidebar.md"]
    index -- "loadNavbar" --> navbar["docs/_navbar.md"]
    index -- "coverpage" --> cover["docs/_coverpage.md"]

    sidebar --> readme["README.md"]
    sidebar --> install["01-新手指引/Install_guide.md"]
    sidebar --> boll["02-经典策略/01-股票/布林线均值回归.md"]
    sidebar --> multifactor["02-经典策略/01-股票/多因子选股.md"]
    sidebar --> smallcap["02-经典策略/01-股票/小市值.md"]
    sidebar --> indexenh["02-经典策略/01-股票/指数增强.md"]
    sidebar --> trend["02-经典策略/01-股票/趋势指标.md"]
    sidebar --> alpha["02-经典策略/01-股票/Alpha对冲.md"]
    sidebar --> f4433["02-经典策略/02-基金/4433法则.md"]
    sidebar --> dualma["02-经典策略/03-期货/双均线策略.md"]
    sidebar --> grid_fut["02-经典策略/03-期货/网络交易.md"]
    sidebar --> inflect["03-智能策略/拐点交易.md"]
    sidebar --> grid_ai["03-智能策略/网格交易.md"]
    sidebar --> limitup["03-智能策略/涨停开板策略.md"]
    sidebar --> modelzoo["03-智能策略/model_zoo.md"]
    sidebar --> fqa["04-常见问题/FQA.md"]

    navbar --> readme2["README.md"]
    navbar --> bookpref["book_preface.md"]
```

Sources: [docs/_sidebar.md:1-25](), [docs/_navbar.md:1-6](), [docs/index.html:115-131]()

---

## Analytics and Traffic Tracking

Two Google Analytics properties are configured:

| Location | Property ID | Method |
|---|---|---|
| `window.$docsify.ga` [docs/index.html:152]() | `UA-164658031-2` | Docsify GA plugin |
| Inline `ga()` calls [docs/index.html:32-40]() | `UA-46895817-2` | Direct `analytics.js` integration |

The `busuanzi` script at [docs/index.html:226]() provides a public visit counter displayed on `_coverpage.md`. The counter elements use ids `busuanzi_value_site_pv` (page views) and `busuanzi_value_site_uv` (unique visitors), both initially hidden with `display:none` and revealed by the busuanzi script after the count is fetched.

Sources: [docs/index.html:32-40](), [docs/index.html:152](), [docs/index.html:226](), [docs/_coverpage.md:15-21]()

---

## Hosting

The site is served by GitHub Pages from the `docs/` directory of the `UFund-Me/Qbot` repository. No build step is required. Deployment is automatic upon push to the default branch. The public URL is `ufund-me.github.io/Qbot`.

The `docs/Install_guide.md` and `docs/FQA.md` files are example content pages referenced by the sidebar under `01-新手指引` and `04-常见问题` respectively.

Sources: [docs/Install_guide.md:1-10](), [docs/FQA.md:1-10]()

---

# Page: Community & Contribution

# Community & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.md](.github/ISSUE_TEMPLATE/bug-report.md)
- [.github/ISSUE_TEMPLATE/feature-request.md](.github/ISSUE_TEMPLATE/feature-request.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci-release.yml](.github/workflows/ci-release.yml)
- [.github/workflows/qbot-release.yml](.github/workflows/qbot-release.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [COMMUNITY.md](COMMUNITY.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [LICENSE](LICENSE)
- [docs/FQA.md](docs/FQA.md)
- [docs/Install_guide.md](docs/Install_guide.md)
- [docs/_navbar.md](docs/_navbar.md)
- [docs/_sidebar.md](docs/_sidebar.md)
- [docs/statics/imgs/config_setting.jpg](docs/statics/imgs/config_setting.jpg)
- [docs/statics/imgs/email_config.jpg](docs/statics/imgs/email_config.jpg)
- [docs/statics/imgs/win_powershell.png](docs/statics/imgs/win_powershell.png)
- [monitoring.py](monitoring.py)
- [tests/test_trade.py](tests/test_trade.py)

</details>



This page covers community resources, contribution workflow, issue and PR templates, the `CONTRIBUTING.md` and `DEVELOPMENT.md` guidelines, and the project license.

## Overview

Qbot is an open-source AI quantitative investment platform under the [UFund-Me](https://github.com/UFund-Me) GitHub organization. Contributions are accepted as code PRs, strategy additions, documentation improvements, and bug/feature reports via GitHub Issues.

**Diagram: Contribution Channels and Files**

```mermaid
flowchart TB
    subgraph "GitHub Repository"
        CONTRIBUTING[".github/CONTRIBUTING.md"]
        DEVELOPMENT["DEVELOPMENT.md"]
        BUG_TPL[".github/ISSUE_TEMPLATE/bug-report.md"]
        FEAT_TPL[".github/ISSUE_TEMPLATE/feature-request.md"]
        PR_TPL[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    subgraph "Contribution Types"
        CodePR["Code Pull Requests"]
        IssuesBugs["Bug Reports"]
        IssuesFeat["Feature Requests"]
        DocPR["Documentation PRs"]
    end

    subgraph "Community Channels"
        GH["GitHub UFund-Me/Qbot"]
        WeChat["WeChat Group (Yida_Zhang2)"]
        Sponsors["GitHub Sponsors (Charmve)"]
        Docs["Docsify Docs Site"]
    end

    CodePR --> PR_TPL
    IssuesBugs --> BUG_TPL
    IssuesFeat --> FEAT_TPL
    DocPR --> CONTRIBUTING

    PR_TPL --> GH
    BUG_TPL --> GH
    FEAT_TPL --> GH
    CONTRIBUTING --> GH
    DEVELOPMENT --> GH

    GH --> WeChat
    GH --> Sponsors
    GH --> Docs
```

Sources: [CONTRIBUTING.md:1-26](), [DEVELOPMENT.md:1-36](), [docs/_navbar.md:1-6](), [.github/ISSUE_TEMPLATE/bug-report.md:1-35](), [.github/ISSUE_TEMPLATE/feature-request.md:1-25](), [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

## How to Contribute

`CONTRIBUTING.md` describes three contribution tracks:

| Track | Description |
|---|---|
| **Developer** | Code PRs targeting issues, TODOs, or new features |
| **Product Design** | Competitor analysis and UX proposals |
| **Promotion** | WeChat group operations and cross-platform outreach |

Sources: [CONTRIBUTING.md:1-26]()

### Developer Contribution Workflow

**Diagram: Developer Contribution Workflow and CI Checks**

```mermaid
flowchart LR
    subgraph "Local Development"
        A["Fork & Clone"]
        B["Create Branch"]
        C["Make Changes"]
        D["Run format.sh --git"]
        E["Write/Run Tests (pytest)"]
        F["Commit & Push"]
    end

    subgraph "GitHub"
        PR["Pull Request\n(.github/PULL_REQUEST_TEMPLATE.md)"]
        subgraph "CI Workflows"
            PYLINT["pylint.yml\nformat_check.sh"]
            PYAPP["python-app.yml\nflake8 + mypy + pytest"]
            SONAR["sonarqube-scan.yml"]
            COV["coverage.yml\ncobertura"]
        end
        MERGE["Merge to main"]
    end

    A --> B --> C --> D --> E --> F --> PR
    PR --> PYLINT
    PR --> PYAPP
    PR --> SONAR
    PR --> COV
    PYLINT --> MERGE
    PYAPP --> MERGE
    SONAR --> MERGE
    COV --> MERGE
```

Key steps from `CONTRIBUTING.md`:

1. **Before coding**: Read `DEVELOPMENT.md` for the design overview.
2. **During development**: Follow the code style enforced by `./scripts/format.sh --git`.
3. **After development**: Run regression, unit, and functional tests before submitting an MR.
4. Unit test submissions are especially appreciated.

Sources: [CONTRIBUTING.md:1-26](), [DEVELOPMENT.md:1-36]()

### DEVELOPMENT.md Quick-Start

`DEVELOPMENT.md` documents the layered architecture and languages used:

**Diagram: Layered Architecture from DEVELOPMENT.md**

```mermaid
flowchart TD
    EXT["Extension Layer\nqbot/extension/\nQInvestool, fund-strategies, web-extension"]
    ANA["Analysis Layer\nqbot/analyser/\nindicators, algo, evaluation"]
    NOT["Notification Layer\nqbot/notify/\nemail, SMS, WeChat, DingTalk"]
    ENG["Engine Layer\nqbot/engine/\nbacktest, simulation, live trading"]
    INT["Interface Layer\nqbot/engine/trading/\nmulti-platform broker adapters"]
    STR["Strategy Layer\nqbot/strategy/\nmulti-factor, ML, RL, DL"]
    DAT["Data Layer\nqbot/data/\ndata acquisition abstraction"]

    EXT --> ANA
    ANA --> NOT
    NOT --> ENG
    ENG --> INT
    INT --> STR
    STR --> DAT
```

**Development languages:**

| Component | Language |
|---|---|
| Main application, strategies, engine | Python (wxPython GUI) |
| `investool` analysis tool | Go |
| `fund-strategies` web app | JavaScript (React/npm) |
| Browser extension | JavaScript |

References:
- wxPython docs: `https://wizardforcel.gitbooks.io/wxpy-in-action/content/6.html`
- Frontend/backend separation is documented in `DEVELOPMENT.md`

Sources: [DEVELOPMENT.md:1-36]()

## Community Resources

### Communication Channels

| Channel | Purpose | Reference |
|---|---|---|
| **GitHub Issues** | Bug reports, feature requests | `.github/ISSUE_TEMPLATE/` |
| **GitHub Sponsors** | Financial support (`Charmve`) | `docs/_sidebar.md` |
| **WeChat Group** | Real-time community support | `docs/_navbar.md` |
| **Docsify Docs** | Documentation and tutorials | `docs/` (served at ufund-me.github.io/Qbot) |
| **FAQ** | Common issues and workarounds | `docs/FQA.md` |

The WeChat group link is exposed in the documentation navbar at [docs/_navbar.md:4]() and the account handle `Yida_Zhang2` is referenced in `docs/Install_guide.md` for trading account setup assistance.

Sources: [docs/_navbar.md:1-6](), [docs/_sidebar.md:23](), [docs/FQA.md:1-10]()

## GitHub Issue and PR Templates

### Bug Report Template

Located at [.github/ISSUE_TEMPLATE/bug-report.md:1-35](), the bug report template prompts for:

| Field | Notes |
|---|---|
| Bug Description | Clear description of the bug |
| To Reproduce | Step-by-step reproduction steps |
| Expected Behavior | What should have happened |
| Screenshot | Error messages or unexpected output |
| Environment | Qbot version, Python version, OS, commit number |
| Additional Notes | Any other relevant context |

To collect environment info automatically, run:
```
cd scripts && python collect_info.py all
```

Sources: [.github/ISSUE_TEMPLATE/bug-report.md:1-35]()

### Feature Request Template

Located at [.github/ISSUE_TEMPLATE/feature-request.md:1-25](), the feature request template asks for:

| Field | Notes |
|---|---|
| Feature Description | Concise description of the proposed feature |
| Motivation | Application scenario, related papers or repos, other relevant info |
| Alternatives | Alternative approaches considered |
| Additional Notes | Context or screenshots |

Sources: [.github/ISSUE_TEMPLATE/feature-request.md:1-25]()

### Pull Request Template

Located at [.github/PULL_REQUEST_TEMPLATE.md:1-26](), the PR template includes:

| Field | Notes |
|---|---|
| Description | Detailed description of changes |
| Motivation and Context | Related issues, problem being solved |
| How Has This Been Tested | Checklist: pipeline test and/or custom tests |
| Screenshots of Test Results | Pipeline test + custom test results |
| Types of Changes | Fix bugs / Add new feature / Update documentation |

The PR checklist references:
```
pytest Qbot/tests/test_all_pipeline.py
```
New features must include tests. Custom test scripts go under the `tests/` folder.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-26]()

## Sponsorship

The `docs/_sidebar.md` includes a direct link to GitHub Sponsors (`github.com/sponsors/Charmve`). The `COMMUNITY.md` file notes the project's presence on Trendshift.

Sources: [docs/_sidebar.md:23](), [COMMUNITY.md:1-4]()

## License

Qbot is released under the **MIT License**, Copyright (c) 2022 UFund-Me.

The license grants permission to use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, with no restrictions other than preserving the copyright and license notice in all copies.

See [LICENSE:1-21]() for the full text.

Sources: [LICENSE:1-21]()

## Contributing to Documentation

Documentation is a crucial part of the Qbot project. You can contribute to:

1. **User Guides**: Helping new users get started with Qbot
2. **Strategy Documentation**: Explaining trading strategies and their implementation
3. **Tutorials**: Creating step-by-step guides for specific tasks
4. **Translations**: Making documentation available in different languages

Sources: [README.md:662-664](), [README.md:716]()

## Community Code of Conduct

While contributing to Qbot, all community members are expected to:

1. **Be Respectful**: Treat others with respect and consideration
2. **Be Collaborative**: Work together to improve the project
3. **Be Mindful**: Consider the impact of your contributions and communications
4. **Focus on Value**: Prioritize contributions that add value to the project

Sources: [README.md:732-734]()

## Disclaimer for Community Contributions

It's important to note that trading strategies and automated tools provided by the community are for convenience only and do not represent actual trading returns. No content in the project constitutes investment advice. The market involves risks, and investment should be approached with caution.

Sources: [README.md:816-818]()