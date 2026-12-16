<!-- source: DeepWiki mcp.deepwiki.com · repo georgezouq/awesome-ai-in-finance · page 7 Research & Educational Resources · fetched 2026-11-12 -->

# Research & Educational Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chinese.md](chinese.md)

</details>



This document covers the curated collection of academic papers, courses, books, research tools, and articles that support learning and research in AI-driven finance. The repository organizes educational materials across multiple dimensions: theoretical foundations (academic papers), structured learning (courses and books), practical analysis tools (research frameworks), and supplementary insights (articles and blogs).

For practical trading strategy implementations, see [Strategies & Research](#4). For production deployment tools, see [Trading Systems & Implementation](#5).

---

## Resource Organization Structure

The educational resources in this repository are organized into four primary categories within [README.md:51-187]() and supplementary Chinese-language resources in [chinese.md:21-26](). The following diagram shows how these resources are structured in the codebase:

```mermaid
graph TB
    subgraph "README.md Structure"
        README["README.md<br/>Main Resource List"]
        
        PAPERS["## Papers<br/>Lines 51-63<br/>14 Academic Papers"]
        COURSES["## Courses & Books & Blogs<br/>Lines 65-78<br/>12 Educational Resources"]
        RESEARCH["## Research Tools<br/>Lines 178-187<br/>8 Analysis Tools"]
        ARTICLES["## Articles<br/>Lines 257-261<br/>3 Supplementary Articles"]
    end
    
    subgraph "chinese.md Structure"
        CN["chinese.md<br/>Chinese Resources"]
        CN_ART["## 文章<br/>Lines 21-26<br/>4 Chinese Articles"]
    end
    
    README --> PAPERS
    README --> COURSES
    README --> RESEARCH
    README --> ARTICLES
    
    CN --> CN_ART
    
    PAPERS -.Theory Foundation.-> COURSES
    COURSES -.Structured Learning.-> RESEARCH
    RESEARCH -.Practical Application.-> ARTICLES
```

**Sources**: [README.md:51-261](), [chinese.md:21-26]()

---

## Academic Papers Taxonomy

The papers section [README.md:51-63]() contains 14 foundational academic publications organized by research domain and chronological development:

```mermaid
graph LR
    subgraph "Historical Foundations"
        BACHELIER["The Theory of Speculation<br/>L. Bachelier, 1900<br/>Line 53"]
        OSBORNE["Brownian Motion in Stock Market<br/>Osborne, 1959<br/>Line 54"]
    end
    
    subgraph "Reinforcement Learning Core"
        RL_1994["Reinforcement Learning<br/>for Trading, 1994<br/>Line 57"]
        RL_2015["RL Techniques in<br/>Algorithmic Trading, 2015<br/>Line 55"]
        PORTFOLIO["Deep RL Framework for<br/>Portfolio Management<br/>Line 56"]
        GAME["Financial Trading as Game<br/>Deep RL Approach<br/>Line 59"]
    end
    
    subgraph "Modern Applications"
        ML_TRADING["Machine Learning<br/>for Trading<br/>Line 60"]
        TEN_APPS["Ten Financial Applications<br/>of ML, 2018<br/>Line 61"]
        FINRL["FinRL Library, 2020<br/>Line 62"]
        ENSEMBLE["Ensemble Strategy, 2020<br/>Line 63"]
    end
    
    subgraph "Risk & Crisis Theory"
        CRISIS["Dragon-Kings Black Swans<br/>Prediction of Crises<br/>Line 58"]
    end
    
    BACHELIER --> OSBORNE
    OSBORNE --> RL_1994
    RL_1994 --> RL_2015
    RL_2015 --> PORTFOLIO
    PORTFOLIO --> GAME
    GAME --> ML_TRADING
    ML_TRADING --> TEN_APPS
    TEN_APPS --> FINRL
    FINRL --> ENSEMBLE
```

### Paper Categories and Key Contributions

| Category | Papers | Line References | Key Focus Areas |
|----------|--------|-----------------|-----------------|
| **Foundational Theory** | Bachelier (1900), Osborne (1959) | [README.md:53-54]() | Stochastic processes, Brownian motion in markets |
| **Reinforcement Learning** | 5 papers (1994-2020) | [README.md:55-57,59,62-63]() | RL algorithms for trading, portfolio optimization, ensemble methods |
| **Risk Management** | Dragon-Kings paper | [README.md:58]() | Power law distributions, crisis prediction |
| **Applied ML** | Machine Learning for Trading, Ten Applications | [README.md:60-61]() | Risk-averse strategies, broad ML applications in finance |
| **Modern Frameworks** | FinRL papers | [README.md:62-63]() | DRL libraries, automated trading implementations |

**Sources**: [README.md:51-63]()

---

## Educational Materials Structure

The courses and books section [README.md:65-78]() provides structured learning paths through 12 educational resources:

```mermaid
graph TB
    subgraph "Online Courses - Lines 68-70"
        NYU["NYU: Advanced Methods of<br/>Reinforcement Learning in Finance<br/>Line 68"]
        UDACITY["Udacity: AI for Trading<br/>Line 69"]
        CFTE["AI in Finance (CFTE)<br/>Learn Fintech Online<br/>Line 70"]
    end
    
    subgraph "Books & Frameworks - Lines 71-76"
        ADV_TRADING["Advanced-Deep-Trading<br/>GitHub Project<br/>Line 71"]
        ADV_ML["Advances in Financial<br/>Machine Learning<br/>Line 72"]
        GEN_AI["Build Financial Software<br/>with Generative AI<br/>Line 73"]
        FIN_AI["Financial AI in Practice<br/>Line 74"]
        INVEST["Investing for Programmers<br/>Line 75"]
        MASTERING["Mastering Python for Finance<br/>Line 76"]
    end
    
    subgraph "Specialized Resources - Lines 67, 77-78"
        QUANT_RES["QuantResearch<br/>Strategies & Backtests<br/>Line 67"]
        MLSYS["MLSys-NYU-2022<br/>ML in Finance Course Materials<br/>Line 77"]
        CRYPTO_PRED["Train and Deploy Serverless API<br/>Crypto Price Prediction<br/>Line 78"]
    end
    
    NYU --> ADV_ML
    UDACITY --> FIN_AI
    CFTE --> GEN_AI
    
    ADV_ML --> ADV_TRADING
    GEN_AI --> CRYPTO_PRED
    
    QUANT_RES -.Practical Examples.-> ADV_TRADING
    MLSYS -.Course Materials.-> NYU
```

### Educational Resource Types

| Type | Count | Lines | Description |
|------|-------|-------|-------------|
| **MOOCs** | 3 | [README.md:68-70]() | Coursera (NYU), Udacity, CFTE online courses |
| **Technical Books** | 6 | [README.md:72-76]() | ML/AI in finance, Python implementations, generative AI |
| **GitHub Learning Projects** | 3 | [README.md:67,71,77-78]() | Open-source learning repositories with code examples |

**Sources**: [README.md:65-78]()

---

## Research Tools Ecosystem

The research tools section [README.md:178-187]() catalogs 8 software packages for quantitative analysis:

```mermaid
graph TB
    subgraph "Core Analysis Tools"
        TENSORTRADE["TensorTrade<br/>RL Trading Framework<br/>Line 181"]
        PYFOLIO["pyfolio<br/>Portfolio & Risk Analytics<br/>Line 184"]
        ALPHALENS["alphalens<br/>Predictive Factor Analysis<br/>Line 185"]
        EMPYRICAL["empyrical<br/>Financial Metrics<br/>Line 186"]
    end
    
    subgraph "Research Platforms"
        SYNTHICAL["Synthical<br/>AI-Powered Research Environment<br/>Line 180"]
        MLQUANT["ML-Quant<br/>Quant Resources Aggregator<br/>Line 182"]
        JAQS["JAQS<br/>Quant Strategies Platform<br/>Line 183"]
        ZVT["zvt<br/>Zero Vector Trader<br/>Line 187"]
    end
    
    PYFOLIO -.uses.-> EMPYRICAL
    ALPHALENS -.uses.-> EMPYRICAL
    
    TENSORTRADE -.backtesting.-> PYFOLIO
    MLQUANT -.research.-> SYNTHICAL
```

### Tool Categories and Dependencies

| Tool | Category | Primary Function | Line Reference |
|------|----------|------------------|----------------|
| **TensorTrade** | Training | RL agent training for trading | [README.md:181]() |
| **pyfolio** | Analytics | Portfolio performance and risk analysis | [README.md:184]() |
| **alphalens** | Analytics | Alpha factor performance evaluation | [README.md:185]() |
| **empyrical** | Metrics | Financial risk/performance calculations | [README.md:186]() |
| **Synthical** | Platform | AI-powered collaborative research | [README.md:180]() |
| **ML-Quant** | Aggregator | Curated quant resources from ArXiv, SSRN | [README.md:182]() |
| **JAQS** | Platform | Open-source strategy research framework | [README.md:183]() |
| **zvt** | System | Zero vector trading system | [README.md:187]() |

**Dependency Relationships**: 
- `pyfolio` and `alphalens` both depend on `empyrical` for metric calculations [README.md:184-186]()
- `empyrical` is described as "Used by Zipline and pyfolio" [README.md:186]()

**Sources**: [README.md:178-187]()

---

## Learning Pathway Diagram

This diagram maps how resources connect to form complete learning pathways from theory to practice:

```mermaid
graph TB
    subgraph "Theoretical Foundation"
        PAPERS_HIST["Historical Papers<br/>Bachelier, Osborne<br/>Lines 53-54"]
        PAPERS_RL["RL Papers<br/>Trading & Portfolio<br/>Lines 55-57, 59, 62-63"]
    end
    
    subgraph "Structured Education"
        COURSE_NYU["NYU RL Finance Course<br/>Line 68"]
        COURSE_UDACITY["Udacity AI Trading<br/>Line 69"]
        BOOK_ADV["Advances in Financial ML<br/>Line 72"]
        BOOK_PYTHON["Mastering Python Finance<br/>Line 76"]
    end
    
    subgraph "Practical Tools & Frameworks"
        TENSORTRADE_TOOL["TensorTrade<br/>RL Training<br/>Line 181"]
        PYFOLIO_TOOL["pyfolio<br/>Analytics<br/>Line 184"]
        QUANT_RES["QuantResearch<br/>Backtests & Strategies<br/>Line 67"]
    end
    
    subgraph "Applied Research"
        ADV_TRADING["Advanced-Deep-Trading<br/>Experiments<br/>Line 71"]
        MLSYS["MLSys-NYU-2022<br/>Course Materials<br/>Line 77"]
        CRYPTO_DEPLOY["Crypto Prediction Deploy<br/>MLOps Tutorial<br/>Line 78"]
    end
    
    PAPERS_HIST --> PAPERS_RL
    PAPERS_RL --> COURSE_NYU
    PAPERS_RL --> BOOK_ADV
    
    COURSE_NYU --> ADV_TRADING
    COURSE_NYU --> MLSYS
    
    BOOK_ADV --> ADV_TRADING
    BOOK_PYTHON --> CRYPTO_DEPLOY
    
    COURSE_UDACITY --> TENSORTRADE_TOOL
    ADV_TRADING --> TENSORTRADE_TOOL
    
    TENSORTRADE_TOOL --> PYFOLIO_TOOL
    QUANT_RES --> PYFOLIO_TOOL
    
    MLSYS -.course materials.-> COURSE_NYU
    ADV_TRADING -.implements.-> BOOK_ADV
```

**Sources**: [README.md:53-78,180-187]()

---

## Supplementary Articles & Blogs

### English Articles

The articles section [README.md:257-261]() contains three supplementary resources:

| Article Title | Description | Line |
|---------------|-------------|------|
| **The-Economist** | GitHub repository of The Economist articles | [README.md:259]() |
| **nyu-mlif-notes** | NYU machine learning in finance course notes | [README.md:260]() |
| **Using LSTMs to Turn Feelings Into Trades** | Quantopian webinar on sentiment analysis with LSTMs | [README.md:261]() |

### Chinese Articles (文章)

The Chinese resources file [chinese.md:21-26]() provides four foundational articles in Chinese:

| Article Title (Chinese) | Topic | Line |
|-------------------------|-------|------|
| Maury Osborne和三文鱼的故事 | Historical context of quantitative finance | [chinese.md:23]() |
| 布朗运动、伊藤引理——细说Black-Scholes公式的前世今生（上篇）| Brownian motion and Ito's lemma (Part 1) | [chinese.md:24]() |
| 布朗运动、伊藤引理——细说Black-Scholes公式的前世今生（下篇）| Brownian motion and Ito's lemma (Part 2) | [chinese.md:25]() |
| 趋势策略小试牛刀，海龟交易体系的构建 | Turtle Trading system construction | [chinese.md:26]() |

**Sources**: [README.md:257-261](), [chinese.md:21-26]()

---

## Resource Access Patterns

This diagram shows how users typically navigate through educational resources based on their learning objectives:

```mermaid
graph TD
    START["User Entry Point<br/>README.md Contents"]
    
    START --> GOAL{Learning Goal?}
    
    GOAL -->|Theory| PAPERS_SEC["## Papers<br/>Line 51"]
    GOAL -->|Structured Learning| COURSES_SEC["## Courses & Books<br/>Line 65"]
    GOAL -->|Practical Analysis| RESEARCH_SEC["## Research Tools<br/>Line 178"]
    GOAL -->|Insights| ARTICLES_SEC["## Articles<br/>Line 257"]
    
    PAPERS_SEC --> PAPERS_RL_FOCUS["RL Trading Papers<br/>Lines 55-57, 62-63"]
    PAPERS_SEC --> PAPERS_HIST_FOCUS["Historical Foundations<br/>Lines 53-54"]
    
    COURSES_SEC --> MOOC["Online Courses<br/>NYU, Udacity<br/>Lines 68-69"]
    COURSES_SEC --> BOOKS["Books<br/>Financial ML, Python<br/>Lines 72-76"]
    COURSES_SEC --> GITHUB_LEARN["GitHub Projects<br/>QuantResearch, MLSys<br/>Lines 67, 77"]
    
    RESEARCH_SEC --> RL_TRAIN["TensorTrade<br/>RL Training<br/>Line 181"]
    RESEARCH_SEC --> ANALYTICS["pyfolio, alphalens<br/>Performance Analysis<br/>Lines 184-185"]
    RESEARCH_SEC --> PLATFORMS["JAQS, Synthical<br/>Research Platforms<br/>Lines 180, 183"]
    
    ARTICLES_SEC --> EN_ARTICLES["English Articles<br/>NYU Notes, LSTM Sentiment<br/>Lines 259-261"]
    
    PAPERS_RL_FOCUS -.recommends.-> MOOC
    MOOC -.implements.-> GITHUB_LEARN
    GITHUB_LEARN -.uses.-> RL_TRAIN
    RL_TRAIN -.evaluates with.-> ANALYTICS
    
    BOOKS -.practical guide.-> GITHUB_LEARN
    EN_ARTICLES -.supplements.-> MOOC
```

**Sources**: [README.md:8-29,51-261]()

---

## Cross-Reference with Other Resource Categories

Educational resources in this section serve as foundational knowledge for other sections of the repository:

```mermaid
graph LR
    subgraph "Educational Resources - Page 7"
        PAPERS["Papers<br/>RL & Portfolio Theory"]
        COURSES["Courses & Books<br/>Structured Learning"]
        TOOLS["Research Tools<br/>Analysis Frameworks"]
    end
    
    subgraph "Applied Sections - Other Pages"
        AGENTS["Agents<br/>Page 2<br/>nofx, TradingAgents"]
        LLMS["LLMs<br/>Page 3<br/>FinGPT, PIXIU"]
        STRATEGIES["Strategies<br/>Page 4<br/>70+ Implementations"]
        SYSTEMS["Trading Systems<br/>Page 5<br/>zipline, backtrader"]
        DATA["Data Sources<br/>Page 6<br/>Quandl, Tushare"]
    end
    
    PAPERS -.theory foundation.-> STRATEGIES
    PAPERS -.RL algorithms.-> AGENTS
    
    COURSES -.implementations.-> STRATEGIES
    COURSES -.frameworks.-> SYSTEMS
    
    TOOLS -.backtesting.-> SYSTEMS
    TOOLS -.performance metrics.-> STRATEGIES
    TOOLS -.data analysis.-> DATA
    
    STRATEGIES -.uses.-> AGENTS
    STRATEGIES -.uses.-> LLMS
```

**Sources**: [README.md:1-277]()

---

## Research Tool Integration Example

The following diagram illustrates how research tools integrate with trading strategy development workflow:

```mermaid
graph TB
    subgraph "Data Layer"
        DATA_SRC["Data Sources<br/>Page 6"]
    end
    
    subgraph "Research Tools - Page 7"
        EMPYRICAL_NODE["empyrical<br/>Financial Metrics<br/>Line 186"]
        PYFOLIO_NODE["pyfolio<br/>Portfolio Analytics<br/>Line 184"]
        ALPHALENS_NODE["alphalens<br/>Factor Analysis<br/>Line 185"]
        TENSORTRADE_NODE["TensorTrade<br/>RL Training<br/>Line 181"]
    end
    
    subgraph "Strategy Development - Page 4"
        STRAT_DEV["Strategy Implementation<br/>Time Series, Portfolio, HFT"]
    end
    
    subgraph "Trading Systems - Page 5"
        BACKTEST["Backtesting<br/>zipline, backtrader"]
        LIVE["Live Trading<br/>pylivetrader"]
    end
    
    DATA_SRC --> TENSORTRADE_NODE
    DATA_SRC --> STRAT_DEV
    
    TENSORTRADE_NODE --> STRAT_DEV
    
    STRAT_DEV --> BACKTEST
    
    BACKTEST --> PYFOLIO_NODE
    BACKTEST --> ALPHALENS_NODE
    
    PYFOLIO_NODE --> EMPYRICAL_NODE
    ALPHALENS_NODE --> EMPYRICAL_NODE
    
    PYFOLIO_NODE -.feedback.-> STRAT_DEV
    ALPHALENS_NODE -.feedback.-> STRAT_DEV
    
    BACKTEST -.if successful.-> LIVE
```

**Integration Points**:
- **TensorTrade** [README.md:181]() trains RL agents that become strategies
- **pyfolio** [README.md:184]() evaluates backtest results from zipline/backtrader
- **alphalens** [README.md:185]() analyzes predictive factors before strategy implementation
- **empyrical** [README.md:186]() provides underlying metrics for pyfolio and alphalens

**Sources**: [README.md:178-187]()

---

## Resource Maturity and Popularity Indicators

The repository uses star emoji (🌟) to indicate resource quality and popularity. Distribution across educational resources:

| Star Rating | Papers | Courses & Books | Research Tools | Total |
|-------------|--------|-----------------|----------------|-------|
| 🌟🌟🌟 | 0 | 0 | 0 | 0 |
| 🌟🌟 | 0 | 0 | 1 (TensorTrade) | 1 |
| 🌟 | 0 | 1 (QuantResearch) | 0 | 1 |
| No stars | 14 | 11 | 7 | 32 |

**Notable Starred Resources**:
- **TensorTrade** (🌟🌟): Trade efficiently with reinforcement learning [README.md:181]()
- **QuantResearch** (🌟): Quantitative analysis, strategies and backtests [README.md:67]()

**Sources**: [README.md:51-187]()

---

## Chinese Educational Resources

The Chinese resources [chinese.md:21-26]() focus on foundational concepts:

```mermaid
graph TB
    CN_SECTION["chinese.md<br/>## 文章 Section<br/>Lines 21-26"]
    
    ART1["Maury Osborne Story<br/>Quantitative Finance History<br/>Line 23"]
    ART2["Black-Scholes Part 1<br/>Brownian Motion, Ito Lemma<br/>Line 24"]
    ART3["Black-Scholes Part 2<br/>Formula Derivation<br/>Line 25"]
    ART4["Turtle Trading<br/>Trend Strategy Construction<br/>Line 26"]
    
    CN_SECTION --> ART1
    CN_SECTION --> ART2
    CN_SECTION --> ART3
    CN_SECTION --> ART4
    
    ART1 -.historical context.-> ART2
    ART2 -.continued in.-> ART3
    ART4 -.practical application.-> ART2
```

These articles complement the English academic papers by providing:
- **Historical Context**: Maury Osborne's contributions to quantitative finance
- **Theoretical Foundation**: Black-Scholes formula derivation in accessible Chinese
- **Practical Application**: Turtle Trading system as example of trend-following strategies

**Sources**: [chinese.md:21-26]()

---

## Recommended Learning Sequence

Based on the resource organization and cross-references:

### Phase 1: Theoretical Foundation
1. Read historical papers: Bachelier (1900), Osborne (1959) [README.md:53-54]()
2. Study RL papers: 1994 paper → 2015 investigation [README.md:55,57]()
3. Explore Black-Scholes articles (Chinese resources) [chinese.md:24-25]()

### Phase 2: Structured Learning
1. Enroll in NYU or Udacity courses [README.md:68-69]()
2. Read "Advances in Financial Machine Learning" [README.md:72]()
3. Study QuantResearch examples [README.md:67]()

### Phase 3: Practical Implementation
1. Install and explore TensorTrade for RL training [README.md:181]()
2. Use pyfolio and alphalens for analysis [README.md:184-185]()
3. Follow Advanced-Deep-Trading experiments [README.md:71]()

### Phase 4: Applied Research
1. Study FinRL library papers [README.md:62-63]()
2. Work through MLSys-NYU-2022 materials [README.md:77]()
3. Deploy crypto prediction API tutorial [README.md:78]()

**Sources**: [README.md:51-187]()

---

## Summary Statistics

| Category | Count | Line Range | Description |
|----------|-------|------------|-------------|
| **Academic Papers** | 14 | [README.md:51-63]() | Foundational research papers |
| **Courses** | 3 | [README.md:68-70]() | Online courses (MOOCs) |
| **Books** | 6 | [README.md:72-76]() | Technical books on ML/AI in finance |
| **GitHub Learning Projects** | 3 | [README.md:67,71,77-78]() | Open-source educational repositories |
| **Research Tools** | 8 | [README.md:178-187]() | Software for quantitative analysis |
| **English Articles** | 3 | [README.md:257-261]() | Supplementary articles and notes |
| **Chinese Articles** | 4 | [chinese.md:21-26]() | Foundational concepts in Chinese |
| **Total Resources** | 41 | - | Complete educational catalog |

**Sources**: [README.md:51-261](), [chinese.md:21-26]()

---

