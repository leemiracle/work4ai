# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



The `awesome-quant` repository is a curated, high-quality collection of libraries, packages, and resources tailored for Quantitative Finance (Quants). It serves as a central hub for open-source tools across various programming languages, facilitating financial data analysis, alpha factor research, derivatives pricing, and algorithmic trading.

## Purpose and Scope

The project maintains a "source of truth" in `README.md` which is then processed by a Python-based pipeline to generate a feature-rich companion website at [awesome-quant.com](https://awesome-quant.com/). The scope includes:

*   **Numerical Computing**: Foundational libraries for linear algebra and statistics.
*   **Financial Instruments**: Pricing engines for fixed income, equity, FX, and credit derivatives.
*   **Backtesting & Trading**: Frameworks for event-driven or vectorised strategy simulation.
*   **Data Integration**: Connectors for market data providers (e.g., Yahoo Finance, Bloomberg, Quandl).
*   **Risk & Portfolio Management**: Tools for VaR calculation, optimization, and performance attribution.

Sources: [README.md:1-26](), [CLAUDE.md:5-9]()

## System Architecture

The repository employs an automated pipeline to enrich simple markdown entries with live metadata (stars, last commit dates) from GitHub, PyPI, and CRAN.

### Content Logic & Data Flow

The diagram below bridges the natural language entries in `README.md` to the code entities that process them.

```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        Entry["'- [Name](URL) - Description.'"]
        LangHeader["'## Language'"]
        CatHeader["'### Category'"]
    end

    subgraph "Code Entity Space (Processing Pipeline)"
        Parse["parse.py: main()"]
        Regex["Regex: ^\s*- \[(.*)\]\((.*)\) - (.*)$"]
        ProjectClass["class Project (Thread Worker)"]
        GitHubAPI["PyGithub API Client"]
        OutputCSV["site/projects.csv"]
    end

    Entry -->|Parsed by| Regex
    Regex -->|Instantiates| ProjectClass
    LangHeader -->|Context for| Parse
    ProjectClass -->|Fetches Metadata| GitHubAPI
    ProjectClass -->|Writes Row| OutputCSV
    OutputCSV -->|Input for| Gen["site/generate.py"]
    Gen -->|Renders| Web["Static HTML Site"]
```

Sources: [CLAUDE.md:11-18](), [CONTRIBUTING.md:5-40](), [pyproject.toml:8-12]()

## Organization and Taxonomy

Resources are organized using a hierarchical structure:
1.  **Language**: Top-level headings (e.g., `## Python`, `## R`, `## Julia`).
2.  **Functional Category**: Sub-headings (e.g., `### Trading & Backtesting`, `### Risk Analysis`).
3.  **Resource Entry**: Individual list items following a strict markdown format to ensure machine-readability.

### Key Language Ecosystems

| Language | Primary Focus in Repository | Key Libraries Mentioned |
| :--- | :--- | :--- |
| **Python** | Data science, ML, and general-purpose quant research. | `numpy`, `pandas`, `QuantLib`, `Zipline` |
| **R** | Statistical modeling and academic financial research. | `xts`, `quantmod`, `PerformanceAnalytics` |
| **Julia** | High-performance numerical computing. | `DifferentialEquations.jl`, `Optim.jl` |
| **C++/C#** | Low-latency execution and enterprise pricing engines. | `QuantLib`, `Lean` |

Sources: [README.md:7-25](), [README.md:28-100](), [CLAUDE.md:37-53]()

## Website Generation & Maintenance

The companion website is generated through a multi-stage process involving metadata extraction and static site rendering.

### The Build Pipeline

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        MD["README.md"]
        Cran["cranscrape.py"]
        Topic["topic.py"]
    end

    subgraph "Processing (parse.py)"
        Parser["parse.py"]
        GH["GitHub API"]
        CSV["site/projects.csv"]
    end

    subgraph "Deployment"
        Gen["site/generate.py"]
        GHPages["GitHub Pages"]
    end

    MD --> Parser
    Cran -->|cran.csv| Parser
    Topic -->|GitHub Search| Parser
    Parser <--> GH
    Parser --> CSV
    CSV --> Gen
    Gen --> GHPages
```

*   **`parse.py`**: The core engine. It uses `PyGithub` and multithreading to fetch repository statistics. It enforces the entry format defined in `CONTRIBUTING.md`.
*   **`site/generate.py`**: Transforms the processed `projects.csv` into a searchable, filterable HTML interface with support for dark mode.
*   **Automation**: GitHub Actions (`.github/workflows/build.yml`) execute this pipeline daily to ensure star counts and "last updated" dates remain current.

Sources: [CLAUDE.md:11-23](), [CONTRIBUTING.md:41-47]()

## Navigation
For deeper technical dives, see the following sections:
*   **[Resource Organization](#2)**: Detailed breakdown of the taxonomy.
*   **[Website Generation System](#3)**: Deep dive into `parse.py` and `generate.py`.
*   **[Development and Contribution](#4)**: How to add new resources and the PR review automation.

---

# Page: Resource Organization

# Resource Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the categorization and structural logic of the quantitative finance resources within the `awesome-quant` repository. The organization follows a language-first taxonomy, further subdivided by functional utility (e.g., backtesting, risk analysis, pricing). This structure ensures that quants can navigate the extensive list based on their preferred stack and specific financial engineering requirements.

For technical details on how this structure is programmatically parsed and rendered, see [Website Generation System](#3).

## Hierarchical Organization by Language and Function

The repository is structured as a nested hierarchy defined in `README.md`. The top-level divisions are programming languages, followed by functional sub-categories that group libraries by their role in the quantitative workflow.

### Organization Overview Diagram

```mermaid
graph TD
    ROOT["README.md"] --> LANGS["## Languages (TOC)"]
    ROOT --> SECT_PY["## Python"]
    ROOT --> SECT_R["## R"]
    ROOT --> SECT_OTH["## Other Languages (Julia, Java, etc.)"]
    ROOT --> SECT_FRM["## Frameworks"]
    ROOT --> SECT_EDU["## Reproducing Works, Training & Books"]
    
    SECT_PY --> PY_SUB["### Functional Sub-categories"]
    PY_SUB --> PY_NUM["Numerical Libraries"]
    PY_SUB --> PY_FIN["Financial Instruments"]
    PY_SUB --> PY_TRD["Trading & Backtesting"]
    
    SECT_R --> R_SUB["### Functional Sub-categories"]
    R_SUB --> R_NUM["Numerical Libraries"]
    R_SUB --> R_FIN["Financial Instruments"]
```

Sources: [README.md:7-25]()

## Python Resources Organization

Python is the most prominent language in the repository, featuring 13 distinct sub-categories. This granularity reflects Python's dominance in data science and algorithmic trading.

### Python Categories Diagram

```mermaid
graph TD
    PY["## Python"] --> NUM["### Numerical Libraries & Data Structures"]
    PY --> FIN["### Financial Instruments and Pricing"]
    PY --> IND["### Indicators"]
    PY --> TRB["### Trading & Backtesting"]
    PY --> RSK["### Risk Analysis"]
    PY --> FCT["### Factor Analysis"]
    PY --> SNT["### Sentiment Analysis"]
    PY --> QRE["### Quant Research Environment"]
    PY --> TMS["### Time Series"]
    PY --> CAL["### Calendars"]
    PY --> DAT["### Data Sources"]
    PY --> EXL["### Excel Integration"]
    PY --> VIZ["### Visualization"]
```

Sources: [README.md:28-294]()

### Python Category Highlights
- **Numerical Libraries**: Foundation tools like `numpy`, `scipy`, `pandas`, and `polars` [README.md:32-35]().
- **Financial Instruments**: Pricing engines and valuation tools such as `PyQL`, `FinancePy`, and `gs-quant` [README.md:48-58]().
- **Trading & Backtesting**: Strategy execution frameworks including `zipline`, `backtrader`, and `freqtrade` [README.md:95-126]().
- **Data Sources**: API wrappers for market data like `yfinance` and `pandas-datareader` [README.md:216-218]().

For a full breakdown of Python packages, see [Python Resources](#2.1).

## R Resources Organization

R resources are organized into 9 functional categories, emphasizing statistical modeling and time-series analysis which are traditional strengths of the R ecosystem.

### R Categories Diagram

```mermaid
graph TD
    R["## R"] --> RNUM["### Numerical Libraries & Data Structures"]
    R --> RDAT["### Data Sources"]
    R --> RFIN["### Financial Instruments and Pricing"]
    R --> RTRD["### Trading"]
    R --> RBCK["### Backtesting"]
    R --> RRSK["### Risk Analysis"]
    R --> RFCT["### Factor Analysis"]
    R --> RTMS["### Time Series"]
    R --> RCAL["### Calendars"]
```

Sources: [README.md:295-400]()

### R Category Highlights
- **Numerical & Data**: Packages like `xts` and `zoo` for handling irregular time series [README.md:299-302]().
- **Financial Instruments**: The `Rmetrics` suite and `RQuantLib` for derivatives [README.md:315-321]().
- **Risk & Performance**: The industry-standard `PerformanceAnalytics` package [README.md:357]().

For details on R-specific packages and CRAN integration, see [R Resources](#2.2).

## Other Programming Languages

The repository tracks quantitative resources across a diverse range of languages, from high-performance systems languages (C++, Rust) to functional languages (Haskell) and enterprise environments (Java, C#).

| Language | Category Heading in README | Key Resource Examples |
| :--- | :--- | :--- |
| **Julia** | `## Julia` | `Lucky.jl`, `QuantLib.jl` |
| **Java** | `## Java` | `Strata`, `JQuantLib` |
| **JavaScript** | `## JavaScript` | `finance.js`, `ccxt` |
| **C++** | `## CPP` | `QuantLib`, `TradeFrame` |
| **Rust** | `## Rust` | `Barter`, `RustQuant` |
| **Matlab** | `## Matlab` | `QUANTAXIS` |

Sources: [README.md:401-521]()

For more information on these ecosystems, see [Other Programming Languages](#2.3).

## Cross-Language Frameworks

The `## Frameworks` section lists tools that transcend a single language, often providing core engines in C++ with bindings for multiple high-level languages.

### Frameworks Mapping Diagram

```mermaid
graph TD
    FRM["## Frameworks"] --> QL["QuantLib"]
    FRM --> TAL["TA-Lib"]
    FRM --> CCXT["CCXT"]
    
    QL -- "C++ Core" --> QL_CPP["QuantLib"]
    QL -- "Python" --> QL_PY["PyQL / QuantLib-Python"]
    QL -- "R" --> QL_R["RQuantLib"]
    
    CCXT -- "JavaScript" --> CCXT_JS["ccxt"]
    CCXT -- "Python" --> CCXT_PY["ccxt"]
    CCXT -- "PHP" --> CCXT_PHP["ccxt"]
```

Sources: [README.md:485-503]()

## Educational Resources

Beyond code libraries, the repository organizes knowledge-based resources under `## Reproducing Works, Training & Books`. This section includes:
- **Reproducing Works**: Code implementations of specific financial papers [README.md:525-542]().
- **Books**: Source code and examples accompanying major quantitative finance textbooks [README.md:562-575]().

Sources: [README.md:523-575]()

## Resource Entry Format

Every entry in the repository must adhere to a standardized Markdown format to ensure the [Data Processing Pipeline](#3.1) can extract metadata correctly.

```markdown
- [Project Name](URL) - Concise description of the library's purpose. [GitHub](Link)
```

Example from the codebase:
- `[numpy](https://www.numpy.org) - NumPy is the fundamental package for scientific computing with Python. [GitHub](https://github.com/numpy/numpy)` [README.md:32]()

Sources: [README.md:32]()

---

# Page: Python Resources

# Python Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of the Python libraries, packages, and tools available for quantitative finance as curated in the `awesome-quant` repository. Python serves as the primary ecosystem for the repository, offering a comprehensive stack for data manipulation, mathematical modeling, and algorithmic trading.

## Python Quant Finance Ecosystem Overview

The Python resources are categorized by their functional role in a quantitative workflow, ranging from low-level numerical foundations to high-level trading frameworks.

**Code Entity Mapping: Functional Categories to Core Libraries**

```mermaid
flowchart TD
    subgraph "Data & Numeric Foundation"
        numpy["numpy (Numerical Arrays)"]
        pandas["pandas (DataFrames)"]
        polars["polars (Fast DataFrames)"]
        ArcticDB["ArcticDB (Tick Storage)"]
    end

    subgraph "Modeling & Pricing"
        PyQL["PyQL (QuantLib Port)"]
        FinancePy["FinancePy (Derivatives)"]
        tf_quant["tf-quant-finance (TensorFlow)"]
        gs_quant["gs-quant (Goldman Sachs Toolkit)"]
    end

    subgraph "Strategy & Execution"
        backtrader["backtrader (Event-Driven)"]
        vectorbt["vectorbt (Vectorized)"]
        qlib["Qlib (AI Investment)"]
        ccxt["ccxt (Crypto Exchange API)"]
    end

    subgraph "Analytics & Risk"
        pyfolio["pyfolio (Risk Analytics)"]
        Riskfolio["Riskfolio-Lib (Optimization)"]
        alphalens["alphalens (Factor Analysis)"]
    end

    numpy --> pandas
    pandas --> PyQL
    pandas --> vectorbt
    pandas --> Riskfolio
    ArcticDB --> backtrader
    ccxt --> backtrader
```

Sources: [README.md:28-42](), [README.md:48-62](), [README.md:105-142](), [README.md:165-172](), [README.md:237-238]()

## Numerical Libraries & Data Structures

The foundation of the Python quant stack relies on efficient memory management and vectorized operations.

- **NumPy & SciPy**: The fundamental packages for scientific computing [README.md:32-33]().
- **pandas**: The industry standard for time-series data structures and manipulation [README.md:34]().
- **polars**: A multi-threaded, Rust-backed DataFrame library designed for high-performance data processing [README.md:35]().
- **ArcticDB**: A high-performance datastore specifically optimized for time-series and tick data [README.md:41]().
- **modelx**: Implements a "spreadsheet-as-code" approach, where formulas are treated as objects interoperable with pandas [README.md:40]().

Sources: [README.md:30-42]()

## Financial Instruments and Pricing

These libraries implement mathematical models for valuing derivatives, fixed income, and equity instruments.

| Library | Primary Focus | Key Implementation Detail |
| :--- | :--- | :--- |
| `PyQL` | General QuantLib Port | Python bindings for the C++ QuantLib library [README.md:48](). |
| `vollib` | Options & Greeks | Calculates prices and implied volatility [README.md:50](). |
| `FinancePy` | Derivatives & Risk | Covers fixed-income, equity, FX, and credit derivatives [README.md:57](). |
| `tf-quant-finance` | High-Performance Math | Leverages TensorFlow for hardware acceleration [README.md:62](). |
| `rateslib` | Fixed Income | Pricing for bonds, futures, IRS, and FX swaps [README.md:70](). |
| `quantra` | Distributed Pricing | High-performance engine using gRPC and FlatBuffers [README.md:73](). |

Sources: [README.md:44-74]()

## Trading & Backtesting Engines

Backtesting engines are split between **vectorized** (fast, matrix-based) and **event-driven** (realistic, simulation-based) architectures.

**Backtesting Logic Flow**

```mermaid
flowchart LR
    subgraph "Vectorized (e.g., vectorbt, bt)"
        V_Data["Price Matrix"] --> V_Logic["Boolean Signal Matrix"]
        V_Logic --> V_Returns["Cumulative Return Vector"]
    end

    subgraph "Event-Driven (e.g., backtrader, zipline)"
        E_Data["Tick/Bar Stream"] --> E_Engine["Event Loop"]
        E_Engine --> E_Logic["on_data() / handle_data()"]
        E_Logic --> E_Order["Order Management System"]
        E_Order --> E_Engine
    end
```

- **backtrader**: A feature-rich framework for strategy development and live trading [README.md:105]().
- **vectorbt**: Highly optimized for speed by treating entire backtests as NumPy/Pandas operations [README.md:126]().
- **Qlib**: Microsoft’s AI-oriented platform that provides a full pipeline for data, model training, and analysis [README.md:142]().
- **FinRL**: A specialized library for using Deep Reinforcement Learning in automated trading [README.md:144]().

Sources: [README.md:82-160]()

## Risk and Factor Analysis

Tools in this category evaluate the performance and risk exposure of portfolios.

- **pyfolio**: Generates "tear sheets" for performance and risk analysis, including drawdown and Bayesian analysis [README.md:165]().
- **empyrical**: A library for calculating common financial risk metrics like Sharpe and Sortino ratios [README.md:166]().
- **Riskfolio-Lib**: Focuses on portfolio optimization and Quantitative Strategic Asset Allocation (QSAA) [README.md:172]().
- **alphalens**: Analyzes the predictive power of alpha factors before they are integrated into a strategy [README.md:182]().

Sources: [README.md:161-186]()

## Data Sources & Integration

Python provides extensive wrappers for both free and proprietary financial data APIs.

- **Market Data**: `yfinance` for Yahoo Finance [README.md:215](), `alpha_vantage` for realtime/historical APIs [README.md:218](), and `pandas-datareader` for general access [README.md:220]().
- **Regional Data**: `akshare` (China/Global) [README.md:228]() and `python-bcb` (Brazilian Central Bank) [README.md:231]().
- **Crypto Data**: `ccxt` provides a unified API for over 100 cryptocurrency exchanges [README.md:237]().
- **Excel/Reporting**: `xlwings` allows for seamless integration between Python scripts and Excel workbooks [README.md:275]().

Sources: [README.md:214-294]()

---

# Page: R Resources

# R Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cran.csv](cran.csv)
- [cranscrape.py](cranscrape.py)
- [topic.py](topic.py)

</details>



This page documents the R resources available within the `awesome-quant` repository for quantitative finance applications. R is a primary language for quants due to its statistical heritage, comprehensive financial package ecosystem, and robust time-series handling.

## Overview of R Ecosystem for Quantitative Finance

The R ecosystem in `awesome-quant` is structured around functional domains ranging from data acquisition to risk analysis. The repository tracks these via a curated list in the `README.md` and automated metadata collection for CRAN-hosted packages.

### R Quantitative Finance Ecosystem

```mermaid
graph TD
    subgraph "R_Quantitative_Finance"
        NumLib["Numerical_Libraries_&_Data_Structures"]
        DataSrc["Data_Sources"]
        FinInst["Financial_Instruments_&_Pricing"]
        Trading["Trading_&_Backtesting"]
        Risk["Risk_&_Factor_Analysis"]
        TimeSeries["Time_Series_Analysis"]
        Calendar["Calendars_&_Business_Days"]
    end
    
    NumLib --> |"Entities"| NumPkg["xts, data.table, zoo, sparseEigen"]
    DataSrc --> |"Entities"| DataPkg["IBrokers, Rblpapi, Quandl, rbcb"]
    FinInst --> |"Entities"| FinPkg["RQuantLib, quantmod, Rmetrics"]
    Trading --> |"Entities"| TradePkg["backtest, TTR, quantstrat"]
    Risk --> |"Entities"| RiskPkg["PerformanceAnalytics, FactorAnalytics"]
    TimeSeries --> |"Entities"| TimePkg["tseries, fGarch, rugarch, tidyquant"]
    Calendar --> |"Entities"| CalPkg["timeDate, bizdays"]
```

Sources: [README.md:295-400](), [cranscrape.py:11-62]()

### Quantitative Finance Workflow in R

```mermaid
flowchart LR
    subgraph "Quant_Workflow_Entities"
        direction LR
        
        DataSource["Data_Acquisition\n(IBrokers, Rblpapi, Quandl)"]
        DataProcess["Data_Processing\n(xts, data.table, zoo)"]
        Modeling["Financial_Modeling\n(RQuantLib, fOptions)"]
        Strategy["Strategy_Implementation\n(TTR, QuantTools)"]
        Backtest["Backtesting\n(quantstrat, backtest)"]
        RiskAnalysis["Risk_Analysis\n(PerformanceAnalytics)"]
        
        DataSource --> DataProcess
        DataProcess --> Modeling
        Modeling --> Strategy
        Strategy --> Backtest
        Backtest --> RiskAnalysis
        RiskAnalysis -.-> |"Feedback"| Modeling
    end
```

Sources: [README.md:295-400](), [cranscrape.py:11-62]()

## Numerical Libraries & Data Structures

R provides specialized structures for high-performance financial data manipulation.

| Package | Description | Key Features |
|---------|-------------|-------------|
| `xts` | eXtensible Time Series | Extends `zoo` for uniform time-based data handling. [cranscrape.py:12]() |
| `data.table` | High-performance data.frame | Fast aggregation, ordered joins, and memory-efficient operations. [cranscrape.py:13]() |
| `zoo` | Ordered Observations | Infrastructure for regular/irregular time series. [cranscrape.py:15]() |
| `sparseEigen` | Sparse PCA | Efficient computation for high-dimensional financial data. [README.md:300]() |
| `tis` | Time Indexes | Compatible with FAME frequencies. [cranscrape.py:16]() |

Sources: [README.md:297-307](), [cranscrape.py:12-16]()

## Data Sources

These packages interface with market data providers and central banks.

| Package | Data Provider | Description |
|---------|--------------|-------------|
| `IBrokers` | Interactive Brokers | Access to TWS API. [cranscrape.py:19]() |
| `Rblpapi` | Bloomberg | Interface to Bloomberg Desktop/Server APIs. [cranscrape.py:20]() |
| `Rbitcoin` | Crypto Exchanges | Unified API for Bitstamp, Kraken, etc. [cranscrape.py:21]() |
| `GetTDData` | Tesouro Direto | Brazilian government bond data. [cranscrape.py:22]() |
| `rbcb` | Brazilian Central Bank | Interface to BCB web services. [README.md:318]() |
| `rb3` | B3 Exchange | Downloaders and parsers for B3 (Brazil) data. [README.md:319]() |

Sources: [README.md:309-323](), [cranscrape.py:19-24]()

## Financial Instruments and Pricing

R features extensive libraries for derivatives pricing and portfolio theory, many organized under the `Rmetrics` umbrella.

| Package | Focus | Key Features |
|---------|-------|-------------|
| `RQuantLib` | QuantLib Port | R interface to the C++ QuantLib library. [README.md:326]() |
| `quantmod` | Quantitative Modeling | Framework for data management and charting. [cranscrape.py:25]() |
| `fOptions` | Option Pricing | Basic option valuation and Greeks. [cranscrape.py:31]() |
| `fExoticOptions` | Exotic Options | Pricing for non-standard options. [cranscrape.py:30]() |
| `fPortfolio` | Portfolio Optimization | Mean-variance and constrained optimization. [cranscrape.py:32]() |
| `YieldCurve` | Interest Rates | Modeling and estimation of yield curves. [cranscrape.py:36]() |
| `credule` | Credit Risk | Credit default swap (CDS) pricing. [cranscrape.py:46]() |

Sources: [README.md:325-360](), [cranscrape.py:25-47]()

## Trading & Backtesting

Tools for technical analysis and systematic strategy evaluation.

| Package | Category | Description |
|---------|----------|-------------|
| `TTR` | Technical Analysis | Implementation of technical trading rules. [cranscrape.py:51]() |
| `backtest` | Evaluation | Exploring portfolio-based conjectures. [cranscrape.py:49]() |
| `quantstrat` | Strategy Framework | Signal, rule, and position management for backtesting. [README.md:368]() |
| `blotter` | Ledger | Transaction and portfolio accounting. [README.md:367]() |
| `pa` | Performance | Performance attribution for equity portfolios. [cranscrape.py:50]() |

Sources: [README.md:362-372](), [cranscrape.py:49-51]()

## Time Series & Risk Analysis

Statistical modeling of asset returns and risk metrics.

| Package | Focus | Description |
|---------|-------|-------------|
| `PerformanceAnalytics` | Risk Metrics | Large collection of performance and risk functions. [cranscrape.py:52]() |
| `tseries` | Statistics | Computational finance and time series analysis. [cranscrape.py:53]() |
| `rugarch` | GARCH | Univariate GARCH modeling. [cranscrape.py:58]() |
| `rmgarch` | Multivariate GARCH | Multivariate volatility modeling. [cranscrape.py:59]() |
| `tidyquant` | Tidy Finance | Integration of quantitative tools with the `tidyverse`. [README.md:388]() |
| `bizdays` | Calendars | Business day and holiday calculations. [cranscrape.py:61]() |

Sources: [README.md:374-400](), [cranscrape.py:52-61]()

## CRAN Pipeline and Metadata

The project maintains a tracking mechanism for R packages hosted on CRAN. The script `cranscrape.py` is used to map CRAN package pages to their respective GitHub repositories where applicable.

```mermaid
graph LR
    subgraph "CRAN_Scraping_Process"
        URLS["urls list\n(cranscrape.py)"]
        GET["get_data(url)\n(cranscrape.py)"]
        REU["reu regex\n(GitHub detector)"]
        CSV["cran.csv\n(Output)"]
    end
    
    URLS --> GET
    GET --> REU
    REU --> CSV
```

The script specifically targets packages like `xts`, `quantmod`, and `PerformanceAnalytics` to ensure their source code locations are synchronized. [cranscrape.py:11-62](), [cran.csv:1-51]()

Sources: [cranscrape.py:1-77](), [cran.csv:1-51]()

---

# Page: Other Programming Languages

# Other Programming Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers quantitative finance resources available in programming languages other than Python and R. While Python and R are dominant in the quantitative finance landscape (covered in [2.1 Python Resources]() and [2.2 R Resources]() respectively), several other languages offer specialized libraries and frameworks that are valuable for quant developers. This page documents and organizes these alternatives by programming language, ranging from high-performance systems languages like C++ and Rust to functional languages like Haskell and Scala.

Sources: [README.md:9-25]()

## Programming Languages Landscape

The following diagram illustrates the relationship between the various programming languages and their primary focus areas in quantitative finance as categorized in the repository:

**Language to Domain Mapping**
```mermaid
graph TD
    subgraph "Programming Languages"
        Python["Python"]
        R["R"]
        Julia["Julia"]
        Java["Java"]
        JS["JavaScript"]
        Haskell["Haskell"]
        Scala["Scala"]
        Ruby["Ruby"]
        BEAM["Elixir/Erlang"]
        Golang["Golang"]
        CPP["C++"]
        CSharp["C#"]
        Rust["Rust"]
        Matlab["Matlab"]
    end

    subgraph "Quantitative Domains"
        TS["Time Series Analysis"]
        FR["Financial Risk"]
        OP["Options Pricing"]
        AM["Asset Management"]
        AT["Algorithmic Trading"]
        MP["Market Data Processing"]
        FI["Financial Instruments"]
        PP["Portfolio Performance"]
        VM["Visualization & Monitoring"]
    end

    Python --- TS & FR & OP & AM & AT & MP & FI & PP & VM
    R --- TS & FR & FI & PP
    Julia --- TS & OP
    Java --- FR & FI
    JS --- FI & VM
    Haskell --- OP
    Scala --- AT
    Ruby --- AT
    BEAM --- MP
    Golang --- MP & AT
    CPP --- OP & FR & AT
    CSharp --- AT
    Rust --- FR & OP
    Matlab --- FI & OP
```

Sources: [README.md:9-25](), [README.md:401-521]()

## Julia Resources

Julia provides a combination of high-level syntax and high-performance computation that makes it well-suited for quantitative finance applications, particularly for complex mathematical modeling.

### Key Libraries and Time Series Tools

Julia's ecosystem is heavily focused on efficient data structures for time series and technical analysis.

| Library | Role | Description |
|---------|------|-------------|
| `Lucky.jl` | Trading Engine | Modular, asynchronous trading engine in pure Julia. [README.md:409-409]() |
| `QuantLib.jl` | Framework | Quantlib implementation in pure Julia. [README.md:410-410]() |
| `Ito.jl` | Modeling | A Julia package for quantitative finance. [README.md:411-411]() |
| `Miletus.jl` | DSL | Financial contract definition, modeling language, and valuation framework. [README.md:412-412]() |
| `Temporal.jl` | Data Structure | Flexible and efficient time series class & methods. [README.md:415-415]() |
| `TSFrames.jl` | Data Analysis | Handle timeseries data on top of DataFrames.jl. [README.md:422-422]() |

Sources: [README.md:409-425]()

## Java Resources

Java offers robust, enterprise-grade solutions for quantitative finance with a focus on production-ready systems and fixed-income analytics.

| Library | Key Functionality |
|---------|-------------------|
| `Strata` | Modern open-source analytics and market risk library by OpenGamma. [README.md:427-427]() |
| `JQuantLib` | Java port of the QuantLib framework for quantitative finance. [README.md:428-428]() |
| `finmath.net` | Java library with algorithms for mathematical finance. [README.md:429-429]() |
| `DRIP` | Fixed Income, Asset Allocation, Transaction Cost Analysis, XVA Metrics Libraries. [README.md:431-431]() |
| `ta4j` | A Java library for technical analysis. [README.md:432-432]() |

Sources: [README.md:426-434]()

## JavaScript Resources

JavaScript's role in finance focuses on web-based visualization, portfolio management, and cryptocurrency trading APIs.

**JavaScript Code Entity Space**
```mermaid
graph LR
    subgraph "npm / Browser Libraries"
        FJS["finance.js"]
        PAJS["portfolio_allocation_js"]
        GF["Ghostfolio"]
        ITS["IndicatorTS"]
        CP["chart-patterns"]
        CCXT["ccxt"]
    end
    
    subgraph "Functionality"
        CALC["Financial Calculations"]
        PORT["Portfolio Construction"]
        WEALTH["Wealth Management"]
        TA["Technical Analysis"]
        VIZ["Chart Visualization"]
        CRYPTO["Crypto Trading API"]
    end
    
    FJS --> CALC
    PAJS --> PORT
    GF --> WEALTH
    ITS --> TA
    CP --> VIZ
    CCXT --> CRYPTO
```

Sources: [README.md:435-449]()

## C++ Resources

C++ remains the foundation for high-performance quantitative finance applications, especially in areas requiring raw computational efficiency and low latency.

| Library | Description |
|---------|-------------|
| `QuantLib` | The standard open-source library for quantitative finance. [README.md:478-478]() |
| `QuantLibRisks` | Library for fast risk calculations. [README.md:479-479]() |
| `XAD` | Automatic Differentiation for C++ (and Python). [README.md:480-480]() |
| `TradeFrame` | Options-based automated trading framework. [README.md:481-481]() |
| `Hikyuu` | C++/Python based high performance quantitative analysis and backtesting framework. [README.md:482-482]() |

Sources: [README.md:477-483]()

## Rust Resources

Rust is gaining traction for its combination of C++-level performance and modern memory safety, making it ideal for risk-neutral pricing and event-driven systems.

| Library | Role |
|---------|------|
| `QuantMath` | Financial maths library for risk-neutral pricing and risk. [README.md:513-513]() |
| `Barter` | Framework for building event-driven live-trading & backtesting systems. [README.md:514-514]() |
| `LFEST` | Simulated perpetual futures exchange for strategy testing. [README.md:515-515]() |
| `TradeAggregation` | Aggregates trades into user-defined candles using information-driven rules. [README.md:516-516]() |
| `RustQuant` | Comprehensive quantitative finance library in Rust. [README.md:518-518]() |

Sources: [README.md:512-520]()

## Other Languages Summary

### Functional and Distributed Languages
*   **Haskell**: Focuses on formal correctness with libraries like `quantfin` and `Ffinar`. [README.md:451-453]()
*   **Scala**: Leverages the JVM for quantitative scale with `QuantScale`. [README.md:457-457]()
*   **Elixir/Erlang**: Optimized for distributed trading operations with tools like `Tai` (market data toolkit) and `Workbench`. [README.md:466-467]()

### Systems and Scripting
*   **Golang**: Used for high-concurrency tasks like `marketstore` (DataFrame server) and algorithmic trading bots like `Kelp`. [README.md:472-473]()
*   **C#**: Strong presence in algorithmic trading via `QuantConnect (Lean)` and `StockSharp`. [README.md:507-508]()
*   **Matlab**: Integrated toolbox support through `QUANTAXIS` and exotic option pricing libraries. [README.md:402-404]()

Sources: [README.md:450-510]()

## Cross-Language Frameworks

The ecosystem includes several frameworks that provide bindings or implementations across multiple languages to ensure consistency in pricing and analysis.

**Cross-Language Framework Architecture**
```mermaid
graph TD
    subgraph "Core Engine"
        QL_Core["QuantLib (C++)"]
        TA_Core["TA-Lib (C/C++)"]
        XAD_Core["XAD (C++)"]
    end
    
    subgraph "Bindings & Ports"
        QL_Python["QuantLib-Python"]
        QL_R["RQuantLib"]
        QL_Java["JQuantLib"]
        QL_Net["QLNet (.NET)"]
        QL_Julia["QuantLib.jl"]
        TA_Py["Tulipy / TA-Lib Python"]
        XAD_Py["XAD Python"]
    end
    
    QL_Core --> QL_Python & QL_R & QL_Java & QL_Net & QL_Julia
    TA_Core --> TA_Py
    XAD_Core --> XAD_Py
```

### Notable Multi-Language Tools
*   **QuantLib**: Available for C++, Python, R, Java, .NET, Julia, and Excel. [README.md:486-501]()
*   **TA-Lib**: The standard for technical analysis indicators across almost all listed languages. [README.md:485-485]()
*   **Portfolio Optimizer**: A language-agnostic Web API for portfolio analysis and optimization. [README.md:503-503]()

Sources: [README.md:485-503]()

---

# Page: Website Generation System

# Website Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [parse.py](parse.py)
- [site/generate.py](site/generate.py)

</details>



This document explains the automated system that generates the `awesome-quant` website from the repository content. It covers the complete pipeline from parsing the `README.md` to the deployment of the static website.

For detailed information on how project metadata is extracted and enriched, see [Data Processing Pipeline](#3.1). For details on the HTML generation and site features, see [Website Structure and Rendering](#3.2).

## Overview

The Website Generation System transforms the curated list in `README.md` into a searchable, filterable static website. The process is automated via GitHub Actions, running on a schedule and on every push to the `main` branch.

**High-Level Website Generation Workflow**

```mermaid
flowchart TD
    subgraph "Input Space"
        README["README.md"]
    end

    subgraph "Logic Space (Code Entities)"
        Parser["parse.py"]
        Generator["site/generate.py"]
    end

    subgraph "Data Space"
        CSV["projects.csv"]
    end

    subgraph "Deployment Space"
        GHA[".github/workflows/build.yml"]
        GHPages["GitHub Pages"]
    end

    README -->|"Parsed by"| Parser
    Parser -->|"Enriches via APIs"| CSV
    CSV -->|"Read by"| Generator
    README -.->|"Fallback if no CSV"| Generator
    Generator -->|"Writes HTML to"| SiteDir["/site folder"]
    GHA -->|"Triggers"| Parser
    GHA -->|"Triggers"| Generator
    SiteDir -->|"Deployed to"| GHPages
```

Sources: [.github/workflows/build.yml:1-41](), [parse.py:157-215](), [site/generate.py:2-7]()

## Build Pipeline Orchestration

The build workflow defined in `.github/workflows/build.yml` orchestrates the environment setup and script execution. It utilizes `uv` for fast Python dependency management and execution.

**Pipeline Execution Sequence**

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions (ubuntu-latest)"
    participant UV as "uv (Package Manager)"
    participant P as "parse.py"
    participant G as "site/generate.py"
    participant DP as "peaceiris/actions-gh-pages"

    GHA->>UV: uv sync --no-install-project
    GHA->>P: uv run python parse.py
    Note over P: Fetches GitHub Stars/Commits
    P-->>GHA: Output: projects.csv
    GHA->>G: uv run python site/generate.py
    Note over G: Generates index.html & assets
    G-->>GHA: Output: /site/index.html
    GHA->>DP: Deploy /site to gh-pages
```

The workflow performs these critical steps:
1. **Environment Setup**: Installs Python 3.x and the `uv` tool [.github/workflows/build.yml:22-25]().
2. **Data Extraction**: Executes `parse.py` while providing a `GITHUB_TOKEN` for API rate-limiting compliance [.github/workflows/build.yml:31-32]().
3. **Site Generation**: Executes `site/generate.py` to build the final static assets [.github/workflows/build.yml:35]().
4. **Deployment**: Uses the `peaceiris/actions-gh-pages` action to push the `site` directory to the `gh-pages` branch [.github/workflows/build.yml:37-40]().

Sources: [.github/workflows/build.yml:18-41]()

## Key System Components

### Metadata Extraction (`parse.py`)
The extraction logic resides in `parse.py`. It uses a multi-threaded approach via the `Project` class (extending `threading.Thread`) to concurrently fetch metadata from the GitHub API, CRAN, and PyPI.

- **Input**: `README.md` content.
- **Processing**: Identifies repository URLs using `extract_repo` [parse.py:16-22]() and fetches star counts/last commit dates via `get_repo_info` [parse.py:141-155]().
- **Output**: A structured `projects.csv` file containing enriched project data.

For more details, see [Data Processing Pipeline](#3.1).

Sources: [parse.py:157-166](), [parse.py:192-194]()

### Static Site Generation (`site/generate.py`)
The rendering logic in `site/generate.py` handles the conversion of structured data into a single-page application (SPA) style interface.

- **Dual Mode**: It can read from `projects.csv` (for full metadata) or parse `README.md` directly for quick local previews [site/generate.py:4-7]().
- **HTML Construction**: It uses `generate_html` to produce the complete HTML document, including embedded CSS and JavaScript for search/filtering [site/generate.py:194-203]().
- **Features**: Implements dark mode, tag-based filtering (GitHub, CRAN, PyPI), and real-time search [site/generate.py:146-191]().

For more details, see [Website Structure and Rendering](#3.2).

Sources: [site/generate.py:110-136](), [site/generate.py:194-203]()

## Deployment Environment

The system is configured to maintain high availability and up-to-date data:

| Feature | Implementation |
| :--- | :--- |
| **Automation** | GitHub Actions Workflow [`.github/workflows/build.yml`]() |
| **Schedule** | Daily at 01:00 UTC [`0 1 * * *`]() |
| **Triggers** | On push to `main` branch or changes to `README.md`, `parse.py`, or `site/` [`.github/workflows/build.yml:3-11`]() |
| **Hosting** | GitHub Pages [`.github/workflows/build.yml:36-40`]() |
| **Concurrency** | `cancel-in-progress: true` to prevent redundant builds [`.github/workflows/build.yml:13-15`]() |

Sources: [.github/workflows/build.yml:3-15]()

---

# Page: Data Processing Pipeline

# Data Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cran.csv](cran.csv)
- [cranscrape.py](cranscrape.py)
- [parse.py](parse.py)
- [site/projects.csv](site/projects.csv)
- [topic.py](topic.py)

</details>



## Purpose and Scope

The Data Processing Pipeline is the core engine of the `awesome-quant` ecosystem. It automates the transformation of a human-readable `README.md` file into a structured, enriched dataset. The pipeline extracts project metadata, fetches real-time activity metrics from the GitHub API, scrapes CRAN for R package details, and queries the PyPI JSON API for Python package updates. The final output is a comprehensive `projects.csv` file used for site rendering.

## System Architecture

The pipeline uses a multi-threaded architecture to handle external API latency and complex parsing logic across multiple data providers.

```mermaid
graph TD
    subgraph "External_Data_Sources"
        GH_API["GitHub API"]
        CRAN_WEB["CRAN HTML Pages"]
        PYPI_API["PyPI JSON API"]
    end

    subgraph "Code_Entities [parse.py]"
        Parser["README Parser Logic"]
        ProjectThread["class Project(Thread)"]
        GH_Func["get_repo_info()"]
        CRAN_Func["get_cran_info()"]
        PYPI_Func["get_pypi_last_updated()"]
    end

    subgraph "Output_Artifacts"
        CSV["site/projects.csv"]
    end

    Parser -->|"instantiates"| ProjectThread
    ProjectThread --> GH_Func
    ProjectThread --> CRAN_Func
    ProjectThread --> PYPI_Func

    GH_Func <--> GH_API
    CRAN_Func <--> CRAN_WEB
    PYPI_Func <--> PYPI_API

    ProjectThread -->|"collects"| CSV
```

Sources: [parse.py:9-13](), [parse.py:34-49](), [parse.py:100-112](), [parse.py:141-155](), [parse.py:157-166]()

## Metadata Extraction and Enrichment

The pipeline enriches basic README entries with live data to provide users with "freshness" indicators (last commit/release dates) and "popularity" metrics (GitHub stars).

### Enrichment Logic Flow

The enrichment process follows a specific hierarchy to ensure data accuracy even when projects are hosted on package managers rather than directly on GitHub.

```mermaid
flowchart TD
    Start["Project.run()"] --> CheckURL["Identify primary_url type"]
    
    CheckURL -->|"GitHub Link"| GH_Direct["extract_repo()"]
    CheckURL -->|"CRAN Link"| CRAN_Parse["get_cran_info()"]
    CheckURL -->|"PyPI Link"| PYPI_Parse["get_pypi_last_updated()"]
    
    CRAN_Parse -->|"Extracts"| CRAN_GH["GitHub URL from CRAN page"]
    CRAN_GH --> GH_Direct
    
    GH_Direct --> GH_Fetch["get_repo_info()"]
    GH_Fetch -->|"Success"| Result["Set last_commit & stars"]
    
    GH_Fetch -->|"Fail/Missing"| Fallback["Use CRAN/PyPI dates"]
    Fallback --> Result
    
    Result --> Final["Store in self.regs dict"]
```

Sources: [parse.py:16-22](), [parse.py:34-49](), [parse.py:100-128](), [parse.py:141-155](), [parse.py:166-204]()

### Key Enrichment Components

1.  **GitHub Integration**: Uses `get_repo_info()` to call the GitHub API via the `PyGithub` library [parse.py:9-13](). It retrieves the date of the most recent commit and the total `stargazers_count` [parse.py:141-155]().
2.  **CRAN Scraper**: The `CranParser` (an `HTMLParser` subclass) extracts the "Published" date and looks for GitHub repository links within the package's landing page [parse.py:50-94]().
3.  **PyPI API**: Uses `get_pypi_last_updated()` to query the PyPI JSON endpoint [parse.py:110-112](). It iterates through releases to find the latest `upload_time_iso_8601` [parse.py:118-125]().

## Multi-Threaded Execution

To handle the hundreds of network requests required to enrich the full list, `parse.py` implements a multi-threaded worker model using the `threading.Thread` class.

### The Project Worker Class

The `Project` class encapsulates the logic for a single resource entry [parse.py:157-165]().

*   **Initialization**: Accepts the regex match from the README, the language context, and the category path [parse.py:158-164]().
*   **Parallel Execution**: The `run()` method performs the heavy lifting—regex extraction of URLs, API calls, and date fallbacks—allowing dozens of projects to be processed concurrently [parse.py:166-204]().
*   **Data Normalization**: Uses `slugify()` to generate URL-safe identifiers for sections based on category or language names [parse.py:131-138](), [parse.py:206]().

Sources: [parse.py:131-138](), [parse.py:157-206]()

## Output Format: projects.csv

The final product of the pipeline is `site/projects.csv`. This file serves as the single source of truth for the static site generator.

| Column | Description | Code Reference |
| :--- | :--- | :--- |
| `project` | Name of the tool or library | `m.group(1)` in `Project.run` |
| `language` | Programming language category | `self._language` |
| `section_slug` | Hyphenated version of the category | `slugify()` |
| `last_commit` | ISO date of last activity (GH, CRAN, or PyPI) | `last_commit` |
| `stars` | Number of GitHub stars | `stars` |
| `repo` | GitHub "owner/repo" string | `extract_repo()` |
| `description` | The descriptive text from README | `m.group(3)` |

Sources: [parse.py:16-22](), [parse.py:131-138](), [parse.py:208-212](), [site/projects.csv:1-20]()

## Auxiliary Tools

### cranscrape.py
A standalone utility used to bulk-map CRAN package URLs to their respective GitHub repositories. It iterates through a predefined list of R packages [cranscrape.py:11-62](), fetches their HTML, and uses regex `reu` to find GitHub links [cranscrape.py:6-7](), [cranscrape.py:65-72](). The results are cached in `cran.csv` [cranscrape.py:75-76]().

### topic.py
A discovery script that uses `g.search_repositories` to find new projects tagged with the `quant` topic on GitHub [topic.py:19-20](). It filters for high-quality projects (stars > 1000) to identify potential candidates for inclusion in the main list [topic.py:21-25]().

Sources: [cranscrape.py:1-77](), [topic.py:1-26](), [cran.csv:1-51]()

---

# Page: Website Structure and Rendering

# Website Structure and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [site/generate.py](site/generate.py)
- [site/index.html](site/index.html)
- [site/static/main.js](site/static/main.js)
- [site/static/style.css](site/static/style.css)

</details>



This document describes the technical implementation of the Awesome Quant static website. It covers the transition from the legacy Quarto-based system to the current custom Python-driven generation pipeline, the structure of the interactive frontend, and the automated deployment via GitHub Actions.

## Overview

The Awesome Quant website is a high-performance static site generated from the repository's `README.md` and the enriched metadata in `projects.csv`. Unlike the previous version which relied on Quarto and R, the current system uses a specialized Python script `site/generate.py` to build a single-page application (SPA) experience with client-side search, filtering, and dark mode support.

### Website Generation Architecture

The following diagram illustrates the data flow from raw Markdown to the deployed HTML site, mapping functional stages to specific code entities.

```mermaid
graph TD
    subgraph "Data Sources"
        RM["README.md"]
        CSV["projects.csv"]
    end

    subgraph "Generation Engine (site/generate.py)"
        P_RM["parse_readme()"]
        L_CSV["load_csv()"]
        G_HTML["generate_html()"]
        S_SLUG["slugify()"]
        B_TAGS["build_tags_html()"]
    end

    subgraph "Static Assets"
        JS["site/static/main.js"]
        CSS["site/static/style.css"]
    end

    subgraph "Deployment (CI/CD)"
        WFLOW[".github/workflows/build.yml"]
        GHP["GitHub Pages"]
    end

    RM --> P_RM
    CSV --> L_CSV
    P_RM --> G_HTML
    L_CSV --> G_HTML
    S_SLUG --> P_RM
    B_TAGS --> G_HTML
    
    G_HTML --> INDEX["site/index.html"]
    JS --> INDEX
    CSS --> INDEX
    
    WFLOW -->|uv run python| G_HTML
    INDEX -->|peaceiris/actions-gh-pages| GHP
```

Sources: [site/generate.py:1-13]() , [.github/workflows/build.yml:33-40]()

## Generation Logic

The site generator `site/generate.py` supports two modes of operation: a production mode using `projects.csv` (containing GitHub stars and commit dates) and a preview mode that parses `README.md` directly if the CSV is missing.

### Data Ingestion and Normalization
The generator implements two primary data loading functions:
1. `parse_readme(path)`: Uses regular expressions to extract project names, URLs, and descriptions from the Markdown source. It identifies languages via `##` headers and categories via `###` headers [site/generate.py:26-107]().
2. `load_csv(path)`: Loads enriched metadata produced by `parse.py`. It normalizes boolean flags for source types (GitHub, CRAN, PyPI) and cleans descriptions to remove redundant Markdown links [site/generate.py:110-136]().

### HTML Component Building
The script programmatically constructs the HTML structure. Key helper functions include:
- `slugify(text)`: Converts category and language names into URL-friendly strings for CSS classes and data attributes [site/generate.py:16-23]().
- `build_tags_html(e)`: Generates the "tag pills" seen in the UI. These tags are rendered as `<button>` elements with `data-filter-type` and `data-filter-value` attributes, which the JavaScript uses for interactive filtering [site/generate.py:146-191]().

Sources: [site/generate.py:16-191]()

## Frontend Implementation

The website is a single-page interface defined in `site/index.html` and powered by `site/static/main.js`. It features a responsive table that expands to show project details.

### Client-Side Interactivity
The logic in `site/static/main.js` manages the state of the UI without requiring page reloads.

| Feature | Implementation Detail | Code Reference |
| :--- | :--- | :--- |
| **Search** | Real-time filtering of table rows based on text content with a 120ms debounce. | [site/static/main.js:63-124]() |
| **Filtering** | State-based filtering using `activeFilter` (type and value) triggered by tag clicks. | [site/static/main.js:86-92]() |
| **Sorting** | Dynamic re-ordering of the DOM `tbody` based on name, stars, or update date. | [site/static/main.js:188-232]() |
| **Dark Mode** | Theme persistence using `localStorage` and `data-theme` attribute on `<html>`. | [site/static/main.js:23-41]() |
| **Row Expansion** | Toggles the `hidden` attribute on sibling `expand-row` elements. | [site/static/main.js:151-176]() |

### Code-to-UI Mapping

```mermaid
graph LR
    subgraph "DOM Elements (site/index.html)"
        INP["input#search"]
        TAB["table#project-table"]
        BTN["button.theme-toggle"]
    end

    subgraph "JS Logic (site/static/main.js)"
        F_APP["applyFilters()"]
        F_SORT["doSort()"]
        F_THEME["applyTheme()"]
    end

    INP -->|input event| F_APP
    TAB -->|click event| F_SORT
    BTN -->|click event| F_THEME

    F_APP -->|updates| TAB
    F_THEME -->|updates| HTML_ATTR["html[data-theme]"]
```

Sources: [site/static/main.js:1-232](), [site/index.html:48-73]()

## Automated Build and Deployment

The site is maintained through a GitHub Actions workflow that synchronizes the web view with the repository content.

### CI/CD Pipeline
The workflow defined in `.github/workflows/build.yml` automates the entire lifecycle:
1. **Trigger**: Runs daily via `cron` or on every push to the `main` branch [ .github/workflows/build.yml:3-11]().
2. **Environment Setup**: Uses `astral-sh/setup-uv` to manage Python dependencies efficiently [ .github/workflows/build.yml:22-28]().
3. **Data Refresh**: Executes `parse.py` to fetch the latest stars and commit dates from GitHub/PyPI/CRAN [ .github/workflows/build.yml:29-32]().
4. **Site Generation**: Runs `site/generate.py` to produce the updated `index.html` [ .github/workflows/build.yml:33-35]().
5. **Deployment**: Uses the `peaceiris/actions-gh-pages` action to push the contents of the `site/` directory to the `gh-pages` branch [ .github/workflows/build.yml:36-40]().

### Deployment Flow Summary

| Step | Command / Action | Purpose |
| :--- | :--- | :--- |
| **Parse** | `uv run python parse.py` | Update `projects.csv` with latest API data. |
| **Generate** | `uv run python site/generate.py` | Build `site/index.html` from CSV and README. |
| **Deploy** | `peaceiris/actions-gh-pages@v3` | Push static assets to GitHub Pages hosting. |

Sources: [.github/workflows/build.yml:1-41]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page provides technical guidance for developers and contributors to the **awesome-quant** repository. It covers the local development environment, entry format rules, automated maintenance tooling, and the CI/CD workflow that keeps the curated list and its companion website synchronized.

## Local Development Setup

The project has transitioned to using `uv` for Python package management, requiring Python 3.11 or newer.

### Prerequisites
- **Python 3.11+**: [pyproject.toml:7-7]()
- **uv**: The project uses `uv` for fast dependency resolution and environment management. [CLAUDE.md:27-28]()

### Installation and Execution
To set up the environment and run the core pipeline components:

```bash
# Install dependencies
uv sync --no-install-project

# Run the parser (requires a GitHub token for API calls)
export GITHUB_ACCESS_TOKEN=<your_token>
uv run python parse.py

# Generate the static site locally
uv run python site/generate.py
```
Sources: [CLAUDE.md:26-35](), [.github/workflows/build.yml:22-35]()

### Core Dependencies
The system relies on a minimal set of libraries for data processing and API interaction:
- `PyGithub`: For interacting with the GitHub API to fetch stars and commit dates. [pyproject.toml:9-9]()
- `pandas`: For data manipulation and generating the `projects.csv` intermediate file. [pyproject.toml:10-10]()
- `mypy`: For static type checking. [pyproject.toml:11-11]()

## Project Architecture and Code Entities

The following diagram maps the high-level system components to the specific code entities that implement them.

**System to Code Entity Map**
```mermaid
graph TD
    subgraph "Natural Language / Content Space"
        README["README.md (Source of Truth)"]
        Guidelines["CONTRIBUTING.md (Rules)"]
    end

    subgraph "Logic & Automation Space"
        Parser["parse.py (Metadata Extractor)"]
        Scraper["cranscrape.py (CRAN-to-GitHub)"]
        SiteGen["site/generate.py (HTML Builder)"]
        TopicSearch["topic.py (Discovery)"]
    end

    subgraph "Data & Output Space"
        ProjCSV["site/projects.csv (Structured Data)"]
        CranCSV["cran.csv (R Metadata)"]
        StaticHTML["site/*.html (Web Content)"]
    end

    README -- "Regex Parsing" --> Parser
    Parser -- "GitHub API" --> ProjCSV
    Scraper -- "Web Scraping" --> CranCSV
    ProjCSV -- "Reads" --> SiteGen
    SiteGen -- "Writes" --> StaticHTML
```
Sources: [CLAUDE.md:11-23](), [parse.py:1-10]() (implied), [site/generate.py:1-10]() (implied)

## Entry Format Rules

The repository enforces strict formatting for entries to ensure the `parse.py` script can correctly extract metadata. The parser uses a specific regex pattern: `^\s*- \[(.*)\]\((.*)\) - (.*)$`. [CLAUDE.md:52-52]()

### Accepted Formats
| Type | Format Requirement |
| :--- | :--- |
| **GitHub** | `- [Name](https://github.com/user/repo) - Description.` |
| **Website + GitHub** | `- [Name](https://site.com) - Description. [GitHub](https://github.com/user/repo)` |
| **CRAN (R)** | `- [Name](https://cran.r-project.org/package=pkg) - Description.` |
| **PyPI (Python)** | `- [name](https://pypi.org/project/pkg/) - Description.` |

**Key Constraints:**
- Descriptions **must** end with a period. [CONTRIBUTING.md:45-45]()
- GitHub URLs are strongly preferred for automated tracking. [CONTRIBUTING.md:44-44]()
- One project per Pull Request. [CONTRIBUTING.md:64-66]()

For more details on entry rules, see [Contributing Guidelines](#4.1).

## Automation and CI/CD Workflow

The project utilizes GitHub Actions and Claude-powered "skills" to maintain the list with minimal manual intervention.

### CI/CD Pipeline (`build.yml`)
The site is automatically updated daily via a cron job or on every push to the `main` branch.

```mermaid
flowchart LR
    Trigger["Push to main / Daily Cron"] --> Setup["Setup Python & uv"]
    Setup --> Parse["Run parse.py (Fetch API Metadata)"]
    Parse --> Generate["Run site/generate.py (Build HTML)"]
    Generate --> Deploy["Deploy to GitHub Pages (gh-pages)"]
```
Sources: [.github/workflows/build.yml:1-41]()

### Maintenance Tools
- **`parse.py`**: The primary engine that converts the markdown list into `site/projects.csv`. [CLAUDE.md:16-16]()
- **`cranscrape.py`**: Maps CRAN packages to their GitHub repositories to enable star/activity tracking. [CLAUDE.md:21-21]()
- **Automation Skills**: Custom tools like `review-pr` and `update-pypi-dates` assist maintainers in validating entries and keeping metadata fresh.

For details on these tools, see [Automation and Maintenance Skills](#4.2).

## Contributing Guidelines
The project maintains high quality standards. Projects must be **active** (commits within 12 months) and **well-documented**. [CONTRIBUTING.md:48-52]()

Detailed rules for submission, including section placement logic and automatic rejection criteria, are documented in the child page:
- **[Contributing Guidelines](#4.1)**

## Automation and Maintenance Skills
Technical documentation for the Claude MCP tools and maintenance scripts used to automate repository tasks can be found here:
- **[Automation and Maintenance Skills](#4.2)**

Sources: [CONTRIBUTING.md:1-83](), [CLAUDE.md:1-53](), [pyproject.toml:1-13]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/review-pr/SKILL.md](.claude/skills/review-pr/SKILL.md)
- [.claude/skills/update-pypi-dates/README.md](.claude/skills/update-pypi-dates/README.md)
- [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py](.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py)
- [README.md](README.md)
- [parse.py](parse.py)

</details>



This page outlines the requirements and procedures for contributing new resources to the `awesome-quant` repository. To maintain high quality and ensure the automated data pipeline can process entries, all submissions must strictly adhere to the formatting and placement rules described below.

## Entry Formats and Validation

The `awesome-quant` repository uses a structured format in `README.md` that is parsed by `parse.py` to generate the companion website. Every entry must follow a specific Markdown pattern to be successfully extracted.

### Accepted Formats

There are four primary formats for submitting a new project. The core regex used for extraction is `^\s*- \[(.*)\]\((.*)\) - (.*)$` [[parse.py:65-65]]().

| Source Type | Required Format |
| :--- | :--- |
| **GitHub Project** | `- [Project Name](https://github.com/owner/repo) - Description ending with a period.` |
| **Website + GitHub** | `- [Project Name](https://project-site.com) - Description ending with a period. [GitHub](https://github.com/owner/repo)` |
| **CRAN (R)** | `- [Package Name](https://cran.r-project.org/package=pkgname) - Description ending with a period.` |
| **PyPI (Python)** | `- [package-name](https://pypi.org/project/package-name/) - Description ending with a period.` |

### Technical Requirements
*   **Punctuation**: The project description must end with a period `.` before any optional trailing links like `[GitHub]` [[.claude/skills/review-pr/SKILL.md:71-72]]().
*   **Separators**: The project name/link and the description must be separated by ` - ` (space, dash, space) [[.claude/skills/review-pr/SKILL.md:70-70]]().
*   **Protocols**: All URLs must use `https://` [[.claude/skills/review-pr/SKILL.md:84-84]]().
*   **GitHub Preference**: GitHub URLs are preferred because they allow `parse.py` to automatically fetch star counts and last commit dates using the `get_repo_info` function [[parse.py:141-155]]().

### Data Flow: Entry Parsing
The following diagram illustrates how a raw Markdown entry is transformed into structured data by the system.

**Markdown to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (README.md)"
        A["- [numpy](https://github.com/numpy/numpy) - Fundamental package."]
    end

    subgraph "Code Entity Space (parse.py)"
        B["Project(Thread) Class"]
        C["extract_repo()"]
        D["get_repo_info()"]
        E["projects.csv"]
    end

    A -->|"Regex Match"| B
    B -->|"URL String"| C
    C -->|"owner/repo"| D
    D -->|"Metadata"| E
```
Sources: [parse.py:16-22](), [parse.py:141-155](), [parse.py:157-165](), [.claude/skills/review-pr/SKILL.md:65-65]()

## Quality Requirements

Before submitting a Pull Request (PR), ensure the project meets the following "Awesome" criteria:

1.  **Activity**: The project should show recent activity, typically defined as commits within the last 12 months [[.claude/skills/review-pr/SKILL.md:33-33]]().
2.  **Documentation**: The repository must have a clear README with usage examples [[.claude/skills/review-pr/SKILL.md:116-116]]().
3.  **Stability**: Projects that are archived or abandoned are subject to immediate rejection [[.claude/skills/review-pr/SKILL.md:33-33]]().
4.  **Uniqueness**: The project must not already exist in the list. Use `mcp__github__get_file_contents` to check for duplicates before submitting [[.claude/skills/review-pr/SKILL.md:109-112]]().

Sources: [.claude/skills/review-pr/SKILL.md:33-33](), [.claude/skills/review-pr/SKILL.md:109-116]()

## Section Placement Logic

Entries must be placed under the correct language (`##`) and category (`###`) headings.

*   **Language First**: A Python library must reside under `## Python`, an R package under `## R`, etc [[.claude/skills/review-pr/SKILL.md:90-90]]().
*   **Functional Category**: Place the project based on its primary utility (e.g., `### Trading & Backtesting` vs `### Indicators`) [[.claude/skills/review-pr/SKILL.md:91-92]]().
*   **Commercial Services**: All non-open-source or proprietary tools must be placed in the `## Commercial & Proprietary Services` section [[.claude/skills/review-pr/SKILL.md:92-92]]().

Sources: [.claude/skills/review-pr/SKILL.md:86-107]()

## Pull Request Policy

The repository enforces a strict PR workflow via the `review-pr` automation skill.

*   **One Project Per PR**: Each Pull Request should add exactly one project. PRs containing multiple projects will be rejected [[.claude/skills/review-pr/SKILL.md:30-30]]().
*   **Description Required**: Contributors must explain the project they are adding in the PR description [[.claude/skills/review-pr/SKILL.md:31-31]]().
*   **No Conflicts**: PRs with merge conflicts will not be reviewed until rebased [[.claude/skills/review-pr/SKILL.md:18-21]]().
*   **File Scope**: Contributions should generally only modify `README.md`. Changes to `parse.py` or site generation logic are flagged for manual review [[.claude/skills/review-pr/SKILL.md:24-25]]().

### PR Review Pipeline
The `review-pr` skill automates the validation process using GitHub MCP tools.

**PR Validation Workflow**
```mermaid
sequenceDiagram
    participant C as Contributor
    participant S as review-pr (Skill)
    participant G as GitHub API (MCP)

    C->>G: Submit PR
    S->>G: mcp__github__list_pull_requests
    S->>G: mcp__github__pull_request_read (get_diff)
    Note over S: Validate Entry Format<br/>Check for Duplicates<br/>Check Activity Date
    alt Validation Fails
        S->>G: mcp__github__add_issue_comment (Rejection)
    else Validation Passes
        S->>G: mcp__github__merge_pull_request
    end
```
Sources: [.claude/skills/review-pr/SKILL.md:12-25](), [.claude/skills/review-pr/SKILL.md:143-152]()

## Automatic Rejection Criteria

PRs are automatically rejected if they meet any of the following conditions:
1.  The project is already present in `README.md` [[.claude/skills/review-pr/SKILL.md:32-32]]().
2.  The project repository is archived [[.claude/skills/review-pr/SKILL.md:33-33]]().
3.  The entry format does not match the required regex in `parse.py` [[.claude/skills/review-pr/SKILL.md:65-65]]().
4.  The PR contains modifications to files other than `README.md` without justification [[.claude/skills/review-pr/SKILL.md:24-25]]().

Sources: [.claude/skills/review-pr/SKILL.md:28-34](), [.claude/skills/review-pr/SKILL.md:65-65]()

---

# Page: Automation and Maintenance Skills

# Automation and Maintenance Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/review-pr/SKILL.md](.claude/skills/review-pr/SKILL.md)
- [.claude/skills/update-pypi-dates/README.md](.claude/skills/update-pypi-dates/README.md)
- [.claude/skills/update-pypi-dates/SKILL.md](.claude/skills/update-pypi-dates/SKILL.md)
- [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py](.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py)
- [.claude/skills/update-pypi-dates/scripts/update_pypi_dates.sh](.claude/skills/update-pypi-dates/scripts/update_pypi_dates.sh)
- [docs/superpowers/plans/2026-03-22-category-first-reorganization.md](docs/superpowers/plans/2026-03-22-category-first-reorganization.md)
- [docs/superpowers/specs/2026-03-22-pr-review-agent-design.md](docs/superpowers/specs/2026-03-22-pr-review-agent-design.md)

</details>



This page documents the Claude-powered automation skills and architectural designs used to maintain the `awesome-quant` repository. These tools automate the validation of incoming contributions, synchronize external metadata, and ensure the curated list remains high-quality and up-to-date.

## PR Review Automation

The repository utilizes a multi-layered approach to reviewing pull requests, combining an interactive Claude "skill" for maintainer-led reviews with an automated GitHub Actions agent for instant validation and merging.

### 1. The review-pr Skill
The `review-pr` skill is a specialized toolset for Claude that facilitates the manual triage and validation of pull requests. It leverages GitHub MCP (Model Context Protocol) tools to interact directly with the repository's PR queue `[.claude/skills/review-pr/SKILL.md:10-10]`.

**Workflow Logic:**
1.  **Selection**: Identifies the oldest unreviewed open PR `[.claude/skills/review-pr/SKILL.md:8-8]`.
2.  **Conflict Check**: Uses `mcp__github__pull_request_read` to check for merge conflicts; if found, it requests a rebase via `mcp__github__add_issue_comment` `[.claude/skills/review-pr/SKILL.md:18-20]`.
3.  **Diff Analysis**: Fetches the diff and ensures only `README.md` is modified `[.claude/skills/review-pr/SKILL.md:22-24]`.
4.  **Validation**: Checks entries against specific regex formats, URL requirements (HTTPS), and section placement logic `[.claude/skills/review-pr/SKILL.md:35-108]`.
5.  **Quality Control**: Verifies project activity (commits within 12 months) and documentation quality `[.claude/skills/review-pr/SKILL.md:113-117]`.

### 2. PR Review Agent (Design Spec)
A fully automated GitHub Actions workflow (`pr-review.yml`) is designed to evaluate every new PR against the rules in `CONTRIBUTING.md` `[docs/superpowers/specs/2026-03-22-pr-review-agent-design.md:8-9]`.

| Component | Entity | Role |
| :--- | :--- | :--- |
| **Workflow** | `pr-review.yml` | Triggered on `pull_request_target` to allow write access for forks `[docs/superpowers/specs/2026-03-22-pr-review-agent-design.md:28-30]`. |
| **Validator** | `scripts/review_pr.py` | Python script using `PyGithub` to implement validation logic `[docs/superpowers/specs/2026-03-22-pr-review-agent-design.md:45-47]`. |
| **Merge Logic** | Squash-Merge | If exit code is 0, the workflow merges the PR directly to `main` `[docs/superpowers/specs/2026-03-22-pr-review-agent-design.md:116-119]`. |

**Sources:** `[.claude/skills/review-pr/SKILL.md:1-150]`, `[docs/superpowers/specs/2026-03-22-pr-review-agent-design.md:1-143]`

---

## PyPI Metadata Synchronization

To prevent the curated list from displaying stale information, the `update-pypi-dates` skill synchronizes the "Last updated" metadata for specific Python packages listed in the `README.md`.

### Data Flow and Implementation
The system queries the PyPI JSON API to extract the latest release dates and updates the `README.md` entries accordingly.

**PyPI Update Process Diagram**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Command: /update-pypi-dates"]
    end

    subgraph "Code Entity Space"
        Skill["SKILL.md (update-pypi-dates)"]
        Bash["update_pypi_dates.sh"]
        PyScript["check_pypi_dates.py"]
        API["PyPI JSON API"]
        Readme["README.md"]
    end

    User -->|triggers| Skill
    Skill -->|calls| Bash
    Bash -->|executes| PyScript
    PyScript -->|fetches| API
    API -->|returns upload_time_iso_8601| PyScript
    PyScript -->|find_readme_entry| Readme
    PyScript -->|update_readme_entry| Readme
    Bash -->|git commit & push| Readme
```
*Sources: `[.claude/skills/update-pypi-dates/SKILL.md:1-67]`, `[.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:1-155]`*

### Key Components
*   **Tracked Projects**: A dictionary `PYPI_PROJECTS` in `check_pypi_dates.py` defines which packages to monitor (e.g., `qfrm`, `tushare`, `metatrader5`) `[.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:16-21]`.
*   **Update Logic**: The function `update_readme_entry` uses regex to locate the entry and either updates the existing date or appends a new `(Last updated: YYYY-MM-DD)` string `[.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:73-105]`.
*   **Automation**: The bash wrapper `update_pypi_dates.sh` handles the Git lifecycle, performing a `git push` only if changes are detected `[.claude/skills/update-pypi-dates/scripts/update_pypi_dates.sh:13-25]`.

**Sources:** `[.claude/skills/update-pypi-dates/README.md:1-133]`, `[.claude/skills/update-pypi-dates/scripts/update_pypi_dates.sh:1-28]`, `[.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:1-155]`

---

## Maintenance Architecture: Category-First Transition

The repository is undergoing a structural shift from language-first organization to category-first organization to improve resource discoverability `[docs/superpowers/plans/2026-03-22-category-first-reorganization.md:5-7]`.

### Migration Logic
A migration script `scripts/migrate_readme.py` is used to restructure the content. The new format moves language identifiers into inline backtick tags within the entry description `[docs/superpowers/plans/2026-03-22-category-first-reorganization.md:38-40]`.

**Code Entity Mapping for Migration**
```mermaid
graph LR
    subgraph "Input Entities"
        OldReadme["README.md (Language-First)"]
    end

    subgraph "Processing Logic"
        Migrator["scripts/migrate_readme.py"]
        Parser["parse.py (Updated)"]
        Regex["re_langs regex"]
    end

    subgraph "Output Entities"
        NewReadme["README.md (Category-First)"]
        SiteGen["site/generate.py"]
    end

    OldReadme --> Migrator
    Migrator --> NewReadme
    NewReadme --> Parser
    Parser -->|extracts tags| Regex
    Parser --> SiteGen
```
*Sources: `[docs/superpowers/plans/2026-03-22-category-first-reorganization.md:13-25]`, `[docs/superpowers/plans/2026-03-22-category-first-reorganization.md:109-115]`*

### Updated Entry Format
The system transitions from implicit language (via headers) to explicit language tags:
*   **Legacy Regex**: `^\s*- \[(.*)\]\((.*)\) - (.*)$` `[docs/superpowers/plans/2026-03-22-category-first-reorganization.md:42-42]`
*   **New Secondary Regex**: `re_langs = re.compile(r'^((?:`[^`]+`\s*)+)-\s*(.*)$')` which splits tags like `` `Python` `` from the project description `[docs/superpowers/plans/2026-03-22-category-first-reorganization.md:45-47]`.

**Sources:** `[docs/superpowers/plans/2026-03-22-category-first-reorganization.md:1-132]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/review-pr/SKILL.md](.claude/skills/review-pr/SKILL.md)
- [.claude/skills/update-pypi-dates/README.md](.claude/skills/update-pypi-dates/README.md)
- [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py](.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [parse.py](parse.py)
- [site/generate.py](site/generate.py)

</details>



This glossary defines codebase-specific terms, quantitative finance jargon, and domain concepts used within the `awesome-quant` repository. It serves as a technical reference for engineers onboarding to the project's data pipeline and website generation system.

## Core Project Terms

### Entry
A single resource (library, framework, or book) listed in the `README.md`. An entry must follow a specific Markdown format to be correctly parsed by the automation tools.
*   **Implementation**: Parsed using regex in `parse.py` [parse.py:157-170]() and `site/generate.py` [site/generate.py:34-34]().
*   **Validation**: The `review-pr` skill enforces strict formatting rules (e.g., descriptions must end with a period) [ .claude/skills/review-pr/SKILL.md:67-75]().

### Slug / Slugify
The process of converting a human-readable string (like a category name "Trading & Backtesting") into a URL-friendly, lowercase, hyphenated string ("trading-backtesting").
*   **Functions**: `slugify(text)` is implemented in both the parser [parse.py:131-138]() and the site generator [site/generate.py:16-23]().

### Project Thread
A worker class used to parallelize the fetching of metadata (GitHub stars, last commit dates) for multiple entries simultaneously.
*   **Class**: `Project(Thread)` in [parse.py:157-159]().
*   **Data Flow**: The `run()` method extracts URLs, determines the source (GitHub, CRAN, PyPI), and populates a dictionary of metadata [parse.py:166-210]().

---

## Technical Domain Concepts

### CRAN (Comprehensive R Archive Network)
The primary package repository for the R programming language. The pipeline scrapes CRAN pages to find "Published" dates and associated GitHub repositories for R-based quant tools.
*   **Logic**: Handled by the `CranParser(HTMLParser)` class [parse.py:50-89]().
*   **Function**: `get_cran_info(url)` [parse.py:34-44]().

### PyPI (Python Package Index)
The official software repository for Python. The pipeline uses the PyPI JSON API to synchronize "Last Updated" metadata for Python libraries.
*   **API Interaction**: `get_pypi_last_updated(url)` [parse.py:100-112]().
*   **Automation**: A dedicated skill `check_pypi_dates.py` monitors specific packages like `tushare` and `qfrm` to update the README automatically [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:16-21]().

### GitHub Metadata
Data retrieved via the GitHub API, specifically `stargazers_count` and the date of the most recent commit.
*   **Logic**: `get_repo_info(repo)` uses the `PyGithub` library to fetch these metrics [parse.py:141-155]().

---

## System Architecture Diagrams

### Data Extraction Flow
The following diagram illustrates how the system bridges natural language entries in `README.md` to structured data entities used in the pipeline.

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "README.md (Markdown Space)"
        A["- [Project](URL) - Description."] --> B["Markdown String"]
    end

    subgraph "parse.py (Code Entity Space)"
        B --> C["re_entry / _match"]
        C --> D["Project(Thread) Class"]
        D --> E["get_repo_info()"]
        D --> F["get_cran_info()"]
        D --> G["get_pypi_last_updated()"]
    end

    subgraph "Output Space"
        E & F & G --> H["projects.csv"]
    end
```
**Sources**: [README.md:32-42](), [parse.py:157-210](), [site/generate.py:34-34]()

### Website Generation Pipeline
This diagram shows the relationship between the data processing scripts and the final static site output.

**Site Generation Entity Relationship**
```mermaid
graph LR
    subgraph "Input Data"
        R["README.md"]
        C["projects.csv"]
    end

    subgraph "Processing Logic (site/generate.py)"
        R --> P["parse_readme()"]
        C --> L["load_csv()"]
        P & L --> G["generate_html()"]
        G --> B["build_tags_html()"]
    end

    subgraph "Deployment"
        B --> S["site/index.html"]
        S --> GH["GitHub Pages"]
    end
```
**Sources**: [site/generate.py:26-28](), [site/generate.py:110-111](), [site/generate.py:194-195](), [.github/workflows/build.yml:33-40]()

---

## Quant Finance Jargon in Codebase

| Term | Context in Codebase | Reference |
| :--- | :--- | :--- |
| **Backtesting** | A major category for Python and R resources. | [README.md:83-83]() |
| **Greeks** | Mentioned in descriptions for pricing libraries like `vollib`. | [README.md:50-50]() |
| **Implied Volatility** | Targeted by libraries such as `Pyderivatives` and `fypy`. | [README.md:71-72]() |
| **Fixed Income** | Category for pricing bonds and IRS (Interest Rate Swaps). | [README.md:70-70]() |
| **SABR Model** | Specifically implemented in the `pysabr` library. | [README.md:56-56]() |

**Sources**: [README.md:50-83]()

---

## Automation Skills

### review-pr
A Claude-powered automation that validates incoming Pull Requests against repository standards.
*   **File**: [.claude/skills/review-pr/SKILL.md:1-7]()
*   **Key Tool**: Uses `mcp__github__pull_request_read` to analyze diffs [.claude/skills/review-pr/SKILL.md:22-24]().

### update-pypi-dates
A maintenance script that ensures PyPI-hosted projects reflect their latest activity in the README.
*   **File**: [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:1-4]()
*   **Logic**: Compares `upload_time_iso_8601` from PyPI with the existing `(Last updated: ...)` string in the README [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py:88-105]().

**Sources**: [.claude/skills/review-pr/SKILL.md](), [.claude/skills/update-pypi-dates/scripts/check_pypi_dates.py]()