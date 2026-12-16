<!-- source: DeepWiki mcp.deepwiki.com · repo UFund-Me/Qbot · page 1 Overview · fetched 2026-11-12 -->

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

