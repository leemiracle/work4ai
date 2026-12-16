<!-- source: DeepWiki mcp.deepwiki.com · repo georgezouq/awesome-ai-in-finance · page 9 Chinese Resources (中文资源) · fetched 2026-11-12 -->

# Chinese Resources (中文资源)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chinese.md](chinese.md)

</details>



## Purpose and Scope

This document covers the Chinese-language resources and China-specific tools available in the repository, as documented in [chinese.md](). The Chinese resources provide a **localized subset** of AI in finance tools focused on the Chinese market ecosystem, including specialized APIs for Chinese exchanges, broker integrations, and educational content in Chinese. This is **not a translation** of the main English resources (documented in [Overview](#1)), but rather a curated collection emphasizing China-specific infrastructure and practical tools.

For comprehensive international resources across agents, LLMs, and global strategies, see [Overview](#1). For general trading strategies applicable to any market, see [Trading Strategies & Research](#4).

**Sources:** [chinese.md:1-31](), [README.md:1-6]()

---

## Resource Architecture

The Chinese resources file is organized into four distinct categories, each addressing specific needs of Chinese quantitative traders. The structure is significantly more focused than the English version, with approximately 15 resources compared to 200+ in the main list.

```mermaid
graph TB
    subgraph "chinese.md Structure"
        ROOT["chinese.md<br/>Root Document"]
        
        STRAT["策略 Section<br/>Lines 9-13"]
        TOOLS["工具 Section<br/>Lines 15-19"]
        ARTICLES["文章 Section<br/>Lines 21-26"]
        OTHER["其他 Section<br/>Lines 28-30"]
    end
    
    subgraph "Strategy Resources"
        FINBERT["FinBERT<br/>github.com/valuesimplex/FinBERT"]
        RLSTOCK["RL-Stock<br/>github.com/wangshub/RL-Stock"]
        SSQ["ssq<br/>github.com/Liang-yc/ssq"]
    end
    
    subgraph "Tool Resources"
        WONDER["wondertrader<br/>github.com/wondertrader/wondertrader"]
        EASY["easytrader<br/>github.com/shidenggui/easytrader"]
        OPENCTP["openctp<br/>github.com/krenx1983/openctp"]
    end
    
    subgraph "Article Resources"
        ART1["Maury Osborne Story"]
        ART2["Black-Scholes Formula Part 1"]
        ART3["Black-Scholes Formula Part 2"]
        ART4["Turtle Trading System"]
    end
    
    subgraph "Other Resources"
        AWESOMEQUANT["awesome-quant-china<br/>github.com/thuquant/awesome-quant"]
    end
    
    ROOT --> STRAT
    ROOT --> TOOLS
    ROOT --> ARTICLES
    ROOT --> OTHER
    
    STRAT --> FINBERT
    STRAT --> RLSTOCK
    STRAT --> SSQ
    
    TOOLS --> WONDER
    TOOLS --> EASY
    TOOLS --> OPENCTP
    
    ARTICLES --> ART1
    ARTICLES --> ART2
    ARTICLES --> ART3
    ARTICLES --> ART4
    
    OTHER --> AWESOMEQUANT
```

**Sources:** [chinese.md:1-31]()

---

## Resource Categories Overview

The following table summarizes the content organization within `chinese.md`:

| Category | Chinese Name | Lines | Resource Count | Primary Focus |
|----------|--------------|-------|----------------|---------------|
| Strategies | 策略 | 9-13 | 3 | AI/ML models for Chinese markets |
| Tools | 工具 | 15-19 | 3 | Trading infrastructure for Chinese exchanges |
| Articles | 文章 | 21-26 | 4 | Educational content on quant finance |
| Others | 其他 | 28-30 | 1 | Additional Chinese resource collections |

**Sources:** [chinese.md:9-30]()

---

## Strategies (策略)

The strategy section contains three projects focused on applying machine learning to Chinese market trading scenarios.

### FinBERT - Financial Domain Language Model

**Repository:** `github.com/valuesimplex/FinBERT`  
**Location:** [chinese.md:11]()

FinBERT is a BERT-architecture-based pre-trained language model specifically designed for the financial domain. It provides four key capabilities:

| Capability | Description |
|------------|-------------|
| Financial News Classification | 金融短讯 - Classification of financial news articles |
| Industry Type Classification | 行业类型分类 - Categorization by industry sector |
| Financial Sentiment Analysis | 金融情绪分类 - Sentiment classification for financial texts |
| Named Entity Recognition | 命名实体识别 - NER for financial domain entities |

This tool is marked with 🌟 indicating high quality/popularity within the Chinese finance AI community.

### RL-Stock - Deep Reinforcement Learning for Trading

**Repository:** `github.com/wangshub/RL-Stock`  
**Location:** [chinese.md:12]()

RL-Stock demonstrates how to use deep reinforcement learning for automated stock trading (如何用深度强化学习自动炒股). This project is marked with 🌟 and serves as an educational resource for understanding RL applications in Chinese stock markets.

### SSQ - Lottery Prediction with Neural Networks

**Repository:** `github.com/Liang-yc/ssq`  
**Location:** [chinese.md:13]()

An experimental project using neural networks and LSTM to predict lottery numbers (双色球 - Double Color Ball lottery). While not strictly a trading strategy, it demonstrates time series prediction techniques applicable to financial forecasting.

**Sources:** [chinese.md:9-13]()

---

## Tools (工具)

The tools section focuses on practical infrastructure for connecting to Chinese exchanges and brokers. These are China-specific solutions not found in the English resources.

```mermaid
graph LR
    subgraph "Chinese Market Ecosystem"
        MARKETS["Chinese Markets<br/>A-Shares, Futures"]
        BROKERS["Chinese Brokers<br/>Tonghuashun, Guojin<br/>Huatai, Xueqiu"]
        EXCHANGES["Exchanges<br/>Shanghai, Shenzhen<br/>Futures Exchanges"]
    end
    
    subgraph "Connection Tools"
        WT["wondertrader<br/>Lines 17"]
        ET["easytrader<br/>Lines 18"]
        OCT["openctp<br/>Lines 19"]
    end
    
    subgraph "Trading Capabilities"
        BACKTEST["Backtesting"]
        LIVE["Live Trading"]
        AUTO["Auto Trading"]
        FOLLOW["Strategy Following"]
    end
    
    MARKETS --> WT
    BROKERS --> ET
    EXCHANGES --> OCT
    
    WT --> BACKTEST
    WT --> LIVE
    
    ET --> AUTO
    ET --> FOLLOW
    
    OCT --> LIVE
```

### wondertrader - Integrated Quantitative Framework

**Repository:** `github.com/wondertrader/wondertrader`  
**Location:** [chinese.md:17]()

wondertrader is described as a "量化研发交易一站式框架" (one-stop quantitative research and trading framework). It provides end-to-end capabilities from strategy research to live trading execution, specifically designed for the Chinese market environment.

### easytrader - Automated Trading for Chinese Brokers

**Repository:** `github.com/shidenggui/easytrader`  
**Location:** [chinese.md:18]()

easytrader provides programmatic trading interfaces for multiple Chinese broker clients:

| Supported Broker | Chinese Name | Functionality |
|------------------|--------------|---------------|
| Tonghuashun | 同花顺 | Automated stock/fund trading |
| Guojin | 国金 | Automated stock/fund trading |
| Huatai | 华泰 | Automated stock/fund trading |
| Xueqiu | 雪球 | Portfolio tracking |

**Key Features:**
- Automatic IPO subscription (自动打新)
- Strategy following from JoinQuant and RiceQuant (跟踪 joinquant/ricequant 模拟交易)
- Real portfolio tracking on Xueqiu (实盘雪球组合)
- Quantitative trading components (量化交易组件)

### openctp - CTP Open Platform

**Repository:** `github.com/krenx1983/openctp`  
**Location:** [chinese.md:19]()

openctp provides a unified CTP (Comprehensive Trading Platform) API interface for accessing multiple Chinese securities and futures markets:

**Supported Channels:**
- ZhongTai Securities XTP (中泰证券XTP)
- Huaxin Securities Qidian (华鑫证券奇点)
- Dongfang Securities OST (东方证券OST)
- Dongfang Fortune EMT (东方财富证券EMT)
- Interactive Brokers TWS (盈透证券TWS)

**Market Coverage:**
- A-Shares (A股)
- Hong Kong stocks (港股)
- US stocks (美股)
- Futures (期货)
- Options (期权)

The platform allows CTP programs to seamlessly connect to various stock trading systems (CTP程序可以无缝对接各股票柜台), providing a standardized interface across different brokers.

**Sources:** [chinese.md:15-19]()

---

## Educational Articles (文章)

The articles section provides Chinese-language educational content on foundational quantitative finance concepts. These resources bridge theoretical knowledge with practical application.

### Article Summary

| Article Title | Topic | Source |
|---------------|-------|--------|
| Maury Osborne和三文鱼的故事 | Origins of quantitative finance theory | Zhihu |
| 布朗运动、伊藤引理——细说Black-Scholes公式的前世今生（上篇） | Black-Scholes formula fundamentals (Part 1) | Zhihu |
| 布朗运动、伊藤引理——细说Black-Scholes公式的前世今生（下篇） | Black-Scholes formula fundamentals (Part 2) | Zhihu |
| 趋势策略小试牛刀，海龟交易体系的构建 | Turtle Trading System construction | RiceQuant |

### Content Overview

#### Maury Osborne Story
**Location:** [chinese.md:23]()  
An introductory article explaining the historical foundations of quantitative finance through the work of Maury Osborne, making complex concepts accessible through storytelling.

#### Black-Scholes Formula Series
**Locations:** [chinese.md:24-25]()  
A two-part series explaining the mathematical foundations of the Black-Scholes option pricing model, covering:
- **Part 1:** Brownian motion (布朗运动) and Itô's lemma (伊藤引理) fundamentals
- **Part 2:** Application to the Black-Scholes formula derivation

These articles correspond to the academic paper referenced in the English resources at [README.md:53]().

#### Turtle Trading System
**Location:** [chinese.md:26]()  
A practical tutorial on implementing the famous Turtle Trading trend-following system, hosted on the RiceQuant platform. This provides hands-on experience with a proven quantitative strategy.

**Sources:** [chinese.md:21-26]()

---

## Additional Resources (其他)

### awesome-quant-china

**Repository:** `github.com/thuquant/awesome-quant`  
**Location:** [chinese.md:30]()

A comprehensive collection of Chinese quantitative resources (中文量化资源). This external repository serves as a complementary resource list focused on the Chinese quantitative finance ecosystem, providing additional tools, strategies, and educational materials not included in this repository.

**Sources:** [chinese.md:28-30]()

---

## Relationship to English Resources

The Chinese resources differ significantly from the English resources in both scope and focus:

```mermaid
graph TB
    subgraph "README.md - English Resources"
        EN_SCOPE["200+ Resources<br/>8 Categories"]
        EN_AGENTS["Agents: 5 projects"]
        EN_LLMS["LLMs: 10 projects"]
        EN_PAPERS["Papers: 20+"]
        EN_STRAT["Strategies: 70+"]
        EN_DATA["Data: 15+"]
        EN_TRADING["Trading Systems: 20+"]
        EN_API["APIs: 10+"]
    end
    
    subgraph "chinese.md - Chinese Resources"
        CN_SCOPE["~15 Resources<br/>4 Categories"]
        CN_STRAT["Strategies: 3<br/>FinBERT, RL-Stock"]
        CN_TOOLS["Tools: 3<br/>wondertrader, easytrader, openctp"]
        CN_ART["Articles: 4<br/>Educational Content"]
        CN_OTHER["Others: 1<br/>awesome-quant-china"]
    end
    
    subgraph "Specialization Focus"
        CHINA_MKT["Chinese Market<br/>Infrastructure"]
        CHINA_LANG["Chinese Language<br/>Content"]
        CHINA_BROKER["Chinese Broker<br/>Integration"]
    end
    
    EN_SCOPE -.broader scope.-> CN_SCOPE
    EN_TRADING -.subset.-> CN_TOOLS
    EN_STRAT -.subset.-> CN_STRAT
    
    CN_TOOLS --> CHINA_MKT
    CN_TOOLS --> CHINA_BROKER
    CN_ART --> CHINA_LANG
    CN_STRAT --> CHINA_LANG
```

### Key Differences

| Aspect | English Resources | Chinese Resources |
|--------|------------------|-------------------|
| **Scale** | 200+ items | ~15 items |
| **Scope** | Global markets | China-focused |
| **Tool Focus** | International exchanges | Chinese brokers/exchanges |
| **Language Models** | GPT-4, FinGPT, PIXIU | FinBERT (Chinese) |
| **APIs** | IbPy, PENDAX (global) | openctp, easytrader (China) |
| **Educational Content** | Academic papers | Practical Chinese articles |
| **Market Access** | General strategies | CTP API, Chinese broker integration |

### Complementary Nature

The Chinese resources **complement** rather than duplicate the English resources:

1. **Infrastructure Specialization:** Tools like `openctp` [chinese.md:19]() and `easytrader` [chinese.md:18]() provide critical infrastructure for accessing Chinese markets that is not covered in the English resources.

2. **Language Localization:** `FinBERT` [chinese.md:11]() is specifically trained on Chinese financial texts, addressing needs not met by English-focused LLMs in [README.md:37-49]().

3. **Educational Accessibility:** Chinese-language articles [chinese.md:21-26]() make complex concepts accessible to Chinese speakers, complementing English academic papers in [README.md:51-63]().

**Sources:** [README.md:1-277](), [chinese.md:1-31]()

---

## Market-Specific Integration Points

The following diagram illustrates how Chinese-specific tools integrate with the broader AI trading ecosystem:

```mermaid
graph TB
    subgraph "Data Sources"
        TUSHARE["Tushare<br/>README.md:166"]
        CHINA_DATA["Chinese Market Data<br/>A-Shares, Futures"]
    end
    
    subgraph "Chinese Tools Layer"
        OPENCTP["openctp<br/>chinese.md:19<br/>CTP API Bridge"]
        EASYTRADER["easytrader<br/>chinese.md:18<br/>Broker Automation"]
        WONDER["wondertrader<br/>chinese.md:17<br/>Integrated Framework"]
    end
    
    subgraph "Strategy Layer"
        FINBERT["FinBERT<br/>chinese.md:11<br/>NLP for Chinese"]
        RLSTOCK["RL-Stock<br/>chinese.md:12<br/>RL Trading"]
        GLOBAL_STRAT["Global Strategies<br/>README.md:80-158"]
    end
    
    subgraph "Execution"
        CHINA_BROKERS["Chinese Brokers<br/>Tonghuashun, Huatai<br/>Guojin, Xueqiu"]
        CHINA_EXCHANGES["Chinese Exchanges<br/>Shanghai, Shenzhen<br/>Futures Markets"]
    end
    
    TUSHARE --> FINBERT
    TUSHARE --> RLSTOCK
    CHINA_DATA --> WONDER
    
    FINBERT --> WONDER
    RLSTOCK --> EASYTRADER
    GLOBAL_STRAT --> WONDER
    
    OPENCTP --> CHINA_EXCHANGES
    EASYTRADER --> CHINA_BROKERS
    WONDER --> OPENCTP
    WONDER --> EASYTRADER
```

### Integration Points Detail

| Chinese Tool | Corresponding English Tool | Integration Purpose |
|--------------|---------------------------|---------------------|
| `openctp` | IbPy [README.md:236]() | Exchange API access |
| `easytrader` | pylivetrader [README.md:207]() | Live trading automation |
| `wondertrader` | zipline [README.md:198]() + backtrader [README.md:201]() | Backtesting + live trading |
| `Tushare` | Quandl [README.md:164]() | Historical market data |
| `FinBERT` | FinGPT [README.md:44]() | Financial NLP |

**Sources:** [chinese.md:1-31](), [README.md:160-240]()

---

## Usage Recommendations

### For Chinese Market Traders

1. **Start with Tools:** Begin with `openctp` [chinese.md:19]() or `easytrader` [chinese.md:18]() to establish market connectivity
2. **Data Access:** Use `Tushare` [README.md:166]() for Chinese market historical data
3. **Strategy Development:** Apply `RL-Stock` [chinese.md:12]() approaches or adapt global strategies from [README.md:80-158]()
4. **NLP Applications:** Leverage `FinBERT` [chinese.md:11]() for Chinese financial text analysis
5. **Educational Foundation:** Read the Black-Scholes articles [chinese.md:24-25]() for theoretical understanding

### For Global Traders Interested in Chinese Markets

1. **Infrastructure Requirements:** Understand that Chinese markets require specialized tools (`openctp`, `easytrader`) not covered in standard international trading libraries
2. **Language Barriers:** Chinese financial texts require models like `FinBERT` rather than English-trained LLMs
3. **Regulatory Considerations:** Chinese broker integration through `easytrader` handles market-specific requirements
4. **Extended Resources:** Consult `awesome-quant-china` [chinese.md:30]() for comprehensive Chinese ecosystem coverage

**Sources:** [chinese.md:1-31](), [README.md:1-277]()

---

## File Structure Summary

The Chinese resources are maintained as a single focused document:

```
Repository Root
├── README.md (123.38 importance) - English resources, 200+ items
└── chinese.md (10.67 importance) - Chinese resources, ~15 items
    ├── Lines 1-8: Header and navigation
    ├── Lines 9-13: 策略 (Strategies) section
    ├── Lines 15-19: 工具 (Tools) section  
    ├── Lines 21-26: 文章 (Articles) section
    └── Lines 28-30: 其他 (Others) section
```

**Navigation Links:**
- English resources link: [README.md:6]() → `[[中文资源](./chinese.md)]`
- Chinese to English link: [chinese.md:7]() → `[[English Resource](./README.md)]`

**Sources:** [chinese.md:1-31](), [README.md:1-6]()