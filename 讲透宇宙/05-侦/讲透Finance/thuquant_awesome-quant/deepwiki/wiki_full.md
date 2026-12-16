# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [papers.md](papers.md)

</details>



This page describes the structure and purpose of the **awesome-quant** repository: a curated, static index of quantitative finance resources targeting a Chinese-language audience. The repository contains no executable code; its value is as a navigational hub connecting practitioners to external tools, platforms, datasets, tutorials, and research papers.

For detailed documentation on individual sections, see the child pages: Data Sources ([1.1](#1.1)), Databases ([1.2](#1.2)), Quantitative Trading Platforms ([1.3](#1.3)), Strategies ([1.4](#1.4)), Backtesting Frameworks ([1.5](#1.5)), Trading APIs ([1.6](#1.6)), Programming Resources ([1.7](#1.7)), Community and Forums ([1.8](#1.8)), Books ([1.9](#1.9)), Notable Information Sources ([1.10](#1.10)), and Regulatory Bodies ([1.11](#1.11)). For the academic papers collection, see Academic Papers ([2](#2)).

---

## Repository Structure

The repository consists of three files.

| File | Role |
|---|---|
| `README.md` | Primary resource index; 11 top-level sections covering the full quant workflow |
| `papers.md` | Curated academic papers collection; ML and Portfolio Management focus |
| `LICENSE` | MIT License, copyright 2016 thuquant |

`README.md` is the dominant document by content weight. `papers.md` is linked from the `论文` (Papers) section of `README.md` at [README.md:195]().

**Diagram: Repository File Map**

```mermaid
graph TD
    REPO["awesome-quant (repository)"]
    README["README.md\n(primary index)"]
    PAPERS["papers.md\n(academic papers)"]
    LICENSE["LICENSE\n(MIT, 2016 thuquant)"]

    REPO --> README
    REPO --> PAPERS
    REPO --> LICENSE

    README -->|"论文 section links to"| PAPERS
```

Sources: [README.md:1-25](), [papers.md:1-4](), [LICENSE:1-3]()

---

## README.md Section Map

The `README.md` document is organized via a top-level table of contents at [README.md:6-24](). Each entry is a markdown anchor. The sections are listed below with their Chinese headings, English translations, and anchor targets.

| Anchor | Chinese Heading | English Meaning | README.md Lines |
|---|---|---|---|
| `#数据源` | 数据源 | Data Sources | [README.md:26-41]() |
| `#数据库` | 数据库 | Databases | [README.md:43-51]() |
| `#量化交易平台` | 量化交易平台 | Quant Trading Platforms | [README.md:53-66]() |
| `#策略` | 策略 | Strategies | [README.md:68-74]() |
| `#回测` | 回测 | Backtesting | [README.md:76-86]() |
| `#交易api` | 交易API | Trading APIs | [README.md:88-98]() |
| `#编程` | 编程 | Programming | [README.md:100-172]() |
| `#论坛` | 论坛 | Forums | [README.md:173-179]() |
| `#书籍` | 书籍 | Books | [README.md:181-191]() |
| `#论文` | 论文 | Papers | [README.md:194-195]() |
| `#值得关注的信息源` | 值得关注的信息源 | Notable Info Sources | [README.md:197-207]() |
| `#政策` | 政策 | Policy / Regulators | [README.md:210-218]() |

Sources: [README.md:6-24]()

---

## Quant Practitioner Workflow

The sections in `README.md` are ordered to mirror a typical quantitative finance workflow. The diagram below maps section anchors to their role in that workflow.

**Diagram: Section Anchors in the Quant Workflow**

```mermaid
flowchart LR
    DS["#数据源\n(TuShare, AkShare,\nQuandl, Wind, pytdx)"]
    DB["#数据库\n(Arctic, InfluxDB,\nTimescaleDB, kdb, OpenTSDB)"]
    PROG["#编程\n(Python, R, C++, Julia)"]
    QTP["#量化交易平台\n(JoinQuant, Ricequant,\nUqer, BigQuant, TqSdk)"]
    ST["#策略\n(myquant/strategy,\nbotvs/strategies)"]
    BT["#回测\n(Zipline, rqalpha,\npyalgotrade, QUANTAXIS,\nQuantConnect/Lean)"]
    API["#交易api\n(CTP, vnpy, easytrader,\nfutuquant, IB API)"]

    DS -->|"raw data feeds"| DB
    DS -->|"streams into"| QTP
    DB -->|"stored data used by"| BT
    PROG -->|"skills to build"| BT
    PROG -->|"skills to build"| ST
    QTP -->|"hosts"| BT
    BT -->|"validates"| ST
    ST -->|"deployed via"| API
    PROG -->|"skills to operate"| API
```

Sources: [README.md:26-98]()

---

## papers.md Structure

The `papers.md` document at [papers.md:1-87]() is a separate collaborative index of academic research. It is organized into two top-level categories.

| Category | Sub-categories |
|---|---|
| Machine Learning Related | Low Frequency Prediction, Reinforcement Learning, Natural Language Processing, High Frequency Trading |
| Portfolio Management | Online Portfolio Selection, Deep Portfolio Theory |

**Diagram: papers.md Section Hierarchy**

```mermaid
graph TD
    PAPERSMD["papers.md"]

    PAPERSMD --> ML["Machine Learning Related\n[papers.md:5-79]"]
    PAPERSMD --> PM["Portfolio Management\n[papers.md:80-85]"]

    ML --> LFP["Low Frequency Prediction\n[papers.md:9-33]"]
    ML --> RL["Reinforcement Learning\n[papers.md:35-43]"]
    ML --> NLP["Natural Language Processing\n[papers.md:46-59]"]
    ML --> HFT["High Frequency Trading\n[papers.md:62-78]"]

    PM --> OPS["Online Portfolio Selection"]
    PM --> DPT["Deep Portfolio Theory"]
```

Sources: [papers.md:1-87]()

---

## Key Tool Categories at a Glance

The following table summarizes the major tool categories, the most prominent entries in each, and where each is documented in this wiki.

| Section | Representative Entries | Wiki Page |
|---|---|---|
| 数据源 Data Sources | `TuShare`, `AkShare`, `Quandl`, `Wind`, `pytdx`, `jqdatasdk` | [1.1](#1.1) |
| 数据库 Databases | `Arctic`, `InfluxDB`, `TimescaleDB`, `OpenTSDB`, `kdb` | [1.2](#1.2) |
| 量化交易平台 Platforms | `JoinQuant`, `Ricequant`, `Uqer`, `BigQuant`, `TqSdk`, `MyQuant` | [1.3](#1.3) |
| 策略 Strategies | `myquant/strategy`, `botvs/strategies`, JoinQuant community | [1.4](#1.4) |
| 回测 Backtesting | `Zipline`, `rqalpha`, `pyalgotrade`, `QUANTAXIS`, `Lean`, `Hikyuu` | [1.5](#1.5) |
| 交易API Trading APIs | `CTP`, `vnpy`, `easytrader`, `futuquant`, IB API, `XAPI2` | [1.6](#1.6) |
| 编程 Programming | Python, R, C++, Julia (tutorials + libraries) | [1.7](#1.7) |
| 论坛 Forums | QuantStack Exchange, JoinQuant, RiceQuant, MyQuant communities | [1.8](#1.8) |
| 书籍 Books | *My Life as a Quant*, *Elements of Statistical Learning*, Hull derivatives | [1.9](#1.9) |
| 值得关注的信息源 Info Sources | arXiv q-fin, Xueqiu accounts, WeChat public accounts, Zhihu | [1.10](#1.10) |
| 政策 Regulators | CSRC, AMAC, SHFE, DCE, ZCE, SSE, SZSE | [1.11](#1.11) |

Sources: [README.md:26-218]()

---

## Audience and Scope

The index is explicitly described as [README.md:4]():

> 一份精心挑选的中文Quant相关资源索引。  
> *(A carefully selected Chinese-language Quant resource index.)*

The primary audience is Chinese-speaking quantitative finance practitioners and students. Most platform links, community links, and book references are oriented toward Chinese domestic markets (A-shares, Chinese futures exchanges), though international resources such as `Quandl`, `Bloomberg API`, `Interactive Brokers API`, `Zipline`, and `QuantConnect/Lean` are also included.

The repository is licensed under the MIT License ([LICENSE:1-3]()) and was originally created in 2016 by `thuquant`.

---

## Other Quant Resource Indexes

`README.md` also lists related external indexes at [README.md:220-231]():

- English-language counterpart: `wilsonfreitas/awesome-quant`
- QuantStart reading list
- QuantNet MFE master reading list
- General `awesome-awesomeness`, `awesome` lists

These are external references only and are not documented further in this wiki.

Sources: [README.md:220-231]()

---

# Page: Data Sources

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **数据源 (Data Sources)** section of `README.md`. It covers all listed tools, APIs, and services for acquiring financial market data, including notes on cost, market coverage, and open-source availability.

For downstream usage of this data (storage), see [Databases](#1.2). For platforms that bundle proprietary data access together with backtesting, see [Quantitative Trading Platforms](#1.3).

---

## Overview

The data sources listed in [README.md:26-41]() span two primary dimensions: **cost** (free vs. paid) and **market focus** (Chinese domestic markets vs. international). Most free/open-source options target the Chinese A-share market, while paid services tend to offer broader or higher-quality datasets.

**Data Source Classification Diagram**

```mermaid
graph TD
    DS["数据源 / Data Sources"]

    DS --> FREE["Free / Open Source"]
    DS --> PAID["Paid / Commercial"]
    DS --> META["Index / Meta"]

    FREE --> TuShare["TuShare\n(tushare.org)"]
    FREE --> pytdx["pytdx\n(github: rainx/pytdx)"]
    FREE --> fooltrader["fooltrader\n(github: foolcage/fooltrader)"]
    FREE --> zvt["zvt\n(github: zvtvz/zvt)"]
    FREE --> jqdatasdk["jqdatasdk\n(github: JoinQuant/jqdatasdk)"]
    FREE --> AkShare["AkShare\n(github: jindaxiang/akshare)"]
    FREE --> Quandl["Quandl\n(quandl.com)"]

    PAID --> Wind["Wind 资讯 EDB"]
    PAID --> Resset["锐思数据 (Resset)"]
    PAID --> GTARSC["国泰安 (GTARSC)"]
    PAID --> Hundsun["恒生 API (hscloud.cn)"]
    PAID --> Bloomberg["Bloomberg API"]
    PAID --> ChinaScope["数库 (ChinaScope)"]
    PAID --> RQData["RQData (ricequant.com)"]

    META --> QuantPedia["Historical Data Sources\n(quantpedia.com)"]
```

Sources: [README.md:26-41]()

---

## Reference Table

| Name | Identifier / Package | Cost | Market Focus | Notes |
|---|---|---|---|---|
| TuShare | `tushare` | Free | China (A-share, macro) | Python package; one of the most widely used Chinese finance data libraries |
| Quandl | `quandl` | Free (core) | International | Financial and economic data; has a free tier and paid premium datasets |
| Wind 资讯 EDB | — | **Paid** | China | Comprehensive economic database; institutional standard in China |
| 锐思数据 (Resset) | — | **Paid** | China | Academic/research-oriented financial data provider |
| 国泰安 (GTARSC) | — | **Paid** | China | Large historical dataset provider, common in academic research |
| 恒生 API | — | **Paid** | China | Provided by Hundsun Technologies; broker/exchange connectivity |
| Bloomberg API | — | **Paid** | International | Industry-standard global financial data terminal API |
| 数库 (ChinaScope) | — | **Paid** | China | Deep-analysis financial data API service |
| Historical Data Sources | — | Free (index) | International | QuantPedia link aggregator; a meta-index of external data sources |
| pytdx | `pytdx` (GitHub: `rainx/pytdx`) | Free | China (TDX) | Python interface to Tongdaxin (通达信) data feeds |
| fooltrader | `fooltrader` (GitHub: `foolcage/fooltrader`) | Free | China (full market) | Open-source quant framework; maintains its own scraped market-wide dataset |
| zvt | `zvt` (GitHub: `zvtvz/zvt`) | Free | China (full market) | Successor to `fooltrader`; includes extensible data `recorder`, factor computation, and backtesting |
| jqdatasdk | `jqdatasdk` (GitHub: `JoinQuant/jqdatasdk`) | Free (quota-limited) | China | SDK for accessing JoinQuant (聚宽) financial data outside their platform |
| RQData | — | **Paid** | China | Data interface from Ricequant (米筐科技); higher-quality tick and factor data |
| AkShare | `akshare` (GitHub: `jindaxiang/akshare`) | Free | China (broadest coverage) | Claims the most comprehensive open Chinese financial data interface library |

Sources: [README.md:26-41]()

---

## Open-Source Data Tools: Code-Level Detail

The following diagram maps open-source data source tools to their GitHub project identifiers and key distinguishing characteristics accessible to a developer.

**Open-Source Data Sources: Project Identifiers and Roles**

```mermaid
flowchart LR
    subgraph "Python Packages (pip installable)"
        TuShare_pkg["tushare\n(tushare.org)"]
        AkShare_pkg["akshare\n(jindaxiang/akshare)"]
        jqdatasdk_pkg["jqdatasdk\n(JoinQuant/jqdatasdk)"]
        pytdx_pkg["pytdx\n(rainx/pytdx)"]
    end

    subgraph "Full Frameworks (with data layer)"
        fooltrader_fw["fooltrader\n(foolcage/fooltrader)"]
        zvt_fw["zvt\n(zvtvz/zvt)\nExtends fooltrader;\nincludes recorder, API,\nfactor calc, backtest"]
    end

    subgraph "External / API-based"
        Quandl_api["quandl\n(quandl.com)\nInternational datasets"]
        QuantPedia_idx["quantpedia.com\nHistoricalData index\n(meta-index only)"]
    end

    TuShare_pkg -->|"feeds"| BT["Backtesting\n& Analysis"]
    AkShare_pkg -->|"feeds"| BT
    jqdatasdk_pkg -->|"feeds"| BT
    pytdx_pkg -->|"feeds"| BT
    zvt_fw -->|"feeds"| BT
    fooltrader_fw -->|"scraped data used by"| zvt_fw
    Quandl_api -->|"feeds"| BT
```

Sources: [README.md:36-41]()

---

## Choosing a Data Source

### For Chinese A-Share Market (Free)

- **`AkShare`** — widest open-source coverage of Chinese financial data; actively maintained.
- **`TuShare`** — well-established, large community, many tutorials built around it in the Chinese quant community.
- **`pytdx`** — accesses Tongdaxin (通达信) data streams directly; useful when you already have TDX installed.
- **`jqdatasdk`** — requires a JoinQuant account but provides structured access to their data outside the platform.
- **`zvt`** — suitable if you want a full pipeline (data → storage → factors → backtesting) in one framework, not just raw data.

### For Chinese A-Share Market (Paid)

- **Wind EDB** — institutional standard; broadest Chinese economic and financial data coverage.
- **国泰安 (GTARSC)** / **锐思 (Resset)** — frequently cited in academic research; useful for historical A-share datasets.
- **RQData** — high-quality, well-documented; natural complement to the Ricequant platform (see [Quantitative Trading Platforms](#1.3)).
- **恒生 API** — for brokerage/exchange-level data and trading infrastructure.

### For International Markets

- **Quandl** — broad international coverage; free tier is suitable for many research tasks.
- **Bloomberg API** — professional grade; requires a Bloomberg terminal subscription.

### Meta / Aggregation

- **Historical Data Sources (QuantPedia)** — not a data provider itself; serves as a directory of external sources for researchers looking for specific datasets.

---

## Role of Data Sources in the Quant Workflow

Data sources sit at the entry point of the quant pipeline. The diagram below shows how they feed into the rest of the system described in this wiki.

**Data Sources in the Broader Quant Pipeline**

```mermaid
flowchart LR
    DS_free["Free Sources\ntushare, akshare,\njqdatasdk, pytdx, zvt"]
    DS_paid["Paid Sources\nWind, GTARSC, Resset,\nBloomberg, RQData"]

    DB["数据库 / Databases\narctic, InfluxDB,\nTimescaleDB, kdb"]
    QTP["量化平台 / Platforms\nJoinQuant, Ricequant,\nUqer, MyQuant, BigQuant"]
    BT["回测 / Backtesting\nZipline, rqalpha,\nQuantaxis, pyalgotrade"]

    DS_free -->|"ingested into"| DB
    DS_paid -->|"ingested into"| DB
    DB -->|"provides historical data to"| BT
    DS_free -->|"direct SDK access from"| QTP
    DS_paid -->|"direct SDK access from"| QTP
    QTP -->|"runs"| BT
```

Sources: [README.md:26-51]()

For details on how data is stored after ingestion, see [Databases](#1.2). For platforms that bundle their own data access (e.g., JoinQuant, Ricequant), see [Quantitative Trading Platforms](#1.3).

---

# Page: Databases

# Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the database solutions listed under **数据库** in `README.md`. These are storage systems suited for quantitative finance workloads — primarily time series data, tick data, and OHLCV records. The focus here is on the storage layer only: for upstream data acquisition tools that feed these databases, see [Data Sources](#1.1). For the backtesting engines and platforms that read from these stores, see [Backtesting Frameworks](#1.5) and [Quantitative Trading Platforms](#1.3).

---

## Role in the Quant Data Pipeline

Databases in this section sit between raw data ingestion and strategy execution. Data pulled from sources such as TuShare, AkShare, or Quandl is written into one of these stores; backtesting engines and live trading systems then query it.

**Diagram: Database Layer Position in the Quant Workflow**

```mermaid
flowchart LR
    DS["数据源\n(TuShare, AkShare,\nQuandl, Wind)"]
    DB["数据库\n(Arctic, InfluxDB,\nTimescaleDB, kdb,\nOpenTSDB, KairosDB,\nMongoDB)"]
    BT["回测引擎\n(Zipline, rqalpha,\nQUANTAXIS)"]
    API["交易API\n(CTP, vnpy)"]

    DS -->|"writes time series / tick data"| DB
    DB -->|"serves historical data"| BT
    DB -->|"serves real-time data"| API
```

Sources: [README.md:43-51]()

---

## Listed Database Solutions

The following seven solutions are catalogued in the 数据库 section:

[README.md:43-51]()

| Name | Underlying Store | Language / Ecosystem | Cost | Primary Strength |
|---|---|---|---|---|
| **Arctic** (`manahl/arctic`) | MongoDB | Python | Free / OSS | Python-native tick & time series store |
| **kdb** (Kx Systems) | Proprietary (Q language) | Proprietary | Paid | Industry-standard HFT / tick database |
| **MongoDB** (blog reference) | MongoDB | Polyglot | Free / OSS | Flexible document store for time series schema |
| **InfluxDB** | Proprietary (Go) | Go | Free / OSS | Distributed time series; line protocol ingest |
| **OpenTSDB** | HBase (Hadoop) | Java | Free / OSS | Scalable distributed time series on HBase |
| **KairosDB** | Cassandra | Java | Free / OSS | Fast scalable time series on Cassandra |
| **TimescaleDB** | PostgreSQL | SQL | Free / OSS | PostgreSQL extension; SQL-compatible time series |

---

## Database Profiles

### Arctic (`manahl/arctic`)

Arctic is described as a high-performance time series and tick data store built on top of MongoDB, with a Python API. It is the most directly Python-friendly option in the list and is commonly paired with pandas DataFrames.

- **Backing store:** MongoDB
- **Interface:** Python (`arctic` library)
- **Data types:** Time series (OHLCV), tick data, versioned data frames
- **Use case:** Python-first quant teams who need versioned historical data accessible directly in pandas

### kdb / kdb+ (Kx Systems)

kdb is a column-store time series database used widely in professional trading environments. It uses the `q` programming language. It is listed as a paid solution.

- **Backing store:** Proprietary columnar format
- **Interface:** `q` language; C/C++/Java/Python APIs available
- **Data types:** Tick data, order book data, time series
- **Use case:** Institutional HFT and low-latency environments where query performance on billions of rows is critical

### MongoDB (Time Series Schema)

The listing references a MongoDB blog post on schema design for time series data rather than a dedicated time series product. MongoDB's document model can be adapted for OHLCV storage, and it underpins Arctic.

- **Backing store:** MongoDB document store
- **Interface:** Polyglot (drivers for Python, Java, Go, etc.)
- **Use case:** Teams already operating MongoDB infrastructure who want to avoid an additional database dependency

### InfluxDB

InfluxDB is a purpose-built time series database written in Go with its own query language (InfluxQL / Flux). It supports a distributed deployment model.

- **Backing store:** Proprietary TSM (Time-Structured Merge Tree) engine
- **Interface:** HTTP API; InfluxQL / Flux query languages; client libraries for Python, Go, Java
- **Data types:** Any tagged numeric time series (price, volume, indicators)
- **Use case:** Teams wanting a self-hosted, operationally simple time series store with built-in retention policies and continuous queries

### OpenTSDB

OpenTSDB is a distributed time series database that stores data in HBase, providing horizontal scalability as part of a Hadoop ecosystem.

- **Backing store:** HBase
- **Interface:** HTTP API; query via OpenTSDB query language
- **Use case:** Teams with existing HBase/Hadoop infrastructure who need to store large-scale market data

### KairosDB

KairosDB is a fast, scalable time series database backed by Apache Cassandra.

- **Backing store:** Cassandra
- **Interface:** HTTP REST API; Java client
- **Use case:** Teams operating Cassandra clusters who want to layer a time series interface on top

### TimescaleDB

TimescaleDB is a PostgreSQL extension that adds time series optimizations (automatic partitioning, time-bucketing functions) while remaining fully SQL-compatible.

- **Backing store:** PostgreSQL
- **Interface:** Standard SQL (PostgreSQL wire protocol); compatible with all PostgreSQL clients
- **Use case:** Teams already using PostgreSQL or needing SQL joins across relational and time series data; compatible with ORMs and BI tools

---

## Architectural Comparison

**Diagram: Database Backing Store Architecture**

```mermaid
graph TD
    subgraph "Python-Native"
        Arctic["Arctic\n(manahl/arctic)\nPython API"]
        Arctic --> Mongo1["MongoDB\n(backing store)"]
    end

    subgraph "Proprietary / Commercial"
        kdb["kdb+\n(Kx Systems)\nQ language"]
    end

    subgraph "Purpose-Built OSS Time Series"
        InfluxDB["InfluxDB\nGo / TSM engine\nInfluxQL / Flux"]
    end

    subgraph "SQL-Compatible"
        TimescaleDB["TimescaleDB\nPostgreSQL extension\nStandard SQL"]
        TimescaleDB --> PG["PostgreSQL"]
    end

    subgraph "Distributed / Big Data"
        OpenTSDB["OpenTSDB\nHTTP API"] --> HBase["HBase\n(Hadoop)"]
        KairosDB["KairosDB\nHTTP API"] --> Cassandra["Cassandra"]
    end

    subgraph "Document Store Direct"
        MongoDB["MongoDB\n(direct schema design)"]
    end
```

Sources: [README.md:43-51]()

---

## Selection Guide

**Diagram: Decision Path for Database Selection**

```mermaid
flowchart TD
    Q1{"Primary language\nis Python?"}
    Q1 -->|"Yes"| Q2{"Need versioned\nDataFrame snapshots?"}
    Q1 -->|"No"| Q3{"Institutional /\nHFT workload?"}

    Q2 -->|"Yes"| Arctic["Arctic\n(manahl/arctic)"]
    Q2 -->|"No"| Q4{"Existing\ninfrastructure?"}

    Q3 -->|"Yes"| kdb["kdb+\n(Kx Systems) — Paid"]
    Q3 -->|"No"| Q5{"Need SQL\ncompatibility?"}

    Q4 -->|"MongoDB"| MongoD["MongoDB\n(direct schema)"]
    Q4 -->|"PostgreSQL"| TimescaleDB["TimescaleDB"]
    Q4 -->|"Cassandra"| KairosDB["KairosDB"]
    Q4 -->|"HBase / Hadoop"| OpenTSDB["OpenTSDB"]
    Q4 -->|"None"| InfluxDB["InfluxDB"]

    Q5 -->|"Yes"| TimescaleDB2["TimescaleDB"]
    Q5 -->|"No"| InfluxDB2["InfluxDB"]
```

Sources: [README.md:43-51]()

---

## Key Properties Summary

| Property | Arctic | kdb | InfluxDB | TimescaleDB | OpenTSDB | KairosDB | MongoDB |
|---|---|---|---|---|---|---|---|
| Open source | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Free to use | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ |
| SQL interface | ✗ | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Python client | ✓ (native) | ✓ (3rd party) | ✓ | ✓ | ✓ | ✓ | ✓ |
| Horizontal scale | Limited | ✓ | ✓ | Limited | ✓ | ✓ | ✓ |
| Tick data focus | ✓ | ✓ | Partial | Partial | ✗ | ✗ | ✗ |
| Requires external cluster | ✓ (MongoDB) | ✗ | ✗ | ✗ | ✓ (HBase) | ✓ (Cassandra) | ✗ |

Sources: [README.md:43-51]()

---

## Notes for Practitioners

- **Arctic** is the most natural fit for Python-based quant workflows, given its direct MongoDB integration and DataFrame-oriented API. It is listed first in the index.
- **kdb** is the de facto standard in professional trading desks but requires familiarity with the `q` language and incurs licensing costs.
- **InfluxDB** and **TimescaleDB** are operationally straightforward self-hosted options for teams without existing big data infrastructure.
- **OpenTSDB** and **KairosDB** are appropriate only when HBase or Cassandra clusters are already in operation; the operational overhead of these systems is significant for small teams.
- The MongoDB blog reference is not a standalone product — it documents schema patterns that underpin tools like Arctic.

Sources: [README.md:43-51]()

---

# Page: Quantitative Trading Platforms

# Quantitative Trading Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the quantitative trading platforms listed in the `量化交易平台` section of [README.md:53-66](). These are integrated environments for strategy development, backtesting, and live trading — distinct from standalone backtesting engines (see [Backtesting Frameworks](#1.5)), raw data connectors (see [Data Sources](#1.1)), and low-level broker APIs (see [Trading APIs](#1.6)).

---

## Overview

Quantitative trading platforms bundle data access, a strategy execution environment, and often a backtesting runtime into a single product. They vary along four primary axes:

- **Deployment**: cloud-hosted (browser-based) vs. locally installed
- **Primary language**: Python, MATLAB, C++, proprietary scripting, or no-code
- **Asset class focus**: A-shares, futures, options, digital currencies, or multi-asset
- **Openness**: free/open-source vs. commercial/subscription

The `量化交易平台` section of `README.md` lists twelve platforms targeting primarily the Chinese domestic market, with two exceptions (MetaTrader 5, BotVS with crypto support) that serve broader audiences.

Sources: [README.md:53-66]()

---

## Platform Comparison Table

| Platform | Primary Language(s) | Deployment | Asset Classes | Cost | Notable Feature |
|---|---|---|---|---|---|
| JoinQuant (聚宽) | Python | Online (cloud) | A-shares, funds | Free tier | Large community; paired with `jqdatasdk` |
| Uqer (优矿) | Python | Online (cloud) | A-shares, futures | Free tier | 通联数据 data integration |
| Ricequant (米筐) | Python, Java | Online (cloud) | A-shares, futures | Free tier | Paired with `rqalpha` open-source engine |
| MyQuant (掘金量化) | C/C++, C#, MATLAB, Python, R | Local + Online | Equities, futures | Free tier | Broadest language support |
| Auto-Trader | MATLAB | Local | Equities, futures | Commercial | MATLAB-native workflow |
| MultiCharts CN | EasyLanguage (proprietary) | Local | Futures, equities | Commercial | Port of MultiCharts international |
| BotVS | JavaScript, Python | Online (cloud) | Futures, equities, crypto | Subscription | First CN platform with crypto support |
| Tradeblazer (TB) | TradeBlazer Script (proprietary) | Local | Futures | Commercial | Dominant futures algo platform |
| MetaTrader 5 | MQL5 (proprietary) | Local | Forex, equities, futures | Free | International multi-asset standard |
| BigQuant | Python | Online (cloud) | A-shares | Subscription | AI/ML feature engineering focus |
| TqSdk (天勤量化) | Python | Local package | Futures, options, equities | Free | Open-source; `tqsdk-python` on GitHub |
| 果仁网 | None (no-code) | Online (cloud) | A-shares | Free tier | Rule-based stock screening, no code |

Sources: [README.md:53-66]()

---

## Platform Classification by Deployment

**Diagram: Platform Deployment Model**

```mermaid
graph LR
  subgraph "Online / Cloud-Hosted"
    JQ["JoinQuant\n(joinquant.com)"]
    UQ["Uqer\n(uqer.io)"]
    RQ["Ricequant\n(ricequant.com)"]
    BQ["BigQuant\n(bigquant.com)"]
    BV["BotVS\n(botvs.com)"]
    GR["Guoren\n(guorn.com)"]
  end

  subgraph "Local / Desktop Install"
    MQ["MyQuant\n(myquant.cn)"]
    AT["Auto-Trader\n(atrader.com.cn)"]
    MC["MultiCharts CN\n(multicharts.cn)"]
    TB["Tradeblazer\n(tradeblazer.net)"]
    MT["MetaTrader 5\n(metatrader5.com)"]
  end

  subgraph "Open-Source Package"
    TQ["TqSdk\n(tqsdk-python on GitHub)"]
  end
```

Sources: [README.md:55-66]()

---

## Platform Classification by Language

**Diagram: Platforms Mapped to Primary Language(s)**

```mermaid
graph TD
  PY["Python"]
  JAVA["Java"]
  CPP["C / C++"]
  CS["C#"]
  MAT["MATLAB"]
  R["R"]
  JS["JavaScript"]
  MQL["MQL5"]
  PROP["Proprietary Script"]
  NOCODE["No-Code"]

  PY --> JQ2["JoinQuant"]
  PY --> UQ2["Uqer"]
  PY --> RQ2["Ricequant"]
  PY --> MQ2["MyQuant"]
  PY --> BV2["BotVS"]
  PY --> BQ2["BigQuant"]
  PY --> TQ2["TqSdk\n(tqsdk-python)"]

  JAVA --> RQ2

  CPP --> MQ2
  CS --> MQ2
  MAT --> MQ2
  MAT --> AT2["Auto-Trader"]
  R --> MQ2

  JS --> BV2

  MQL --> MT2["MetaTrader 5"]

  PROP --> MC2["MultiCharts CN"]
  PROP --> TB2["Tradeblazer (TB)"]

  NOCODE --> GR2["Guoren (果仁网)"]
```

Sources: [README.md:55-66]()

---

## Platform Descriptions

### JoinQuant (聚宽量化交易平台)

[README.md:55]()

- **URL**: `joinquant.com`
- **Language**: Python only
- **Deployment**: Cloud (browser-based IDE)
- **Asset classes**: A-shares, ETFs, funds
- **Key integration**: `jqdatasdk` (listed separately under Data Sources) provides a Python SDK to access JoinQuant's data outside the platform. The platform's community resources are indexed under Strategies (see [Strategies](#1.4)) and its community forum under [Community and Forums](#1.8).

---

### Uqer — 优矿 (通联量化实验室)

[README.md:56]()

- **URL**: `uqer.io`
- **Language**: Python only
- **Deployment**: Cloud
- **Asset classes**: A-shares, futures
- **Key integration**: Backed by 通联数据 (Tong Lian Data). Community strategy examples are listed at `uqer.io/community/share/...`.

---

### Ricequant (米筐量化交易平台)

[README.md:57]()

- **URL**: `ricequant.com`
- **Language**: Python, Java
- **Deployment**: Cloud
- **Asset classes**: A-shares, futures
- **Key integration**: Ricequant open-sourced its backtesting engine as `rqalpha` (see [Backtesting Frameworks](#1.5)). Its data API is available separately as `RQData` (listed under Data Sources, see [Data Sources](#1.1)).

---

### MyQuant — 掘金量化

[README.md:58]()

- **URL**: `myquant.cn`
- **Language**: C/C++, C#, MATLAB, Python, R
- **Deployment**: Local client + cloud strategy hosting
- **Asset classes**: Equities, futures
- **Key integration**: The `myquant/strategy` GitHub repository (listed under Strategies) contains a collection of example strategies for this platform.

---

### Auto-Trader

[README.md:59]()

- **URL**: `atrader.com.cn`
- **Language**: MATLAB
- **Deployment**: Local desktop application
- **Asset classes**: Equities, futures
- **Notes**: Targeted at practitioners who are already using MATLAB for research and want a native trading workflow without switching languages.

---

### MultiCharts CN (MultiCharts 中国版)

[README.md:60]()

- **URL**: `multicharts.cn`
- **Language**: EasyLanguage (proprietary, similar to PowerLanguage)
- **Deployment**: Local desktop application
- **Asset classes**: Futures, equities
- **Notes**: Chinese localization of the international MultiCharts platform. Suited for practitioners familiar with the international MultiCharts/TradeStation ecosystem.

---

### BotVS

[README.md:61]()

- **URL**: `botvs.com`
- **Language**: JavaScript, Python
- **Deployment**: Cloud
- **Asset classes**: Traditional futures, equities, **digital currencies (crypto)**
- **Notes**: Listed as the first Chinese platform to support all three asset class types in one environment. The `botvs/strategies` GitHub repository (indexed under Strategies) provides example strategies in both JavaScript and Python.

---

### Tradeblazer — 交易开拓者 (TB)

[README.md:62]()

- **URL**: `tradeblazer.net`
- **Language**: TradeBlazer Script (proprietary)
- **Deployment**: Local desktop application
- **Asset classes**: Futures (primary focus)
- **Notes**: One of the most established futures algo-trading platforms in the Chinese domestic market. The `quantdigger` backtesting framework (see [Backtesting Frameworks](#1.5)) was explicitly designed to mimic TB's concise strategy syntax.

---

### MetaTrader 5

[README.md:63]()

- **URL**: `metatrader5.com`
- **Language**: MQL5 (proprietary)
- **Deployment**: Local desktop application
- **Asset classes**: Forex, equities, futures, CFDs
- **Notes**: The only internationally dominant platform in this list. Primarily used for forex and CFD trading. Strategy scripts are called "Expert Advisors" in MQL5 terminology.

---

### BigQuant

[README.md:64]()

- **URL**: `bigquant.com`
- **Language**: Python
- **Deployment**: Cloud
- **Asset classes**: A-shares
- **Notes**: Differentiates itself through AI and machine learning feature engineering tools integrated directly into the strategy development workflow. Positioned for practitioners who want ML pipelines rather than pure alpha research.

---

### TqSdk — 天勤量化

[README.md:65]()

- **GitHub**: `shinnytech/tqsdk-python`
- **Language**: Python
- **Deployment**: Local Python package (`pip install tqsdk`)
- **Asset classes**: Futures, options, equities
- **Cost**: Free; data access is also free
- **Notes**: Unlike the other platforms, TqSdk is a pure open-source Python package rather than a hosted platform. It supports both live trading and historical backtesting within the same API surface. Published by 快期 (Shinny Tech).

---

### Guoren — 果仁网

[README.md:66]()

- **URL**: `guorn.com`
- **Language**: None required (no-code)
- **Deployment**: Cloud (browser-based)
- **Asset classes**: A-shares (stock screening focus)
- **Notes**: Designed for practitioners who want rule-based stock screening and backtesting without writing code. Factor-based screening rules are configured through a UI rather than a scripting environment.

---

## Relationship to Related Sections

The platforms above sit at the center of the quant workflow. The diagram below shows how they connect to adjacent resource categories documented in other wiki pages.

**Diagram: Platform Integration in the Quant Workflow**

```mermaid
flowchart LR
  DS["Data Sources\n(TuShare, AkShare,\njqdatasdk, RQData)\n→ see page 1.1"]
  QTP["Quantitative Trading Platforms\n(JoinQuant, Ricequant,\nUqer, MyQuant,\nBigQuant, TqSdk...)"]
  BT["Backtesting Engines\n(rqalpha, zipline,\nQUANTAXIS)\n→ see page 1.5"]
  ST["Strategies\n(myquant/strategy,\nbotvs/strategies)\n→ see page 1.4"]
  API["Trading APIs\n(CTP, vnpy, easytrader,\nfutuquant)\n→ see page 1.6"]

  DS -->|"feeds data into"| QTP
  QTP -->|"hosts or integrates"| BT
  BT -->|"validates"| ST
  QTP -->|"connects to brokers via"| API
```

Sources: [README.md:53-97]()

---

## Open-Source Code Entities

Several platforms publish companion open-source packages. The table below maps platform names to their code artifacts referenced in the repository.

| Platform | Code Entity | Where Referenced |
|---|---|---|
| Ricequant | `ricequant/rqalpha` (GitHub) | Backtesting section [README.md:80]() |
| TqSdk (天勤量化) | `shinnytech/tqsdk-python` (GitHub) | Platforms section [README.md:65]() |
| JoinQuant | `JoinQuant/jqdatasdk` (GitHub) | Data sources section [README.md:39]() |
| BotVS | `botvs/strategies` (GitHub) | Strategies section [README.md:74]() |
| MyQuant | `myquant/strategy` (GitHub) | Strategies section [README.md:70]() |

**Diagram: Platform Names to GitHub Repository Identifiers**

```mermaid
graph LR
  RQ["Ricequant\n(ricequant.com)"] -->|"open-source engine"| RQA["ricequant/rqalpha"]
  RQ -->|"data SDK"| RQDATA["ricequant.com/introduce_rqdata"]

  JQ["JoinQuant\n(joinquant.com)"] -->|"data SDK"| JQSDK["JoinQuant/jqdatasdk"]

  TQ["TqSdk\n(天勤量化)"] -->|"package"| TQSDK["shinnytech/tqsdk-python"]

  BV["BotVS\n(botvs.com)"] -->|"strategy examples"| BVST["botvs/strategies"]

  MYQ["MyQuant\n(myquant.cn)"] -->|"strategy examples"| MYQST["myquant/strategy"]
```

Sources: [README.md:39](), [README.md:65](), [README.md:70](), [README.md:74](), [README.md:80]()

---

# Page: Strategies

# Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **策略 (Strategies)** section of `README.md`. It covers external repositories, community indexes, and curated collections that provide example quantitative trading strategies and learning materials.

This page is specifically about *where to find* strategy implementations and references. For information about the *platforms* that host and execute strategies, see [Quantitative Trading Platforms](#1.3). For information about *backtesting frameworks* that validate strategies before deployment, see [Backtesting Frameworks](#1.5).

---

## Overview

The strategy resources listed in this index are a mix of:

- **GitHub repositories** containing runnable strategy code
- **Community indexes** aggregating notable strategies from platform users
- **Learning-oriented posts** that combine tutorials with strategy examples

These resources are tightly coupled to specific trading platforms. A strategy from `myquant/strategy` is written for 掘金量化 (MyQuant), while strategies in `botvs/strategies` target the BotVS platform. Platform-agnostic materials (such as the JoinQuant Xueqiu post) tend to focus on pedagogy rather than production-ready code.

**Diagram: Strategies in the Quant Workflow**

```mermaid
flowchart LR
    DS["数据源\n(Data Sources)"]
    BT["回测引擎\n(Backtesting Engines)"]
    ST["策略资源\n(Strategy Resources)"]
    API["交易API\n(Trading APIs)"]
    QTP["量化平台\n(Platforms)"]

    DS -->|"provides data for"| ST
    ST -->|"validated by"| BT
    BT -->|"deployed via"| API
    QTP -->|"hosts community\nstrategy indexes"| ST
```

Sources: [README.md:68-75]()

---

## Listed Resources

The following six resources appear under `## 策略` in `README.md`:

| Resource | Type | Platform | Language(s) |
|---|---|---|---|
| JoinQuant 量化学习资料 (Xueqiu post) | Tutorial + strategy collection | JoinQuant | Python |
| `myquant/strategy` | GitHub repository | MyQuant (掘金量化) | Python, C/C++, C#, MATLAB, R |
| 优矿社区内容索引 | Community index | Uqer (优矿) | Python |
| RiceQuant 2016年优秀策略汇总 | Community index | RiceQuant (米筐) | Python, Java |
| 雪球选股 | Stock screening tool/account | Xueqiu (雪球) | N/A (no-code) |
| `botvs/strategies` | GitHub repository | BotVS | JavaScript, Python |

Sources: [README.md:68-74]()

---

## Resource Details

### JoinQuant 量化学习资料 (Xueqiu Post)

A post on the Xueqiu (雪球) social finance network curated by the JoinQuant platform. It aggregates:

- Quantitative learning materials for beginners
- Classic trading strategy examples implemented in Python
- A Python introduction track aimed at new quant practitioners

This is primarily a **learning resource** rather than a production code repository. It is a suitable entry point for practitioners who are new to Python-based quant development and want to see complete, annotated examples.

Sources: [README.md:69]()

---

### `myquant/strategy` — 掘金策略集锦

A GitHub repository maintained by the MyQuant (掘金量化) platform team. It provides a curated set of example strategies (`策略集锦` = "strategy collection") that run on the 掘金量化 platform.

Key characteristics:
- Strategies are written to run against the MyQuant SDK
- The platform supports multiple languages (C/C++, C#, MATLAB, Python, R), so the repository may include examples in several of these
- Acts as an official reference implementation gallery for the platform

**Diagram: `myquant/strategy` Repository Structure and Platform Relationship**

```mermaid
graph TD
    REPO["myquant/strategy\n(GitHub repo)"]
    PLAT["掘金量化平台\n(myquant.cn)"]
    SDK["MyQuant SDK"]
    STRATS["Example Strategies\n(.py, .cpp, etc.)"]

    REPO --> STRATS
    STRATS -->|"execute via"| SDK
    SDK -->|"hosted by"| PLAT
    PLAT -->|"maintains"| REPO
```

Sources: [README.md:70](), [README.md:58]()

---

### 优矿社区内容索引 (Uqer Community Index)

An index page on the Uqer (优矿) platform community that aggregates notable user-submitted research notes, strategy write-ups, and notebooks. This is a **community-curated index**, not a standalone code repository.

Uqer is a Python-based online quant platform (see [Quantitative Trading Platforms](#1.3)), and the strategies here are written as Jupyter-style notebooks that can be executed directly in the Uqer environment.

Sources: [README.md:71](), [README.md:56]()

---

### RiceQuant 米筐量化社区 — 2016年优秀策略汇总

A community thread on the RiceQuant (米筐) platform forum that compiles the best strategies and research posts submitted since April 2016. Like the Uqer index, this is a **curated community aggregation** rather than a version-controlled code repository.

Strategies in this collection run on the RiceQuant platform and are typically implemented in Python (or Java, as RiceQuant supports both).

Sources: [README.md:72](), [README.md:57]()

---

### 雪球选股 (Xueqiu Stock Screening)

A Xueqiu (雪球) account/page dedicated to stock selection (选股). Unlike the other resources listed here, this is a **no-code, UI-driven** tool. It provides:

- Pre-built stock screening filters
- Factor-based ranking lists
- Community discussion around selection criteria

This resource is suitable for practitioners who want to survey popular factor-based selection approaches without writing code.

Sources: [README.md:73]()

---

### `botvs/strategies` — JavaScript / Python 量化交易

A GitHub repository maintained by the BotVS platform. It contains strategy examples written in **JavaScript** and **Python** targeting the BotVS platform, which is notable as the only platform in this index that explicitly supports both traditional futures/equities and **digital currencies (cryptocurrency)**.

**Diagram: `botvs/strategies` Platform and Language Relationship**

```mermaid
graph TD
    REPO["botvs/strategies\n(GitHub repo)"]
    JS["JavaScript\nStrategies"]
    PY["Python\nStrategies"]
    PLAT["BotVS Platform\n(botvs.com)"]
    FUT["Traditional Futures\n& Equities"]
    CRYPTO["Digital Currency\n(Cryptocurrency)"]

    REPO --> JS
    REPO --> PY
    JS -->|"run on"| PLAT
    PY -->|"run on"| PLAT
    PLAT --> FUT
    PLAT --> CRYPTO
```

The JavaScript support makes BotVS's strategy collection unique among the listed resources, which are otherwise Python-dominant.

Sources: [README.md:74](), [README.md:61]()

---

## Platform Coverage Summary

The diagram below maps each strategy resource to the platform it is associated with:

**Diagram: Strategy Resources → Platform Mapping**

```mermaid
graph LR
    JQ_POST["JoinQuant Xueqiu Post"]
    MYQUANT_REPO["myquant/strategy"]
    UQER_IDX["优矿社区内容索引"]
    RQ_THREAD["RiceQuant策略汇总"]
    XQ_STOCK["雪球选股"]
    BOTVS_REPO["botvs/strategies"]

    JQ_PLAT["JoinQuant\n(joinquant.com)"]
    MYQUANT_PLAT["MyQuant\n(myquant.cn)"]
    UQER_PLAT["Uqer\n(uqer.io)"]
    RQ_PLAT["RiceQuant\n(ricequant.com)"]
    XQ_PLAT["Xueqiu\n(xueqiu.com)"]
    BOTVS_PLAT["BotVS\n(botvs.com)"]

    JQ_POST --> JQ_PLAT
    MYQUANT_REPO --> MYQUANT_PLAT
    UQER_IDX --> UQER_PLAT
    RQ_THREAD --> RQ_PLAT
    XQ_STOCK --> XQ_PLAT
    BOTVS_REPO --> BOTVS_PLAT
```

Sources: [README.md:68-74]()

---

## Relationship to Other Sections

| Related Section | Relationship |
|---|---|
| [Quantitative Trading Platforms](#1.3) | Each strategy resource is associated with a specific platform listed there |
| [Backtesting Frameworks](#1.5) | After sourcing a strategy from these collections, a backtesting engine (Zipline, rqalpha, etc.) is used to validate it |
| [Trading APIs](#1.6) | After validation, strategies are deployed through APIs such as CTP or vnpy |
| [Community and Forums](#1.8) | The RiceQuant and Uqer indexes are part of larger community forums also documented there |

---

# Page: Backtesting Frameworks

# Backtesting Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the backtesting engines and frameworks listed under the **回测** (Backtesting) section of `README.md`. It covers each framework's programming language support, execution model, integration points, and market focus.

Backtesting sits between strategy development and live trading in the standard quant workflow. For the strategy resources that produce the logic being tested, see [Strategies](#1.4). For the trading platforms that embed some of these engines, see [Quantitative Trading Platforms](#1.3). For the trading APIs used to execute live signals after backtesting, see [Trading APIs](#1.6).

---

## Position in the Quant Workflow

**Diagram: Backtesting in the Overall Pipeline**

```mermaid
flowchart LR
    DS["数据源\n(TuShare, AkShare,\nQuandl)"]
    DB["数据库\n(Arctic, InfluxDB,\nTimescaleDB)"]
    ST["策略\n(Strategy Logic)"]
    BT["回测引擎\nBacktesting Frameworks"]
    API["交易API\n(CTP, vnpy,\neasytrader)"]

    DS -->|"feeds"| DB
    DB -->|"historical data"| BT
    ST -->|"strategy code"| BT
    BT -->|"validated strategy"| API
```

Sources: [README.md:76-87]()

---

## Framework Overview

The table below summarizes all ten frameworks listed in `README.md`.

| Framework | Language(s) | Execution Model | Market Focus | Key Integration / Notes |
|---|---|---|---|---|
| `Zipline` | Python | Event-driven | US markets (Quantopian) | Pairs with `pyfolio` for analytics |
| `pyalgotrade` | Python | Event-driven | General | Pure Python, standalone |
| `pyalgotrade-cn` | Python | Event-driven | A-shares (China) | Extends `pyalgotrade`; integrates `tushare` for live data |
| `rqalpha` | Python | Event-driven | China (Ricequant) | Open-sourced by Ricequant platform |
| `quantdigger` | Python | Mixed | General / China | Strategy syntax modeled after TB (TradeBlaster) and Pyramid |
| `pyktrader` | Python | Event-driven | China Futures | Uses `pyctp` interface + `vnpy` `eventEngine`; `tkinter` GUI |
| `Lean` | C#, Python, F#, VB, Java | Event-driven | Multi-asset, global | QuantConnect cloud + local; broadest language support |
| `QUANTAXIS` | Python | Event-driven | China (A-shares, futures) | Full-stack: data, strategy, backtest, risk for small teams |
| `Hikyuu` | Python / C++ | Mixed | China (A-shares) | C++ core for performance, Python API for strategy authoring |
| `StarQuant` | Python / C++ | Event-driven | General | Comprehensive: backtest + live trading system |

Sources: [README.md:77-87]()

---

## Framework Details

### Zipline

- **Repository:** `quantopian/zipline`
- **Language:** Python
- **Model:** Event-driven
- **Notes:** Originally developed by Quantopian. The canonical Python backtesting engine. Works natively with `pyfolio` (listed under Python libraries) for portfolio and risk analytics. Primarily oriented toward US equity markets.

### pyalgotrade

- **Repository:** `gbeced/pyalgotrade`
- **Language:** Python
- **Model:** Event-driven
- **Notes:** Pure Python, no mandatory external dependencies. Suitable as a teaching framework and as the base for extensions.

### pyalgotrade-cn

- **Repository:** `Yam-cn/pyalgotrade-cn`
- **Language:** Python
- **Model:** Event-driven
- **Notes:** A fork of `pyalgotrade` extended for the Chinese A-share market. Adds historical A-share market data for backtesting and integrates `tushare` for real-time data feed.

### rqalpha

- **Repository:** `ricequant/rqalpha`
- **Language:** Python
- **Model:** Event-driven
- **Notes:** Open-sourced by the Ricequant platform (see [Quantitative Trading Platforms](#1.3)). Designed to be the local engine equivalent of what runs on the Ricequant cloud platform.

### quantdigger

- **Repository:** `QuantFans/quantdigger`
- **Language:** Python
- **Model:** Mixed (supports vectorized and event-driven styles)
- **Notes:** Strategy syntax is intentionally modeled after commercial platforms TB (TradeBlaster) and Pyramid, lowering the learning curve for users migrating from those systems.

### pyktrader

- **Repository:** `harveywwu/pyktrader`
- **Language:** Python
- **Model:** Event-driven
- **Notes:** Built on top of `pyctp` (CTP interface wrapper) and borrows the `eventEngine` from `vnpy`. Uses `tkinter` as the GUI layer. Primarily targeting China futures trading.

### Lean (QuantConnect)

- **Repository:** `QuantConnect/Lean`
- **Language:** C#, Python, F#, VB, Java
- **Model:** Event-driven
- **Notes:** The engine behind the QuantConnect cloud platform. It is the only framework on this list that is not Python-only and supports the broadest set of asset classes (equities, futures, options, forex, crypto). Can be run locally or on the QuantConnect cloud.

### QUANTAXIS

- **Repository:** `yutiansut/QUANTAXIS`
- **Language:** Python
- **Model:** Event-driven
- **Notes:** A full-stack framework targeting small-to-medium strategy teams. Includes data management, strategy authoring, backtesting, and risk management in one system.

### Hikyuu

- **Website/Repository:** `hikyuu.org`
- **Language:** Python (API), C++ (core)
- **Model:** Mixed
- **Notes:** Uses C++ for computational performance in the backtesting core and exposes a Python API for strategy development. Focused on Chinese A-share market research.

### StarQuant

- **Repository:** `physercoe/starquant`
- **Language:** Python / C++
- **Model:** Event-driven
- **Notes:** Combines backtesting and live trading in a single system. Uses C++ for low-latency components and Python for strategy logic.

Sources: [README.md:77-87]()

---

## Integration and Dependency Map

**Diagram: Framework Dependencies and Integration Points**

```mermaid
graph TD
    TuShare["tushare\n(data source)"]
    pyctp["pyctp\n(CTP wrapper)"]
    vnpyEE["vnpy eventEngine"]
    tkinter["tkinter\n(GUI)"]
    pyfolio["pyfolio\n(analytics)"]
    CTP["CTP API\n(China futures)"]
    Ricequant["Ricequant Platform"]

    zipline["zipline"]
    pyalgotrade["pyalgotrade"]
    pyalgotradecp["pyalgotrade-cn"]
    rqalpha["rqalpha"]
    quantdigger["quantdigger"]
    pyktrader["pyktrader"]
    LEAN["Lean"]
    QUANTAXIS["QUANTAXIS"]
    Hikyuu["Hikyuu\n(Python+C++)"]
    StarQuant["StarQuant\n(Python+C++)"]

    pyalgotrade -->|"extended by"| pyalgotradecp
    pyalgotradecp -->|"integrates"| TuShare
    pyktrader -->|"uses"| pyctp
    pyktrader -->|"uses"| vnpyEE
    pyktrader -->|"uses"| tkinter
    pyctp -->|"wraps"| CTP
    zipline -->|"pairs with"| pyfolio
    rqalpha -->|"open-sourced by"| Ricequant
```

Sources: [README.md:77-87](), [README.md:79-82]()

---

## Choosing a Framework

**Diagram: Decision Tree for Framework Selection**

```mermaid
flowchart TD
    A["What is your primary\nprogramming language?"]
    A -->|"Python only"| B["Target market?"]
    A -->|"C# / Java / F# / VB"| LEAN["Lean (QuantConnect)"]
    A -->|"Python + C++\n(performance critical)"| C["Scope?"]

    B -->|"US / Global"| zipline["zipline"]
    B -->|"China A-shares"| D["Need live data feed?"]
    B -->|"China Futures"| pyktrader["pyktrader"]
    B -->|"General / team use"| QUANTAXIS["QUANTAXIS"]

    D -->|"Yes (tushare)"| pyalgotradecp["pyalgotrade-cn"]
    D -->|"No"| E["Prefer Ricequant ecosystem?"]
    E -->|"Yes"| rqalpha["rqalpha"]
    E -->|"No"| quantdigger["quantdigger\n(TB/Pyramid syntax)"]

    C -->|"Research only"| Hikyuu["Hikyuu"]
    C -->|"Backtest + live trading"| StarQuant["StarQuant"]
```

Sources: [README.md:76-87]()

---

## Language and Approach Summary

| Language | Frameworks |
|---|---|
| Python only | `Zipline`, `pyalgotrade`, `pyalgotrade-cn`, `rqalpha`, `quantdigger`, `QUANTAXIS` |
| Python + C++ | `Hikyuu`, `StarQuant` |
| Python + C# + F# + VB + Java | `Lean` |
| Python (with CTP C API via `pyctp`) | `pyktrader` |

| Execution Model | Frameworks |
|---|---|
| Event-driven | `Zipline`, `pyalgotrade`, `pyalgotrade-cn`, `rqalpha`, `pyktrader`, `Lean`, `QUANTAXIS`, `StarQuant` |
| Mixed (vectorized + event) | `quantdigger`, `Hikyuu` |

Sources: [README.md:76-87]()

---

# Page: Trading APIs

# Trading APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the trading API resources listed under the **交易API** section of `README.md`. These APIs represent the final link in the quantitative workflow: once a strategy has been validated through backtesting, a trading API provides the programmatic interface to submit orders to a broker or exchange. For information on backtesting frameworks that precede this step, see [Backtesting Frameworks](#1.5). For the quantitative platforms that bundle APIs with their environments, see [Quantitative Trading Platforms](#1.3).

---

## Role in the Quant Workflow

Trading APIs occupy the execution layer. They translate strategy signals into orders and relay market data back to the system in real time.

**Diagram: Trading API Position in the Quant Stack**

```mermaid
flowchart LR
    ST["Strategy\n(signal generation)"]
    BT["Backtesting\n(zipline, rqalpha, QUANTAXIS)"]
    API_LAYER["Trading API Layer\n(CTP, vnpy, easytrader, IB API)"]
    BROKER["Broker / Exchange\n(futures, equities, digital assets)"]
    MKTDATA["Market Data Feed\n(real-time tick/bar)"]

    ST -->|"validated by"| BT
    BT -->|"promoted to live via"| API_LAYER
    API_LAYER -->|"order submission"| BROKER
    BROKER -->|"execution reports"| API_LAYER
    MKTDATA -->|"real-time feed"| API_LAYER
    API_LAYER -->|"position & P&L"| ST
```

Sources: [README.md:88-98]()

---

## API Inventory

All nine entries in the 交易API section of `README.md` are listed below, with key attributes for quick comparison.

| API / Tool | Type | Market | Language | License |
|---|---|---|---|---|
| CTP API (上期技术) | Low-level exchange protocol | CN Futures | C/C++ (with wrappers) | Proprietary |
| 飞马 (Feima) | Low-level exchange protocol | CN Futures | C/C++ | Proprietary |
| 飞创 (DFITC) | Low-level exchange protocol | CN Futures | C/C++ | Proprietary |
| `vnpy` | Open-source unified wrapper | CN + International | Python | Open source |
| `XAPI2` | Unified wrapper | CN | C++ / Python | Open source |
| `easytrader` | Broker automation | CN Equities | Python | Open source |
| 策略易 / `StrategyEase-Python-SDK` | HTTP RESTful bridge | CN Equities | Python | Open source |
| IB API (Interactive Brokers) | International broker API | International | Python / Java / C++ | Proprietary |
| `futuquant` | HK/US broker API | HK + US | Python | Open source |

Sources: [README.md:88-98]()

---

## API Categories

The listed APIs fall into three architectural categories.

**Diagram: API Category Architecture and Code Identifiers**

```mermaid
graph TD
    subgraph "Low-Level Exchange Protocols (CN Futures)"
        CTP["CTP API\n(上期技术 / SFIT)\nC++ native interface"]
        FEIMA["飞马 Feima\n(上金所 / CFFEX-related)\nC++ native interface"]
        DFITC["飞创 DFITC\n大连飞创\nC++ native interface"]
    end

    subgraph "Unified Wrappers / Frameworks"
        VNPY["vnpy\ngithub: vnpy/vnpy\nPython, wraps CTP + IB + others"]
        XAPI2["XAPI2\ngithub: QuantBox/XAPI2\nUnified C++ interface v2"]
    end

    subgraph "Broker Automation (CN Equities)"
        EASYTRADER["easytrader\ngithub: shidenggui/easytrader\nHTTP scraping of broker clients"]
        STRATEGYEASE["StrategyEase\n策略易 + SDK\ngithub: sinall/StrategyEase-Python-SDK\nRESTful HTTP"]
    end

    subgraph "International Broker APIs"
        IBAPI["IB API\nInteractive Brokers\nPython / Java / C++"]
        FUTUQUANT["futuquant\ngithub: FutunnOpen/futuquant\nFutu / 富途 (HK + US)"]
    end

    CTP -->|"wrapped by"| VNPY
    FEIMA -->|"wrapped by"| VNPY
    IBAPI -->|"wrapped by"| VNPY
    CTP -->|"wrapped by"| XAPI2
```

Sources: [README.md:88-98]()

---

## Low-Level Exchange APIs (CN Futures)

These are C++-native protocols provided directly by exchange technology subsidiaries. They are the lowest-level interfaces and require the most integration work, but they offer minimal latency.

### CTP API

- **Provider:** 上海期货信息技术有限公司 (SFIT), the technology arm of the Shanghai Futures Exchange group.
- **Coverage:** Domestic futures and options markets on SHFE, DCE, ZCE, and CFFEX.
- **Interface:** Callback-based C++ SDK. Commonly used via Python bindings in frameworks like `vnpy`.
- **Note:** This is the de facto standard API for algorithmic futures trading in China. Most domestic quant frameworks either wrap it directly or expose it as a gateway option.

### 飞马 (Feima)

- **Provider:** 上海金融期货信息技术有限公司 (CFFEXIT).
- **Coverage:** Primarily financial futures (e.g., index futures, treasury futures on CFFEX).
- **Interface:** C/C++ native.

### 飞创 (DFITC)

- **Provider:** 大连飞创信息技术有限公司.
- **Coverage:** Commodity futures, primarily Dalian Commodity Exchange (DCE) connectivity.
- **Interface:** C/C++ native.

Sources: [README.md:89-91]()

---

## Unified Wrappers and Frameworks

### `vnpy`

- **Repository:** `vnpy/vnpy`
- **Language:** Python
- **Role:** An open-source trading platform development framework that abstracts multiple underlying protocols (CTP, Feima, IB, and many others) behind a unified Python interface. It provides an event engine, strategy template, and GUI, making it the most commonly referenced tool in this category.
- **Typical usage:** A strategy developer writes against the `vnpy` API; the underlying gateway handles protocol specifics.

### `XAPI2`

- **Repository:** `QuantBox/XAPI2`
- **Version:** Unified market data and trading interface, version 2.
- **Language:** C++ core with Python bindings.
- **Role:** Provides a normalized interface across multiple domestic exchange protocols. Useful when direct C++ integration is required but protocol normalization is still desired.

Sources: [README.md:92-93]()

---

## Broker Automation APIs (CN Equities)

These tools operate at the brokerage client layer rather than the exchange protocol layer. They automate order submission through broker-provided desktop clients or web interfaces.

### `easytrader`

- **Repository:** `shidenggui/easytrader`
- **Language:** Python
- **Supported brokers:** 华泰 (Huatai), 佣金宝 (Yongjinbao), 银河 (Yinhe), 广发 (Guangfa), 雪球 (Xueqiu fund accounts).
- **Mechanism:** Automates the broker's own trading client through screen scraping or client API simulation rather than a direct exchange protocol. Suitable for retail-scale equity strategies where direct market access is not required.
- **Use case:** Connecting an online quant platform strategy (e.g., JoinQuant, Ricequant) to a real brokerage account for live execution.

### 策略易 / `StrategyEase-Python-SDK`

- **Repository:** `sinall/StrategyEase-Python-SDK`
- **Protocol:** HTTP RESTful API.
- **Role:** Acts as a management layer for trading clients. Exposes a REST interface that online quant platforms can call to trigger orders, providing a standardized automation bridge between strategy platforms and brokerage clients.
- **Use case:** Automating execution of strategies deployed on major online platforms (JoinQuant, Uqer, Ricequant) without manual intervention.

Sources: [README.md:94-95]()

---

## International Broker APIs

### IB API (Interactive Brokers)

- **Provider:** Interactive Brokers (盈透证券).
- **Languages:** Python, Java, C++, C#.
- **Markets:** Global equities, options, futures, forex, bonds.
- **Interface:** Socket-based TWS API or IBGateway. The Python client library (`ibapi`) communicates asynchronously with the IB TWS desktop application or headless gateway.
- **Use case:** The primary choice for quant practitioners needing access to international markets (US, EU, HK) from a single account. Also supported as a gateway in `vnpy`.

### `futuquant`

- **Repository:** `FutunnOpen/futuquant`
- **Provider:** 富途证券 (Futu Securities).
- **Language:** Python.
- **Markets:** Hong Kong (HKEX) and US equities, with limited futures.
- **Interface:** Wraps the Futu OpenAPI via a local OpenD daemon process.
- **Use case:** Suitable for strategies targeting HK-listed or US-listed securities from a Chinese practitioner context, with lower barrier to entry than IB.

Sources: [README.md:96-98]()

---

## Integration Patterns

The diagram below shows how the code-level components relate to each other in a typical live trading deployment using open-source tools from this list.

**Diagram: vnpy Gateway Integration Pattern**

```mermaid
flowchart TD
    STRATEGY["Strategy Logic\n(vnpy CtaStrategy subclass)"]
    ENGINE["vnpy Event Engine\n(EventEngine)"]
    GATEWAY_CTP["CTP Gateway\n(CtpGateway)\nwraps CTP API"]
    GATEWAY_IB["IB Gateway\n(IbGateway)\nwraps IB API"]
    EASYTRADER_MOD["easytrader\n(HuaTaiTrader, etc.)"]
    XAPI2_MOD["XAPI2\n(QuantBox/XAPI2)"]

    STRATEGY -->|"send_order()"| ENGINE
    ENGINE -->|"dispatch via gateway"| GATEWAY_CTP
    ENGINE -->|"dispatch via gateway"| GATEWAY_IB
    GATEWAY_CTP -->|"C++ callback"| CTP_PROTO["CTP Protocol\n(SFIT native SDK)"]
    GATEWAY_IB -->|"socket"| IB_TWS["IB TWS / IBGateway"]

    EASYTRADER_MOD -->|"HTTP / client automation"| BROKER_CLIENT["Broker Desktop Client\n(Huatai, Guangfa, etc.)"]
    XAPI2_MOD -->|"unified C++ interface"| CTP_PROTO
```

Sources: [README.md:88-98]()

---

## Choosing an API

| Scenario | Recommended Tool |
|---|---|
| Domestic futures, lowest latency, institutional use | CTP API (direct) or via `vnpy` CTP gateway |
| Domestic futures, Python-first development | `vnpy` (abstracts CTP/Feima) |
| CN equity execution from an online platform strategy | `easytrader` or `StrategyEase-Python-SDK` |
| International markets (US, EU, HK) | IB API, optionally via `vnpy` IB gateway |
| HK + US equities with simpler setup | `futuquant` (FutunnOpen) |
| Multi-protocol normalization in C++ | `XAPI2` (QuantBox) |

Sources: [README.md:88-98]()

---

# Page: Programming Resources

# Programming Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **编程 (Programming)** section of [README.md:100-172](), which covers language-specific learning resources, library ecosystems, programming forums, and online practice platforms. The goal of this section is to equip practitioners with the foundational skills needed to build data pipelines, strategies, and trading systems.

For the platforms that use these languages in a hosted environment, see [Quantitative Trading Platforms](#1.3). For backtesting engines implemented in these languages, see [Backtesting Frameworks](#1.5). For trading APIs accessed via these languages, see [Trading APIs](#1.6).

---

## Languages Covered

The programming section covers four languages. Each language has dedicated sub-sections for installation, tutorials, and libraries.

| Language | Primary Role in Quant Workflow | Sub-page |
|----------|-------------------------------|-----------|
| Python   | Data analysis, strategy prototyping, backtesting, API access | [1.7.1](#1.7.1) |
| R        | Statistical modeling, econometrics, finance research | [1.7.2](#1.7.2) |
| C++      | Low-latency execution, derivatives pricing, high-frequency systems | [1.7.3](#1.7.3) |
| Julia    | Quantitative economics, numerical computing | [1.7.4](#1.7.4) |

Sources: [README.md:14-18]()

---

## Resource Structure

Each language section is divided into three resource types: installation guides, tutorials, and libraries. The following diagram maps this structure.

**Diagram: Programming Section Layout (README.md)**

```mermaid
graph TD
    PROG["编程\n(README.md lines 100-172)"]

    PROG --> PY["Python\n(lines 102-125)"]
    PROG --> R["R\n(lines 127-140)"]
    PROG --> CPP["C++\n(lines 142-154)"]
    PROG --> JL["Julia\n(lines 156-162)"]
    PROG --> FORUM["编程论坛\n(lines 164-166)"]
    PROG --> TRAIN["编程能力在线训练\n(lines 168-171)"]

    PY --> PY_INST["安装\nAnaconda / Gohlke Windows Packages"]
    PY --> PY_TUT["教程\nCodecademy / Coursera / docs.python.org"]
    PY --> PY_LIB["库\npandas / ta-lib / pyfolio / StatsModels / ffn / arch / PyFlux / pyql / flint"]

    R --> R_INST["安装\nCRAN (Tsinghua mirror) / RStudio"]
    R --> R_TUT["教程\ndatacamp / Coursera / datacamp Computational Finance"]
    R --> R_LIB["库\nCRAN Finance Task View / awesome-R"]

    CPP --> CPP_TUT["教程\nPKU xuetangx / Tsinghua xuetangx / cppreference.com"]
    CPP --> CPP_LIB["库\nQuantLib / libtrading / awesome-cpp / awesome-modern-cpp"]

    JL --> JL_TUT["教程\njulialang.org/learning / QuantEcon Julia PDF"]
    JL --> JL_LIB["库\nJuliaQuant (GitHub org)"]
```

Sources: [README.md:100-172]()

---

## Library Ecosystem by Finance Use Case

The following diagram maps specific library identifiers (as they appear in the repository) to their functional role in a quant workflow.

**Diagram: Finance Libraries Mapped to Code Identifiers**

```mermaid
flowchart LR
    subgraph "Python Libraries"
        PANDAS["pandas"]
        TALIB["ta-lib"]
        PYFOLIO["pyfolio"]
        STATSMODELS["StatsModels"]
        ARCH["arch"]
        FFN["ffn"]
        PYFLUX["PyFlux"]
        PYQL["pyql"]
        FLINT["twosigma/flint"]
        AWEPY["awesome-python"]
    end

    subgraph "C++ Libraries"
        QUANTLIB["QuantLib"]
        LIBTRADING["libtrading"]
        AWECPP["awesome-cpp"]
        AWEMODERN["awesome-modern-cpp"]
    end

    subgraph "R Libraries"
        CRANTASK["CRAN Task View: Empirical Finance"]
        AWER["qinwf/awesome-R"]
    end

    subgraph "Julia Libraries"
        JULIAQUANT["JuliaQuant (GitHub org)"]
    end

    subgraph "Finance Use Cases"
        DA["Data Analysis\n& Manipulation"]
        TA["Technical\nIndicators"]
        RISK["Portfolio Risk\n& Performance"]
        STAT["Statistical\nModeling"]
        TS["Time Series\nModeling"]
        DERIV["Derivatives\nPricing"]
        EXEC["Ultra Low-Latency\nExecution"]
        ECON["Quantitative\nEconomics"]
    end

    PANDAS --> DA
    TALIB --> TA
    PYFOLIO --> RISK
    FFN --> RISK
    STATSMODELS --> STAT
    ARCH --> TS
    PYFLUX --> TS
    FLINT --> TS
    PYQL --> DERIV
    QUANTLIB --> DERIV
    LIBTRADING --> EXEC
    JULIAQUANT --> ECON
    CRANTASK --> STAT
```

Sources: [README.md:115-162]()

---

## Python Resources Summary

Python is the most extensively documented language in the index.

| Resource Type | Name | Notes |
|---------------|------|-------|
| **Installation** | Anaconda | Recommended via Tsinghua University mirror |
| **Installation** | Christoph Gohlke Windows Packages | Pre-compiled binaries for Windows users |
| **Tutorial** | Python \| Codecademy | Interactive beginner course |
| **Tutorial** | 用 Python 玩转数据 (Coursera, NJU) | Chinese-language data science with Python |
| **Tutorial** | Introduction to Data Science in Python (Coursera, UMich) | English-language |
| **Tutorial** | Python 3 Official Documentation | Reference documentation |
| **Tutorial** | Python for Finance | Book (Douban link) |
| **Tutorial** | Algorithmic Thinking (Coursera) | Algorithm training in Python |
| **Library** | `pandas` | Core data manipulation |
| **Library** | `ta-lib` | Technical indicators (wraps TA-Lib C library) |
| **Library** | `pyfolio` | Portfolio and risk analytics (Quantopian) |
| **Library** | `StatsModels` | Statistical models |
| **Library** | `arch` | ARCH/GARCH time series models |
| **Library** | `ffn` | Performance evaluation |
| **Library** | `PyFlux` | Frequentist and Bayesian time series |
| **Library** | `pyql` | Cython wrappers for QuantLib |
| **Library** | `twosigma/flint` | Time series on Apache Spark |
| **Library** | `awesome-python` | Curated Python ecosystem index |

Sources: [README.md:102-125]()

---

## R Resources Summary

| Resource Type | Name | Notes |
|---------------|------|-------|
| **Installation** | CRAN (Tsinghua mirror) | Domestic Chinese download mirror |
| **Installation** | RStudio | Standard R IDE |
| **Tutorial** | Free Introduction to R (datacamp) | Online interactive course |
| **Tutorial** | R Programming (Coursera, Johns Hopkins) | English-language |
| **Tutorial** | Intro to Computational Finance with R (datacamp) | Applied finance focus |
| **Library** | CRAN Task View: Empirical Finance | Official CRAN curated list of finance packages |
| **Library** | `qinwf/awesome-R` | Community-curated R package index |

Sources: [README.md:127-140]()

---

## C++ Resources Summary

C++ resources in this index are oriented toward quantitative finance applications: derivatives pricing, low-latency connectivity, and systems programming.

| Resource Type | Name | Notes |
|---------------|------|-------|
| **Tutorial** | C++程序设计 (Peking University, xuetangx) | 郭炜 instructor |
| **Tutorial** | 基于Linux的C++ (Tsinghua, xuetangx) | 乔林 instructor |
| **Tutorial** | 面向对象程序设计C++ (Tsinghua, xuetangx) | 徐明星 instructor |
| **Tutorial** | C++ Design Patterns and Derivatives Pricing | Book (Douban link); directly finance-relevant |
| **Tutorial** | cppreference.com | Online language reference |
| **Library** | `QuantLib` | Open-source quantitative finance library |
| **Library** | `libtrading/libtrading` | Ultra low-latency trading connectivity (C and C++) |
| **Library** | `fffaraz/awesome-cpp` | Curated C/C++ library index |
| **Library** | `rigtorp/awesome-modern-cpp` | Modern C++ resource collection |

Sources: [README.md:142-154]()

---

## Julia Resources Summary

Julia resources focus on quantitative economics and are fewer in number, with the `JuliaQuant` GitHub organization noted as actively in development.

| Resource Type | Name | Notes |
|---------------|------|-------|
| **Tutorial** | Learning Julia (julialang.org/learning) | Official Julia learning resources |
| **Tutorial** | QUANTITATIVE ECONOMICS with Julia (QuantEcon) | Co-authored by Nobel laureate Thomas Sargent |
| **Library** | `JuliaQuant` (GitHub org) | Collection of Julia finance packages; many still in progress |

Sources: [README.md:156-162]()

---

## Programming Forums and Practice Platforms

Beyond language-specific resources, the index includes general programming forums and competitive coding platforms.

**Diagram: Community and Practice Resources**

```mermaid
graph LR
    subgraph "编程论坛 (Programming Forums)"
        SO["Stack Overflow\n(tag-based Q&A)"]
        SF["SegmentFault\n(Chinese, tag-based Q&A)"]
    end

    subgraph "编程能力在线训练 (Online Practice)"
        HR["HackerRank\n(C++, Java, Python, Ruby, SQL,\nAlgorithms, Data Structures,\nMath, AI, Linux Shell,\nDistributed Systems, Regex, Security)"]
        LC["LeetCode\n(C, C++, Java, Python, C#,\nJavaScript, Ruby, Bash, MySQL)"]
    end
```

- **Stack Overflow** and **SegmentFault** are recommended for language-specific questions using the corresponding language tag.
- **HackerRank** covers algorithms, data structures, math, AI, Linux Shell, distributed systems, regular expressions, and security — in addition to core languages.
- **LeetCode** covers online judge problems across C, C++, Java, Python, C#, JavaScript, Ruby, Bash, and MySQL.

For quant-specific community forums (JoinQuant, RiceQuant, StackExchange Quant), see [Community and Forums](#1.8).

Sources: [README.md:164-171]()

---

## Role of Programming Skills in the Quant Workflow

Programming resources in this section underpin nearly every other part of the repository. The diagram below shows how the four languages connect to downstream workflow components.

**Diagram: Language Usage Across the Quant Stack**

```mermaid
flowchart TD
    PY["Python"]
    R["R"]
    CPP["C++"]
    JL["Julia"]

    subgraph "Data Layer"
        DS["数据源\n(TuShare, AkShare, jqdatasdk)"]
        DB["数据库\n(Arctic / InfluxDB / TimescaleDB)"]
    end

    subgraph "Analysis Layer"
        BT["回测\n(Zipline, rqalpha, QUANTAXIS)"]
        ST["策略\n(strategy repositories)"]
    end

    subgraph "Execution Layer"
        API["交易API\n(vnpy, easytrader, CTP)"]
    end

    PY -->|"pandas, ta-lib, pyfolio, StatsModels"| DS
    PY -->|"Arctic (Python client)"| DB
    PY -->|"Zipline, rqalpha, QUANTAXIS"| BT
    PY -->|"easytrader, vnpy"| API

    R -->|"CRAN Finance packages"| ST
    R -->|"statistical research"| BT

    CPP -->|"QuantLib (pricing)"| ST
    CPP -->|"libtrading (connectivity)"| API
    CPP -->|"Hikyuu, StarQuant (C++ core)"| BT

    JL -->|"JuliaQuant"| ST
```

Sources: [README.md:100-172](), [README.md:76-87](), [README.md:88-98]()

---

# Page: Python

# Python

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the Python-specific resources listed under the **编程 → Python** section of `README.md` [README.md:102-126](). It covers installation tooling, learning tutorials, and quantitative finance libraries. For an overview of all four programming languages covered in the index (Python, R, C++, Julia), see [Programming Resources](#1.7). For Python-based backtesting frameworks such as Zipline, rqalpha, and pyalgotrade, see [Backtesting Frameworks](#1.5).

---

## Overview

Python is the dominant language across the resources in this index. It is the primary language of most listed trading platforms, backtesting engines, and data source SDKs. The Python section of `README.md` organizes resources into three categories: installation, tutorials, and libraries.

**Resource category diagram:**

```mermaid
graph TD
    PY["Python Resources\n(README.md #Python)"]

    PY --> INSTALL["Installation"]
    PY --> TUTS["Tutorials"]
    PY --> LIBS["Libraries"]

    INSTALL --> ANACONDA["Anaconda\n(recommended distribution)"]
    INSTALL --> GOHLKE["Christoph Gohlke\nWindows precompiled packages"]

    TUTS --> CODECADEMY["Codecademy\nPython interactive course"]
    TUTS --> NJU["Coursera\n用Python玩转数据 (NJU)"]
    TUTS --> UMICH["Coursera\nIntro to Data Science (UMich)"]
    TUTS --> PYDOC["Python 3.5.2 Official Docs"]
    TUTS --> PFF["Python for Finance (book)"]
    TUTS --> ALGTHINK["Algorithmic Thinking (Coursera)"]

    LIBS --> PANDAS["pandas"]
    LIBS --> TALIB["ta-lib"]
    LIBS --> PYFOLIO["pyfolio"]
    LIBS --> STATSMODELS["StatsModels"]
    LIBS --> FFN["ffn"]
    LIBS --> PYQL["pyql"]
    LIBS --> ARCH["arch"]
    LIBS --> PYFLUX["PyFlux"]
    LIBS --> FLINT["flint (Spark)"]
    LIBS --> AWESOMEPY["awesome-python"]
```

Sources: [README.md:102-126]()

---

## Installation

[README.md:103-105]()

| Tool | Description | Notes |
|---|---|---|
| **Anaconda** | Full Python distribution for data science | Recommended entry point; Tsinghua University mirror available for faster downloads in China |
| **Christoph Gohlke's Windows packages** | Precompiled `.whl` binaries for many Python libraries | Useful for Windows users who encounter build failures with `pip install` on packages with native C/Fortran dependencies (e.g., `ta-lib`, `arch`) |

Anaconda bundles `conda`, `pip`, Jupyter notebooks, and many scientific packages (`numpy`, `scipy`, `pandas`) out of the box, making it the practical starting point for quantitative development on all platforms.

Sources: [README.md:103-105]()

---

## Tutorials

[README.md:107-113]()

| Resource | Provider | Focus |
|---|---|---|
| Python \| Codecademy | Codecademy | General Python, interactive browser-based exercises |
| 用 Python 玩转数据 | Nanjing University / Coursera | Data analysis with Python, Chinese-language |
| Introduction to Data Science in Python | University of Michigan / Coursera | `pandas`, data wrangling, statistics |
| Python 3.5.2 Official Documentation | python.org | Language reference and standard library |
| *Python for Finance* | Douban book link | Finance-specific Python: pricing, time series, portfolio analysis |
| Algorithmic Thinking | Rice University / Coursera | Algorithm design in Python |

Sources: [README.md:107-113]()

---

## Libraries

[README.md:115-125]()

The libraries listed span four functional areas: data manipulation, technical analysis, statistical modeling, and portfolio/risk analytics.

**Library functional map:**

```mermaid
flowchart LR
    RAW["Raw Market Data\n(TuShare, AkShare, etc.)"]
    PANDAS["pandas\npandas.DataFrame\npandas.Series"]
    TA["ta-lib\n(mrjbq7/ta-lib wrapper)"]
    STATS["StatsModels\nOLS, ARIMA, VAR"]
    ARCH["arch\nGARCH, EGARCH\narch.univariate"]
    PYFLUX["PyFlux\nBayesian time series\npyflux.GAS"]
    FLINT["flint\nTimeSeriesRDD\n(Apache Spark)"]
    PYQL["pyql\nCython QuantLib wrappers\npyql.termstructures"]
    FFN["ffn\nffn.GroupStats\nffn.calc_stats"]
    PYFOLIO["pyfolio\npyfolio.create_full_tear_sheet\nrisk attribution"]
    AWESOMEPY["awesome-python\ncurated index"]

    RAW -->|"load into"| PANDAS
    PANDAS -->|"feed price series to"| TA
    PANDAS -->|"feed time series to"| STATS
    PANDAS -->|"feed returns to"| ARCH
    PANDAS -->|"feed returns to"| PYFLUX
    PANDAS -->|"distribute via Spark"| FLINT
    PANDAS -->|"feed curves to"| PYQL
    PANDAS -->|"feed returns to"| FFN
    PANDAS -->|"feed portfolio returns to"| PYFOLIO
    AWESOMEPY -.->|"broader index"| PANDAS
```

Sources: [README.md:115-125]()

### Library Reference Table

| Library | PyPI / GitHub handle | Primary use | Category |
|---|---|---|---|
| `awesome-python` | `vinta/awesome-python` | Curated index of Python libraries | Meta-index |
| `pandas` | `pandas-dev/pandas` | DataFrames, time series indexing, data I/O | Data manipulation |
| `pyql` | `enthought/pyql` | Cython wrappers around QuantLib | Derivatives pricing |
| `ffn` | `pmorissette/ffn` | Performance metrics (`calc_stats`, `GroupStats`) | Performance analytics |
| `ta-lib` | `mrjbq7/ta-lib` | 150+ technical indicators (SMA, RSI, MACD, Bollinger) | Technical analysis |
| `StatsModels` | `statsmodels/statsmodels` | OLS, ARIMA, VAR, logit regression | Statistical modeling |
| `arch` | `bashtage/arch` | GARCH, EGARCH, block bootstrap for volatility | Time series / volatility |
| `pyfolio` | `quantopian/pyfolio` | Tear sheets, drawdown, factor exposure, risk | Portfolio risk analytics |
| `flint` | `twosigma/flint` | `TimeSeriesRDD` on Apache Spark | Distributed time series |
| `PyFlux` | `RJT1990/pyflux` | Frequentist and Bayesian state-space models | Time series modeling |

Sources: [README.md:116-125]()

### Library Details

**`pandas`**
The foundational data layer. Nearly every other library in this list accepts or returns `pandas.DataFrame` or `pandas.Series` objects. Used for loading raw OHLCV data, resampling, merging, and computing rolling statistics.

**`ta-lib`** (`mrjbq7/ta-lib`)
Python wrapper around the C library TA-Lib. Provides vectorized implementations of standard technical indicators operating on `numpy` arrays. Requires the native TA-Lib C library to be installed separately; the Gohlke precompiled packages are the recommended install path on Windows.

**`pyfolio`** (`quantopian/pyfolio`)
Produces standardized performance tear sheets from a returns series and optionally a positions and transactions log. Its `create_full_tear_sheet` function integrates with Zipline output directly. See [Backtesting Frameworks](#1.5) for Zipline context.

**`StatsModels`**
General statistical modeling library. Includes OLS regression, ARIMA, VAR models, and hypothesis tests. The primary tool for factor regression and econometric analysis within a Python workflow.

**`arch`** (`bashtage/arch`)
Dedicated volatility modeling library. Implements ARCH, GARCH, EGARCH, and related models via `arch.univariate`. Also includes tools for block bootstrap resampling of financial returns.

**`ffn`** (`pmorissette/ffn`)
Performance evaluation focused on portfolio statistics. Key entry points are `ffn.calc_stats()` and `ffn.GroupStats`, which compute Sharpe ratio, max drawdown, CAGR, and Calmar ratio from a returns series.

**`pyql`** (`enthought/pyql`)
Cython bindings for QuantLib, enabling derivatives pricing, yield curve construction, and instrument valuation within Python without writing C++. See [C++](#1.7.3) for the underlying QuantLib library.

**`PyFlux`** (`RJT1990/pyflux`)
State-space time series models with both frequentist and Bayesian (MCMC) inference. Entry points include `pyflux.GAS` and `pyflux.ARIMA`. Complements `arch` for returns modeling.

**`flint`** (`twosigma/flint`)
Extends Apache Spark with a `TimeSeriesRDD` abstraction, enabling distributed time series joins, window aggregations, and factor analysis at scale. Suitable for tick-level or cross-asset analysis that exceeds single-machine memory.

Sources: [README.md:116-125]()

---

## Role of Python in the Broader Quant Workflow

```mermaid
flowchart TD
    DS["Data Sources\n(TuShare, AkShare, jqdatasdk)"]
    PANDAS["pandas\ndata cleaning & alignment"]
    ANALYSIS["Analysis Layer\nStatsModels, arch, PyFlux, pyql"]
    TA_LAYER["Signal Generation\nta-lib"]
    BT["Backtesting\nZipline, rqalpha, pyalgotrade\n(Python-native)"]
    RISK["Risk & Performance\npyfolio, ffn"]
    LIVE["Live Trading\nvnpy, easytrader\n(Python-based)"]
    SPARK["Distributed Processing\nflint on Apache Spark"]

    DS -->|"SDK returns DataFrames"| PANDAS
    PANDAS --> TA_LAYER
    PANDAS --> ANALYSIS
    PANDAS --> SPARK
    TA_LAYER --> BT
    ANALYSIS --> BT
    BT --> RISK
    RISK -->|"approve strategy"| LIVE
```

Python is the primary language for every stage of the workflow represented in this index: data retrieval SDKs (`jqdatasdk`, `akshare`, `pytdx`) return `pandas` DataFrames; backtesting engines (`zipline`, `rqalpha`) are Python-native; trading execution frameworks (`vnpy`, `easytrader`) expose Python APIs.

Sources: [README.md:77-98](), [README.md:102-126]()

---

# Page: R

# R

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the R-language resources listed in the **编程 (Programming)** section of `README.md`. It covers installation sources, learning tutorials, and relevant package collections for R-based quantitative finance work.

For an overview of all four programming languages covered in this section (Python, R, C++, Julia), see [1.7](#1.7). For Python-specific resources, see [1.7.1](#1.7.1). For C++ resources, see [1.7.3](#1.7.3).

---

## Overview

The R resources in `README.md` are organized into three sub-sections under the `### R` heading: installation, tutorials, and libraries. R is primarily referenced in the index as a language for statistical analysis and computational finance, and is one of the supported languages in at least one trading platform listed in the index (掘金量化 supports R alongside C/C++, C#, MATLAB, and Python).

**R resources at a glance:**

| Sub-section | Count | Coverage |
|---|---|---|
| Installation | 2 | CRAN mirror, RStudio IDE |
| Tutorials | 3 | Introductory R, R Programming (JHU), Computational Finance with R |
| Libraries | 2 | CRAN Task View: Empirical Finance, awesome-R |

Sources: [README.md:127-140]()

---

## Resource Map

**Diagram: R Resources as Listed in README.md**

```mermaid
graph TD
    R["R Section\n(README.md)"]

    R --> INST["Installation"]
    R --> TUTS["Tutorials"]
    R --> LIBS["Libraries"]

    INST --> CRAN["CRAN\n(Tsinghua Mirror)"]
    INST --> RSTUDIO["RStudio\n(IDE Download)"]

    TUTS --> DC["Free Introduction to R\n(datacamp)"]
    TUTS --> COURSERA["R Programming\n(Johns Hopkins / Coursera)"]
    TUTS --> COMPFIN["Intro to Computational Finance with R\n(datacamp open course)"]

    LIBS --> CRANTV["CRAN Task View: Empirical Finance"]
    LIBS --> AWESR["qinwf/awesome-R\n(curated R package list)"]
```

Sources: [README.md:127-140]()

---

## Installation

Two installation resources are listed:

| Resource | Description |
|---|---|
| **CRAN (Tsinghua Mirror)** | The primary R distribution downloaded via the Tsinghua University mirror at `mirrors.tuna.tsinghua.edu.cn/CRAN/`. Recommended for users in China to avoid slow international connections. |
| **RStudio** | The standard desktop IDE for R development. The index links to the download page at `rstudio.com/products/rstudio/download/`. |

Sources: [README.md:129-131]()

---

## Tutorials

Three learning resources are listed, ranging from general R introductions to finance-specific applications:

| Resource | Provider | Focus |
|---|---|---|
| Free Introduction to R Programming Online Course | DataCamp | General R language fundamentals |
| R Programming | Johns Hopkins University / Coursera | General R programming, data structures, functions |
| Intro to Computational Finance with R | DataCamp (open course) | Computational finance and financial econometrics using R |

The progression moves from language fundamentals (DataCamp intro, Coursera JHU) to domain-specific application (computational finance with R). The third resource — "Computational Finance and Financial Econometrics with R" — is the most directly relevant to quantitative finance practice.

Sources: [README.md:133-136]()

---

## Libraries

Two library references are listed. Neither is a specific R package; both are curated indexes of packages.

| Resource | What it indexes |
|---|---|
| **CRAN Task View: Empirical Finance** | The official CRAN task view at `cran.r-project.org/web/views/Finance.html`. Maintained by CRAN, it lists R packages organized by topic: portfolio optimization, option pricing, time series analysis, risk management, etc. This is the authoritative starting point for finding finance-specific R packages. |
| **qinwf/awesome-R** | A community-maintained GitHub list (`github.com/qinwf/awesome-R`) of curated R packages, frameworks, and software across all domains — not finance-specific, but broad in coverage. |

Sources: [README.md:138-140]()

---

## Relationship to the Broader Workflow

**Diagram: R's Role in the Quant Workflow (from README.md)**

```mermaid
flowchart LR
    CRAN_TV["CRAN Task View:\nEmpirical Finance"]
    AWESOME_R["qinwf/awesome-R"]
    R_PKGS["R Packages\n(selected by practitioner)"]

    CRAN_TV -->|"finance-specific\npackage discovery"| R_PKGS
    AWESOME_R -->|"general-purpose\npackage discovery"| R_PKGS

    DS["Data Sources\n(TuShare, Quandl, AkShare)"]
    ST["Strategy Development"]
    BT["Backtesting"]

    DS -->|"feeds data into"| R_PKGS
    R_PKGS -->|"used for"| ST
    R_PKGS -->|"used for"| BT

    MYQUANT["掘金量化\n(supports R as a language)"]
    ST -->|"deployed on"| MYQUANT
```

R interfaces with the broader index primarily through the 掘金量化 (MyQuant) platform, which is the only platform in the `README.md` trading platforms section that explicitly lists R as a supported language. The CRAN Empirical Finance Task View and `awesome-R` cover the package ecosystem a practitioner would draw on for data manipulation, time series modeling, and portfolio analytics.

Sources: [README.md:58](), [README.md:127-140]()

---

# Page: C++

# C++

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the C++ resources listed in the **编程 (Programming)** section of `README.md`. It covers online courses, reference texts, and both general-purpose and finance-specific C++ libraries curated for quantitative finance practitioners.

For context on how C++ fits into the broader programming resources section alongside Python, R, and Julia, see [Programming Resources](#1.7). For the trading APIs (such as CTP) that C++ is frequently used to interact with, see [Trading APIs](#1.6).

---

## Role of C++ in Quantitative Finance

C++ appears in the quant stack primarily in two roles: as the language of ultra-low-latency execution engines and trading APIs, and as the implementation language of foundational pricing libraries (most notably `QuantLib`). Several platforms listed in this index — including 掘金量化 and the `Hikyuu` and `StarQuant` backtesting frameworks — explicitly combine Python and C++.

**Diagram: C++ in the Quant Workflow**

```mermaid
flowchart LR
    DS["Data Sources"]
    BT["Backtesting\n(Hikyuu, StarQuant)"]
    PL["Pricing\n(QuantLib)"]
    API["Trading APIs\n(CTP, libtrading)"]
    PROG["C++ Skills\n(Tutorials + Libraries)"]

    PROG -->|"implements"| PL
    PROG -->|"interfaces with"| API
    PROG -->|"embedded in"| BT
    PL -->|"used during"| BT
    BT -->|"executes via"| API
    DS -->|"feeds"| BT
```

Sources: [README.md:14-18](), [README.md:83-86](), [README.md:142-154]()

---

## Tutorials

The index lists five C++ learning resources, ranging from beginner university courses to a finance-domain textbook.

**Diagram: C++ Tutorial Resources and Their Focus Areas**

```mermaid
graph TD
    TUTS["C++ Tutorials\n(README.md: 编程 > C++ > 教程)"]

    TUTS --> PKU["C++程序设计\n(Peking University, 郭炜)\nxuetangx.com"]
    TUTS --> THU1["基于Linux的C++\n(Tsinghua University, 乔林)\nxuetangx.com"]
    TUTS --> THU2["面向对象程序设计（C++）\n(Tsinghua University, 徐明星)\nxuetangx.com"]
    TUTS --> BOOK["C++ Design Patterns\nand Derivatives Pricing\ndouban.com"]
    TUTS --> REF["C++ reference\ncppreference.com"]

    PKU -->|"level"| BEG["Introductory"]
    THU1 -->|"level"| INT["Intermediate\n(Linux focus)"]
    THU2 -->|"level"| OOP["OOP / Intermediate"]
    BOOK -->|"level"| ADV["Advanced\n(Finance domain)"]
    REF -->|"type"| DOC["Language Reference"]
```

Sources: [README.md:143-148]()

| Resource | Provider | Focus | Notes |
|---|---|---|---|
| C++程序设计 | Peking University (郭炜), xuetangx.com | Introductory C++ | MOOC format |
| 基于Linux的C++ | Tsinghua University (乔林), xuetangx.com | C++ on Linux | MOOC format |
| 面向对象程序设计（C++） | Tsinghua University (徐明星), xuetangx.com | OOP with C++ | MOOC format |
| *C++ Design Patterns and Derivatives Pricing* | douban.com book | Design patterns applied to derivatives pricing | Finance-specific, directly relevant to `QuantLib`-style development |
| C++ reference | cppreference.com | Full language reference | Online reference documentation |

Sources: [README.md:143-148]()

---

## Libraries

The index divides C++ library resources into two categories: curated meta-lists for general C++ development, and finance-specific libraries.

**Diagram: C++ Libraries and Their Roles**

```mermaid
graph TD
    LIBS["C++ Libraries\n(README.md: 编程 > C++ > 库)"]

    LIBS --> META["Meta-Lists"]
    LIBS --> FIN["Finance Libraries"]

    META --> ACPP["awesome-cpp\n(fffaraz/awesome-cpp)\nGeneral C/C++ frameworks\nand libraries"]
    META --> AMCPP["awesome-modern-cpp\n(rigtorp/awesome-modern-cpp)\nModern C++ resources"]

    FIN --> QL["QuantLib\nquantlib.org\nPricing and risk analytics"]
    FIN --> LT["libtrading\n(libtrading/libtrading)\nUltra low-latency\ntrading connectivity"]

    QL -->|"Python bindings via"| PYQL["pyql\n(Python section)"]
    LT -->|"targets"| HFT["Low-latency / HFT use cases"]
```

Sources: [README.md:151-154](), [README.md:118]()

### General C++ Library Lists

| Repository | GitHub Path | Description |
|---|---|---|
| `awesome-cpp` | `fffaraz/awesome-cpp` | Curated index of C/C++ frameworks, libraries, and resources across all domains |
| `awesome-modern-cpp` | `rigtorp/awesome-modern-cpp` | Focused on modern C++ (C++11 and later) idioms, tools, and libraries |

These are starting points for finding C++ tooling that is not finance-specific — for example, serialization, networking, or concurrency libraries that trading systems commonly depend on.

Sources: [README.md:151-152]()

### Finance-Specific Libraries

| Library | Source | Description |
|---|---|---|
| `QuantLib` | `quantlib.org` | Open-source library for quantitative finance; covers pricing of derivatives, yield curve modeling, and risk metrics. Python bindings are available via `pyql` (see [Python](#1.7.1)). |
| `libtrading` | `libtrading/libtrading` | Ultra low-latency connectivity library for C and C++; targets trade execution and market data connectivity use cases |

Sources: [README.md:153-154](), [README.md:118]()

#### `QuantLib`

`QuantLib` is the most widely referenced open-source library for financial instrument pricing in C++. It is used for:

- Fixed income analytics and yield curve construction
- Derivatives pricing (options, swaps, bonds)
- Risk metrics and Monte Carlo simulation

Its Python wrapper, `pyql`, is listed separately in the Python libraries section ([Python](#1.7.1)) at [README.md:118]().

#### `libtrading`

`libtrading` targets the opposite end of the stack from `QuantLib`: instead of analytics, it provides low-latency protocol implementations for connecting to exchanges and brokers. It is relevant when building execution infrastructure in C++ that interacts with the trading APIs listed in [Trading APIs](#1.6).

Sources: [README.md:153-154]()

---

## Summary

| Category | Resource | Primary Use |
|---|---|---|
| Tutorial | C++程序设计 (PKU) | Beginner C++ |
| Tutorial | 基于Linux的C++ (THU) | C++ on Linux systems |
| Tutorial | 面向对象程序设计 (THU) | OOP fundamentals |
| Tutorial | *C++ Design Patterns and Derivatives Pricing* | Finance-domain C++ design |
| Reference | cppreference.com | Language specification reference |
| Library list | `awesome-cpp` | General C/C++ ecosystem |
| Library list | `awesome-modern-cpp` | Modern C++ idioms and tools |
| Finance library | `QuantLib` | Pricing and risk analytics |
| Finance library | `libtrading` | Low-latency trade connectivity |

Sources: [README.md:142-154]()

---

# Page: Julia

# Julia

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the Julia-language resources listed in the **编程 (Programming)** section of `README.md`. It covers two categories: learning materials for getting started with Julia, and a library organization for quantitative finance work in Julia.

For an overview of all four programming languages covered in this index (Python, R, C++, Julia), see [Programming Resources](#1.7). For Python-specific resources, see [Python](#1.7.1). For R-specific resources, see [R](#1.7.2). For C++-specific resources, see [C++](#1.7.3).

---

## Position in the Repository

**Diagram: Julia within the Programming Section**

```mermaid
graph TD
    PROG["编程\n(Programming)"]
    PY["Python"]
    R["R"]
    CPP["C++"]
    JL["Julia\n[README.md:156-162]"]

    PROG --> PY
    PROG --> R
    PROG --> CPP
    PROG --> JL

    JL --> JL_TUTS["教程\n(Tutorials)"]
    JL --> JL_LIBS["库\n(Libraries)"]

    JL_TUTS --> LearningJulia["Learning Julia\n(julialang.org/learning)"]
    JL_TUTS --> QuantEcon["QUANTITATIVE ECONOMICS with Julia\n(quant-econ.net PDF)"]
    JL_LIBS --> JuliaQuant["JuliaQuant\n(github.com/JuliaQuant)"]
```

Sources: [README.md:156-162]()

---

## Learning Resources

The Julia subsection lists two tutorial resources, both oriented toward practitioners who already have some quantitative background and want to apply Julia in economics or finance.

| Resource | Type | Source | Notes |
|---|---|---|---|
| Learning Julia | Official tutorial index | `julialang.org/learning` | Maintained by the Julia project; covers language fundamentals |
| QUANTITATIVE ECONOMICS with Julia | PDF textbook | `quant-econ.net` (QuantEcon) | Authored by Nobel laureate Thomas Sargent; covers macro and quantitative economics applications using Julia |

The `Learning Julia` resource at `julialang.org/learning` is the canonical starting point, aggregating official documentation, video lectures, and community-contributed tutorials.

The `QUANTITATIVE ECONOMICS with Julia` PDF (`jl-quant-econ.pdf`) is produced by the **QuantEcon** project and focuses on applying Julia to economic modeling: dynamic programming, equilibrium computation, and time series. It is explicitly paired with Julia (a companion Python version also exists on the same site).

Sources: [README.md:157-159]()

---

## Libraries

**Diagram: JuliaQuant Organization and Its Role in the Quant Workflow**

```mermaid
flowchart LR
    DS["Data Sources\n(TuShare, AkShare, Quandl)"]
    JuliaQuant["JuliaQuant\n(github.com/JuliaQuant)"]
    BT["Backtesting\n(Strategy Validation)"]
    ST["Strategies"]

    DS -->|"feeds data to"| JuliaQuant
    JuliaQuant -->|"provides\nfinance primitives for"| ST
    JuliaQuant -->|"supports"| BT
```

Sources: [README.md:161-162]()

| Library | Location | Status | Description |
|---|---|---|---|
| Quantitative Finance in Julia | `github.com/JuliaQuant` | Partially implemented | GitHub organization hosting multiple Julia packages for quantitative finance |

The `JuliaQuant` GitHub organization (`github.com/JuliaQuant`) is the single library resource listed. It is a collection of Julia packages—not a single monolithic library—covering areas such as:

- Financial mathematics primitives
- Market data structures
- Pricing models

The README explicitly notes: *"多数为正在实现中，感兴趣的可以参与"* — meaning most packages are **still under active development**, and the entry is listed as an invitation for contributors rather than a stable dependency.

Sources: [README.md:161-162]()

---

## Comparison: Julia vs. Other Languages in This Index

Because Julia is a less mature ecosystem in this index relative to Python or R, it is useful to compare what each language section offers:

| Dimension | Python | R | C++ | Julia |
|---|---|---|---|---|
| Install guide listed | Yes (Anaconda) | Yes (CRAN, RStudio) | No | No |
| Tutorial count | 6 | 3 | 5 | 2 |
| Library resources | 10+ | 2 | 4 | 1 (org) |
| Library maturity | Production-grade | Production-grade | Production-grade | Experimental / WIP |
| Primary use case | General quant workflow | Statistical analysis | Low-latency / pricing | Quantitative economics |

Sources: [README.md:100-163]()

---

## Practical Notes

- **Julia is not required** by any of the platforms or backtesting frameworks listed elsewhere in this index. All major platforms (JoinQuant, Ricequant, MyQuant, etc.) use Python, C++, or Java.
- The `JuliaQuant` organization is appropriate for practitioners already familiar with Julia who want to contribute to or experiment with finance tooling, rather than as a production dependency.
- The `QuantEcon` material (`quant-econ.net`) is the strongest entry point if your interest is in **economic modeling** (dynamic programming, equilibrium) rather than trading system development.

Sources: [README.md:53-86](), [README.md:156-162]()

---

# Page: Community and Forums

# Community and Forums

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the community and forum resources listed in `README.md` under two sections: **论坛** (Quant Forums) and the programming sub-sections **编程论坛** and **编程能力在线训练**. These are external community hubs for getting help, sharing strategies, and practicing skills — not tools or platforms for running backtests or live trades.

For the platforms that host these communities (JoinQuant, RiceQuant, 优矿, 掘金), see [Quantitative Trading Platforms](#1.3). For programming libraries and tutorials, see [Programming Resources](#1.7).

---

## Overview: Forum Resource Categories

The index organizes community resources into three groups within `README.md`:

**Diagram: Community Resource Map in README.md**

```mermaid
graph TD
  README["README.md"]

  README --> FORUM["论坛\n(Quant Forums)\n[README.md:173-179]"]
  README --> PROGFORUM["编程论坛\n(Programming Forums)\n[README.md:164-166]"]
  README --> PROGTRAIN["编程能力在线训练\n(Online Practice)\n[README.md:168-171]"]

  FORUM --> QSE["Quantitative Finance\nStackExchange"]
  FORUM --> JQ["JoinQuant社区\njoinquant.com/community"]
  FORUM --> UQ["优矿社区\nuqer.io/community/list"]
  FORUM --> RQ["RiceQuant量化社区\nricequant.com/community"]
  FORUM --> MQ["掘金量化社区\nforum.myquant.cn"]
  FORUM --> THU["清华大学学生经济金融论坛\nforum.thuquant.com"]

  PROGFORUM --> SO["Stack Overflow"]
  PROGFORUM --> SF["SegmentFault"]

  PROGTRAIN --> HR["HackerRank"]
  PROGTRAIN --> LC["LeetCode"]
```

Sources: [README.md:164-179]()

---

## Quant-Specific Forums (论坛)

These forums are focused on quantitative finance topics including strategy discussion, platform Q&A, and research sharing. They are listed at [README.md:173-179]().

| Forum | URL Identifier in README | Language | Description |
|---|---|---|---|
| Quantitative Finance StackExchange | `quant.stackexchange.com` | English | Part of the StackExchange network; covers derivatives, portfolio theory, risk, and algorithmic trading |
| JoinQuant社区 | `joinquant.com/community` | Chinese | Community for the JoinQuant Python-based quant platform |
| 优矿社区 | `uqer.io/community/list` | Chinese | Community for the 优矿 (Uqer) Python-based quant platform |
| RiceQuant量化社区 | `ricequant.com/community` | Chinese | Community for the RiceQuant platform (Python/Java) |
| 掘金量化社区 | `forum.myquant.cn` | Chinese | Community for the 掘金量化 platform (C/C++/Python/R/MATLAB) |
| 清华大学学生经济金融论坛 | `forum.thuquant.com` | Chinese | Hosted by the Tsinghua University student Quant Finance association |

### Platform-to-Community Relationship

Several platforms listed under 量化交易平台 have corresponding community forums. The diagram below maps each platform entry in `README.md` to its community counterpart.

**Diagram: Platform Entries and Their Community Forums**

```mermaid
graph LR
  subgraph "量化交易平台 [README.md:53-67]"
    JQP["JoinQuant聚宽量化交易平台\njoinquant.com"]
    UQP["优矿\nuqer.io"]
    RQP["Ricequant量化交易平台\nricequant.com"]
    MQP["掘金量化\nmyquant.cn"]
  end

  subgraph "论坛 [README.md:173-179]"
    JQF["JoinQuant社区\njoinquant.com/community"]
    UQF["优矿社区\nuqer.io/community/list"]
    RQF["RiceQuant量化社区\nricequant.com/community"]
    MQF["掘金量化社区\nforum.myquant.cn"]
  end

  JQP -->|"community at"| JQF
  UQP -->|"community at"| UQF
  RQP -->|"community at"| RQF
  MQP -->|"community at"| MQF
```

Sources: [README.md:55-58](), [README.md:175-178]()

---

## Programming Forums (编程论坛)

Listed as a subsection under **编程** (Programming) at [README.md:164-166](), these are general-purpose Q&A sites used for language-specific questions related to Python, R, C++, and Julia development.

| Forum | URL Identifier in README | Primary Audience | Usage Note |
|---|---|---|---|
| Stack Overflow | `stackoverflow.com` | English-speaking developers | Search by language tag (e.g., `python`, `r`, `c++`, `julia`) |
| SegmentFault | `segmentfault.com` | Chinese-speaking developers | Chinese-language equivalent of Stack Overflow; search by tag |

Both are referenced with the instruction to filter by "对应语言的tag" (the corresponding language tag), making them relevant to any of the four languages covered in the Programming section.

---

## Online Programming Practice (编程能力在线训练)

Listed at [README.md:168-171](), these platforms provide hands-on coding challenges. They are useful for practitioners building the algorithmic and data-engineering skills needed for quant development.

| Platform | URL Identifier in README | Supported Languages | Topics Covered |
|---|---|---|---|
| HackerRank | `hackerrank.com/domains` | C++, Java, Python, Ruby, SQL | Algorithms, data structures, math, AI, Linux shell, distributed systems, regex, security |
| LeetCode | `leetcode.com` | C, C++, Java, Python, C#, JavaScript, Ruby, Bash, MySQL | Online programming challenges |

**Diagram: Programming Community Resources Mapped to README.md Identifiers**

```mermaid
graph TD
  PROG["编程\nProgramming Section\n[README.md:100-171]"]

  PROG --> PY["Python\n[README.md:102-126]"]
  PROG --> R["R\n[README.md:127-141]"]
  PROG --> CPP["C++\n[README.md:142-154]"]
  PROG --> JL["Julia\n[README.md:156-162]"]
  PROG --> PFORUMS["编程论坛\n[README.md:164-166]"]
  PROG --> PTRAIN["编程能力在线训练\n[README.md:168-171]"]

  PFORUMS --> SO["stackoverflow.com\nStack Overflow"]
  PFORUMS --> SF["segmentfault.com\nSegmentFault"]

  PTRAIN --> HR["hackerrank.com/domains\nHackerRank"]
  PTRAIN --> LC["leetcode.com\nLeetCode"]

  PY -->|"Q&A via tag: python"| SO
  R -->|"Q&A via tag: r"| SO
  CPP -->|"Q&A via tag: c++"| SO
  JL -->|"Q&A via tag: julia"| SO
```

Sources: [README.md:100-171]()

---

## Summary

| Category | Section in README.md | Resources | Audience |
|---|---|---|---|
| Quant Forums (`论坛`) | [README.md:173-179]() | StackExchange Quant, JoinQuant, 优矿, RiceQuant, 掘金, THU Forum | Quant practitioners (Chinese/English) |
| Programming Forums (`编程论坛`) | [README.md:164-166]() | Stack Overflow, SegmentFault | Developers by language tag |
| Online Practice (`编程能力在线训练`) | [README.md:168-171]() | HackerRank, LeetCode | Developers building coding skills |

---

# Page: Books

# Books

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the recommended reading list under the **书籍 (Books)** section of `README.md`. The list covers nine titles spanning quantitative finance careers, trading strategies, statistical foundations, time series analysis, and derivatives theory. These books are aimed at practitioners who want foundational knowledge complementing the tools and platforms catalogued elsewhere in the index.

For academic papers rather than books, see [Academic Papers](#2). For programming tutorials and online courses, see [Programming Resources](#1.7).

---

## Overview

The books section is defined at [README.md:181-190]() and contains nine entries. The titles fall into four broad subject categories:

| Category | Books |
|---|---|
| Career / Background | *My Life as a Quant* |
| Trading Strategy | *Quantitative Trading*, *Volatility Trading*, *Following the Trend* |
| Statistical Foundations | *Statistical Inference*, *All of Nonparametric Statistics*, *The Elements of Statistical Learning* |
| Financial Instruments & Time Series | *Analysis of Financial Time Series*, *Options, Futures, and Other Derivatives* |

---

## Book Category Map

**Diagram: Books Organized by Subject Area**

```mermaid
graph TD
    BOOKS["书籍\nBooks"]

    BOOKS --> CAREER["Career & Context"]
    BOOKS --> STRATEGY["Trading Strategy"]
    BOOKS --> STATS["Statistical Foundations"]
    BOOKS --> INSTRUMENTS["Instruments & Time Series"]

    CAREER --> B1["My Life as a Quant\n(Emanuel Derman)"]

    STRATEGY --> B2["量化交易\nQuantitative Trading\n(Ernest P. Chan)"]
    STRATEGY --> B3["波动率交易\nVolatility Trading"]
    STRATEGY --> B4["Following the Trend\n(Andreas Clenow)"]

    STATS --> B5["Statistical Inference\n(Casella & Berger)"]
    STATS --> B6["All of Nonparametric Statistics\n(Larry Wasserman)"]
    STATS --> B7["The Elements of Statistical Learning\n(Hastie, Tibshirani, Friedman)"]

    INSTRUMENTS --> B8["Analysis of Financial Time Series\n(Ruey S. Tsay)"]
    INSTRUMENTS --> B9["Options, Futures, and Other Derivatives\n(John C. Hull)"]
```

Sources: [README.md:181-190]()

---

## Books to Repository Tools: Relevance Map

**Diagram: Book Topics Mapped to Code Entities in the Repository**

```mermaid
graph LR
    B2["量化交易\n(Chan)"] -->|"backtesting"| Zipline["Zipline"]
    B2 -->|"backtesting"| rqalpha["rqalpha"]
    B2 -->|"backtesting"| pyalgotrade["pyalgotrade"]

    B3["波动率交易"] -->|"derivatives pricing"| pyql["pyql"]
    B3 -->|"derivatives pricing"| QuantLib["QuantLib"]
    B9["Options, Futures, and\nOther Derivatives\n(Hull)"] -->|"pricing library"| pyql
    B9 -->|"pricing library"| QuantLib

    B4["Following the Trend\n(Clenow)"] -->|"trend signals"| talib["ta-lib"]
    B4 -->|"performance eval"| pyfolio["pyfolio"]
    B4 -->|"performance eval"| ffn["ffn"]

    B7["Elements of\nStatistical Learning\n(Hastie et al)"] -->|"modelling"| StatsModels["StatsModels"]
    B8["Analysis of Financial\nTime Series\n(Tsay)"] -->|"ARCH models"| arch["arch"]
    B8 -->|"time series"| PyFlux["PyFlux"]
    B8 -->|"time series"| StatsModels
    B8 -->|"tick storage"| arctic["arctic"]
```

Sources: [README.md:115-125](), [README.md:181-190]()

---

## Annotated Book List

### My Life as a Quant: Reflections on Physics and Finance
**Author:** Emanuel Derman

A memoir tracing Derman's career transition from high-energy particle physics to quantitative finance at Goldman Sachs. Provides historical and cultural context for the quant profession rather than technical instruction. Useful background for anyone entering the field from a hard-sciences background.

---

### 量化交易 (Quantitative Trading)
**Author:** Ernest P. Chan  
**Douban:** `book/25878150`

A practical, code-oriented guide to building algorithmic trading strategies. Chan covers strategy identification, backtesting methodology, risk management, and execution. Directly relevant to the backtesting frameworks listed in the index: `Zipline`, `rqalpha`, `pyalgotrade`, and `QUANTAXIS`.

---

### 量化投资与对冲基金丛书：波动率交易 (Volatility Trading)
**Douban:** `book/25711100`

Part of a Chinese-language series on quantitative investment and hedge funds. Covers volatility as a tradable asset class, including volatility surface construction and options-based volatility strategies. Complements the derivatives pricing tools `QuantLib` and `pyql` listed under C++ and Python libraries respectively.

---

### Following the Trend
**Author:** Andreas Clenow  
**Douban:** `book/19990593`

Describes systematic trend-following strategies applied primarily to futures markets. Covers the mechanics of managed futures, position sizing, and portfolio construction. Practically relevant to the `ta-lib` library for technical signal generation and `pyfolio` / `ffn` for performance evaluation.

---

### Statistical Inference
**Authors:** George Casella, Roger L. Berger  
**Douban:** `book/1464795`

A graduate-level textbook covering the mathematical foundations of statistical inference: probability theory, estimation, hypothesis testing, and regression. Listed as an introductory statistics reference (统计推断入门). Foundational prerequisite for using `StatsModels` and `arch` effectively.

---

### All of Nonparametric Statistics
**Author:** Larry Wasserman  
**Douban:** `book/4251603`

Covers nonparametric and distribution-free statistical methods including density estimation, nonparametric regression, and bootstrap methods (非参统计入门). Relevant when financial data does not conform to parametric distributional assumptions.

---

### The Elements of Statistical Learning
**Authors:** Trevor Hastie, Robert Tibshirani, Jerome Friedman  
**Douban:** `book/3294335`  
**Subtitle:** Data Mining, Inference, and Prediction

A comprehensive reference on statistical learning and machine learning: linear models, decision trees, boosting, neural networks, support vector machines, and model selection. Directly supports the machine learning strategies surveyed in [Academic Papers — Machine Learning in Finance](#2.1), and underpins the use of `StatsModels` and the `BigQuant` platform.

---

### Analysis of Financial Time Series
**Author:** Ruey S. Tsay  
**Douban:** `book/4719140`

A standard textbook on time series methods applied to financial data: ARMA models, ARCH/GARCH volatility models, cointegration, and high-frequency data analysis. The `arch` library (listed under Python at [README.md:122]()) implements ARCH/GARCH models directly corresponding to Tsay's treatment. `PyFlux` and `StatsModels` cover complementary time series capabilities.

---

### Options, Futures, and Other Derivatives
**Author:** John C. Hull  
**Douban:** `book/6127888`

The standard reference for derivative instruments (期权期货等衍生品). Covers options pricing (Black-Scholes and binomial models), futures mechanics, swaps, interest rate models, and risk management. The `QuantLib` C++ library and its Python wrapper `pyql` implement many of the models described in this text.

---

## Reading Path by Practitioner Role

| Role | Recommended Starting Points |
|---|---|
| New to quant finance (career context) | *My Life as a Quant* |
| Building systematic trading strategies | *Quantitative Trading* (Chan), *Following the Trend* |
| Working with derivatives / options | *Options, Futures, and Other Derivatives* (Hull) |
| Statistical modelling & ML | *Statistical Inference*, *Elements of Statistical Learning* |
| Time series & volatility | *Analysis of Financial Time Series*, *Volatility Trading* |
| Nonparametric methods | *All of Nonparametric Statistics* |

Sources: [README.md:181-190]()

---

# Page: Notable Information Sources

# Notable Information Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the **值得关注的信息源** (Notable Information Sources) section of `README.md`. It covers ongoing, subscription-style resources — academic preprint feeds, social media accounts, and messaging platform channels — that practitioners can follow for continuous updates on quantitative finance research and practice.

This section is distinct from static reference material. For books, see [Books](#1.9). For academic papers organized by topic, see [Academic Papers](#2). For community forums with discussion threads, see [Community and Forums](#1.8).

Sources: [README.md:197-208]()

---

## Overview

The sources listed under `值得关注的信息源` ([README.md:197-208]()) span three platform categories:

| Category | Platform | Count |
|---|---|---|
| Academic preprint feed | arXiv | 1 |
| Social finance network | Xueqiu (雪球) | 3 |
| Knowledge Q&A community | Zhihu (知乎) | 1 |
| Messaging platform channel | WeChat Official Accounts (微信公众号) | 5 |

**Information Source Categories and README Location**

```mermaid
graph TD
    README["README.md\n值得关注的信息源\n(lines 197-208)"]

    README --> ARXIV["arXiv q-fin\nAcademic Preprints"]
    README --> XUEQIU["Xueqiu 雪球\nSocial Finance Accounts"]
    README --> ZHIHU["Zhihu 知乎\nQuant Topic Index"]
    README --> WECHAT["WeChat 微信\nOfficial Accounts"]

    XUEQIU --> XQ1["雪球工程师1号\nxueqiu.com/engineer"]
    XUEQIU --> XQ2["Ricequant量化\nxueqiu.com/ricequant"]
    XUEQIU --> XQ3["量化哥-优矿Uqer\nxueqiu.com/4105947155"]

    WECHAT --> WX1["量化投资与机器学习"]
    WECHAT --> WX2["THU量协"]
    WECHAT --> WX3["优矿量化实验室"]
    WECHAT --> WX4["Ricequant"]
    WECHAT --> WX5["鲁明量化全视角"]
```

Sources: [README.md:197-208]()

---

## Academic Preprint Feed

### arXiv Quantitative Finance (`q-fin`)

Listed at [README.md:198](), the `q-fin` archive on arXiv is the primary academic preprint feed for quantitative finance research. It publishes working papers before formal journal peer review, making it the fastest channel for new research.

The `q-fin` archive is organized into sub-categories relevant to practitioners:

| arXiv Sub-Category | Scope |
|---|---|
| `q-fin.CP` | Computational Finance |
| `q-fin.PM` | Portfolio Management |
| `q-fin.PR` | Pricing of Securities |
| `q-fin.RM` | Risk Management |
| `q-fin.ST` | Statistical Finance |
| `q-fin.TR` | Trading and Market Microstructure |
| `q-fin.MF` | Mathematical Finance |

The `papers.md` file in this repository ([papers.md]()) collects a curated subset of arXiv papers. For the full organized index, see [Academic Papers](#2).

Sources: [README.md:198]()

---

## Xueqiu (雪球) Social Finance Accounts

Xueqiu (`xueqiu.com`) is a Chinese social network focused on investing and trading. Three platform-affiliated accounts are listed, each providing quant-specific content updates.

**Xueqiu Accounts Mapped to Their Parent Platforms in README.md**

```mermaid
graph LR
    QTP["量化交易平台\n(README.md lines 53-67)"]
    INFO["值得关注的信息源\n(README.md lines 197-208)"]

    QTP -->|"Ricequant platform"| RICE_PLAT["Ricequant\nricequant.com"]
    QTP -->|"Uqer platform"| UQER_PLAT["优矿 Uqer\nuqer.io"]

    INFO -->|"xueqiu.com/ricequant"| RICE_XQ["Ricequant量化\nXueqiu account"]
    INFO -->|"xueqiu.com/4105947155"| UQER_XQ["量化哥-优矿Uqer\nXueqiu account"]
    INFO -->|"xueqiu.com/engineer"| ENG_XQ["雪球工程师1号\nXueqiu account"]

    RICE_PLAT -.->|"same org"| RICE_XQ
    UQER_PLAT -.->|"same org"| UQER_XQ
```

Sources: [README.md:197-208](), [README.md:53-67]()

| Xueqiu Handle | Description | Parent Organization |
|---|---|---|
| `xueqiu.com/engineer` (雪球工程师1号) | Quant-related content from Xueqiu's own engineering team | Xueqiu platform itself |
| `xueqiu.com/ricequant` (Ricequant量化) | Updates from the Ricequant quantitative trading platform | Ricequant (米筐科技) |
| `xueqiu.com/4105947155` (量化哥-优矿Uqer) | Updates from the Uqer quantitative lab platform | Uqer / 通联数据 |

Ricequant and Uqer also appear as quantitative trading platforms under `量化交易平台` ([README.md:55-58]()), and Ricequant's backtesting engine `rqalpha` is listed under `回测` ([README.md:80]()). The Xueqiu accounts serve as social announcement channels for those same platforms.

Sources: [README.md:199-201]()

---

## Zhihu (知乎) Quant Topic Index

Listed at [README.md:202](), the Zhihu topic **宽客 (Quant)** (`zhihu.com/topic/19557481`) aggregates Q&A content, articles, and discussions tagged with the quant topic on Zhihu, China's largest knowledge-sharing platform. It is a passive discovery feed rather than an account to follow — users can subscribe to the topic to receive new content as it is posted.

Sources: [README.md:202]()

---

## WeChat Official Accounts (微信公众号)

Five WeChat Official Accounts are listed at [README.md:203-208](). WeChat Official Accounts publish articles pushed directly to subscribers and are a primary channel for Chinese quant research digests and platform news.

| Account Name | Affiliation / Focus |
|---|---|
| 量化投资与机器学习 | Machine learning applications in quant investing |
| THU量协 | Tsinghua University Quant Finance Association (清华大学量化投资协会) |
| 优矿量化实验室 | Uqer platform research and updates |
| Ricequant | Ricequant platform research and updates |
| 鲁明量化全视角 | Quantitative equity research from Guotai Junan Securities analyst 鲁明 |

> **Note:** WeChat Official Accounts are only accessible within the WeChat application and are not linkable via standard URLs. They are identified by their exact account names as listed in [README.md:203-208]().

THU量协 is notable as the Tsinghua University association behind this repository — `thuquant` in the GitHub URL is the same organization. The Tsinghua quant forum (`forum.thuquant.com`) is also listed under the `论坛` section ([README.md:179]()).

Sources: [README.md:203-208](), [README.md:179]()

---

## Source Relationships to the Broader Index

Several information sources listed here are the social/publishing arms of platforms documented elsewhere in the index.

**Cross-References Between Notable Info Sources and Other README.md Sections**

```mermaid
graph TD
    subgraph "README.md: 值得关注的信息源 (lines 197-208)"
        ARXIV_SRC["arXiv q-fin"]
        RICE_SRC["Ricequant量化 (Xueqiu)"]
        UQER_SRC["量化哥-优矿Uqer (Xueqiu)"]
        WX_RICE["Ricequant (WeChat)"]
        WX_UQER["优矿量化实验室 (WeChat)"]
        WX_THU["THU量协 (WeChat)"]
    end

    subgraph "README.md: 量化交易平台 (lines 53-67)"
        RICE_PLAT["Ricequant\nricequant.com"]
        UQER_PLAT["优矿 Uqer\nuqer.io"]
    end

    subgraph "README.md: 回测 (lines 76-87)"
        RQALPHA["ricequant/rqalpha"]
    end

    subgraph "papers.md"
        PAPERS_DOC["papers.md\nAcademic Paper Index"]
    end

    subgraph "README.md: 论坛 (lines 173-180)"
        RICE_FORUM["RiceQuant量化社区"]
        THU_FORUM["forum.thuquant.com"]
    end

    ARXIV_SRC -.->|"curated into"| PAPERS_DOC
    RICE_SRC -.->|"social channel for"| RICE_PLAT
    UQER_SRC -.->|"social channel for"| UQER_PLAT
    WX_RICE -.->|"publisher channel for"| RICE_PLAT
    WX_UQER -.->|"publisher channel for"| UQER_PLAT
    RICE_PLAT -.->|"community at"| RICE_FORUM
    WX_THU -.->|"same org as"| THU_FORUM
    RICE_PLAT -.->|"open-source engine"| RQALPHA
```

Sources: [README.md:53-208](), [README.md:76-87]()

---

# Page: Regulatory Bodies and Exchanges

# Regulatory Bodies and Exchanges

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the `政策` (Policy) section of [README.md:210-218](), which lists the primary Chinese securities regulatory bodies and the major domestic exchanges. These are the official institutions that govern trading activity and set rules that affect how quantitative strategies are operated and deployed in China.

This page covers institutional context only. For the trading software interfaces (CTP, XAPI2, vnpy) that connect to these exchanges, see [Trading APIs](#1.6). For quantitative platforms that are licensed to operate within this regulatory framework, see [Quantitative Trading Platforms](#1.3).

---

## Regulatory Bodies

Three regulatory and self-regulatory bodies are listed in the `政策` section.

| Chinese Name | Common Abbreviation | Role |
|---|---|---|
| 中国证券监督管理委员会 | CSRC | Top-level government regulator for securities markets |
| 中国证券业协会 | SAC | Industry self-regulatory organization; administers securities practitioner licensing exams |
| 中国证券投资基金业协会 | AMAC | Self-regulatory body for the fund industry; oversees fund manager registration and compliance education |

**CSRC** (China Securities Regulatory Commission) is the primary government authority. It supervises and administers securities issuance, trading, and settlement, and is responsible for drafting securities legislation.

**SAC** (Securities Association of China) is most relevant to practitioners seeking to formalize their credentials. The link in README.md points directly to the exam registration page (`ksbm`), making it a practical entry point for licensing.

**AMAC** (Asset Management Association of China) is relevant to fund managers and private equity quant funds. The listing notes that the site contains regulatory education resources and registration portals for practitioners in the fund industry.

Sources: [README.md:210-213]()

---

## Exchanges

Five exchanges are listed, spanning commodity futures and equities.

| Chinese Name | Common Abbreviation | Asset Class | Key Products |
|---|---|---|---|
| 上海期货交易所 | SHFE | Commodity Futures | Copper, aluminum, gold, silver, crude oil, rubber |
| 大连商品交易所 | DCE | Commodity Futures | Iron ore, soybeans, corn, polypropylene |
| 郑州商品交易所 | ZCE (CZCE) | Commodity Futures | Wheat, cotton, sugar, PTA, glass |
| 上海证券交易所 | SSE | Equities & Bonds | A-shares (Shanghai), ETFs, bonds, stock options |
| 深圳证券交易所 | SZSE | Equities & Bonds | A-shares (Shenzhen), SME board, ChiNext (创业板) |

### Commodity Exchanges (Futures)

SHFE, DCE, and ZCE are the three major commodity futures exchanges in mainland China. They are central to any futures quantitative strategy because:

- The **CTP API** (listed under `交易API` at [README.md:89]()) is the primary protocol for accessing these exchanges programmatically. CTP is provided by Shanghai Futures Information Technology Co. (上海期货信息技术有限公司), which is directly affiliated with SHFE.
- The **飞马** (Fengma) platform ([README.md:90]()) provides an alternative low-latency access protocol to these same futures markets.
- Most futures-capable backtesting frameworks (e.g., `rqalpha`, `QUANTAXIS`) are designed around the instrument conventions and data formats of these three exchanges.

### Securities Exchanges (Equities)

SSE and SZSE together form China's equity market. Key practical distinctions:

- **SSE** lists large-cap and state-owned enterprise shares, as well as the STAR Market (科创板) for tech companies. It is also the venue for stock options (on the 50ETF).
- **SZSE** lists the Main Board, SME Board, and the ChiNext board (创业板), which focuses on growth-stage companies. It is a common universe for A-share quantitative strategies.

Data sources like `TuShare`, `AkShare`, and `jqdatasdk` (see [Data Sources](#1.1)) pull price and fundamental data from both SSE and SZSE.

Sources: [README.md:214-218]()

---

## Structural Overview

**Diagram 1: 政策 Section Structure in README.md**

```mermaid
graph TD
    POL["README.md: 政策 (lines 210-218)"]

    POL --> REG["Regulatory Bodies"]
    POL --> EX["Exchanges"]

    REG --> CSRC["中国证券监督管理委员会 (CSRC)"]
    REG --> SAC["中国证券业协会 (SAC)"]
    REG --> AMAC["中国证券投资基金业协会 (AMAC)"]

    EX --> FUTURES["Commodity Futures Exchanges"]
    EX --> EQUITIES["Securities Exchanges"]

    FUTURES --> SHFE["上海期货交易所 (SHFE)"]
    FUTURES --> DCE["大连商品交易所 (DCE)"]
    FUTURES --> ZCE["郑州商品交易所 (ZCE/CZCE)"]

    EQUITIES --> SSE["上海证券交易所 (SSE)"]
    EQUITIES --> SZSE["深圳证券交易所 (SZSE)"]
```

Sources: [README.md:210-218]()

---

**Diagram 2: Exchange Access via Trading APIs (README.md 交易API section)**

This diagram maps the regulatory/exchange entities from `政策` to the specific API entries in `交易API` that provide programmatic access to them.

```mermaid
flowchart LR
    SHFE["SHFE\n上海期货交易所"]
    DCE["DCE\n大连商品交易所"]
    ZCE["ZCE\n郑州商品交易所"]
    SSE["SSE\n上海证券交易所"]
    SZSE["SZSE\n深圳证券交易所"]

    CTP["CTP API\n上海期货信息技术有限公司\nREADME.md line 89"]
    FEIMA["飞马 (Fengma)\n上海金融期货信息技术\nREADME.md line 90"]
    FEICHUANG["飞创 (Dfitc)\n大连飞创信息技术\nREADME.md line 91"]
    VNPY["vnpy\nREADME.md line 92"]
    XAPI2["QuantBox/XAPI2\nREADME.md line 93"]
    EASYTRADER["easytrader\nREADME.md line 94"]
    IB["IB API\nInteractive Brokers\nREADME.md line 96"]

    SHFE -->|"CTP protocol"| CTP
    DCE -->|"CTP protocol"| CTP
    ZCE -->|"CTP protocol"| CTP
    SHFE -->|"low-latency alt"| FEIMA
    DCE -->|"low-latency alt"| FEICHUANG

    CTP -->|"wrapped by"| VNPY
    CTP -->|"unified via"| XAPI2

    SSE -->|"broker-side automation"| EASYTRADER
    SZSE -->|"broker-side automation"| EASYTRADER

    SSE -.->|"international access"| IB
    SZSE -.->|"international access"| IB
```

Sources: [README.md:89-98](), [README.md:214-218]()

---

## Relevance to the Quant Workflow

Understanding which exchange governs which instruments is a prerequisite for:

1. **Data sourcing** — APIs like `TuShare` and `AkShare` use exchange-specific instrument codes (e.g., `rb` for SHFE rebar futures, `000001.SZ` for SZSE stocks).
2. **API selection** — CTP is the mandated protocol for SHFE, DCE, and ZCE futures; it is not used for equities.
3. **Regulatory compliance** — Strategies running on AMAC-registered funds are subject to position reporting and leverage constraints defined by CSRC rules.
4. **Backtesting conventions** — Trading hours, tick sizes, and margin rules differ per exchange and must be configured correctly in frameworks like `rqalpha` or `QUANTAXIS`.

For data interfaces that connect to these exchanges, see [Data Sources](#1.1). For backtesting frameworks that model exchange-specific constraints, see [Backtesting Frameworks](#1.5).

Sources: [README.md:210-218](), [README.md:89-98]()

---

# Page: Academic Papers

# Academic Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [papers.md](papers.md)

</details>



This page documents `papers.md`, the academic research collection within the awesome-quant repository. It covers the file's purpose, collaborative structure, top-level taxonomy, and contribution model. For detailed listings of individual papers within each category, see [Machine Learning in Finance](#2.1) and [Portfolio Management Research](#2.2).

---

## Purpose and Scope

`papers.md` [papers.md:1-4]() is a collaboratively maintained index of academic papers directly relevant to quantitative finance. Its stated goal is to collect recent research in the field, with an open invitation for community contributions via GitHub fork-and-PR.

The file is separate from the main `README.md` resource index. `README.md` [README.md:194-195]() links to `papers.md` under its `论文` (Papers) section, treating it as a standalone sub-document rather than embedding paper listings inline.

---

## File Structure

`papers.md` uses a two-level Markdown heading hierarchy to organize papers:

| Level | Markdown Syntax | Sections |
|---|---|---|
| Top category | `##` | `Machine Learning Related`, `Portfolio Management` |
| Sub-category | `###` | `Low Frequency Prediction`, `Reinforcement Learning`, `Natual Language Processing Related`, `High Frequency Trading` |

**Taxonomy diagram — `papers.md` section hierarchy:**

```mermaid
graph TD
    F["papers.md"]
    F --> ML["## Machine Learning Related"]
    F --> PM["## Portfolio Management"]

    ML --> INTRO["(survey paper, no sub-heading)"]
    ML --> LFP["### Low Frequency Prediction"]
    ML --> RL["### Reinforcement Learning"]
    ML --> NLP["### Natual Language Processing Related"]
    ML --> HFT["### High Frequency Trading"]

    LFP --> LFP1["8 papers"]
    RL --> RL1["4 papers"]
    NLP --> NLP1["5 papers"]
    HFT --> HFT1["7 papers"]
    PM --> PM1["2 papers"]
```

Sources: [papers.md:1-86]()

---

## Top-Level Categories

### Machine Learning Related

[papers.md:5-79]()

The `## Machine Learning Related` section is the primary body of `papers.md`. It opens with a single survey paper at the top level (not placed under any sub-heading), then divides into four sub-categories.

| Sub-category | Heading in File | Paper Count | Core Topics |
|---|---|---|---|
| Survey | (none, top-level) | 1 | Computational intelligence survey |
| Low Frequency Prediction | `### Low Frequency Prediction` | 8 | Stock forecasting, deep learning, SVR, boosting, RBM |
| Reinforcement Learning | `### Reinforcement Learning` | 4 | Automated trading agents, ANFIS, adaptive RL |
| NLP | `### Natual Language Processing Related` | 5 | Twitter, Google Trends, Wikipedia, event-driven prediction |
| High Frequency Trading | `### High Frequency Trading` | 7 | Trade execution, dark pools, LOB, microstructure |

**Paper technique distribution diagram:**

```mermaid
graph LR
    ML["## Machine Learning Related"]

    ML --> LFP["### Low Frequency Prediction"]
    ML --> RL["### Reinforcement Learning"]
    ML --> NLP["### Natual Language Processing Related"]
    ML --> HFT["### High Frequency Trading"]

    LFP --> RBM["Restricted Boltzmann Machine\n(Cai and Lin 2012)"]
    LFP --> ICA["ICA + SVR\n(Lu et al. 2009)"]
    LFP --> BOOST["Boosting\n(Creamer and Freund 2010)"]
    LFP --> DL1["Deep Learning\n(Batres-Estrada 2015)"]
    LFP --> FUZZY["Decision Tree + Neuro-Fuzzy\n(Nair et al. 2010)"]

    RL --> ARL["Adaptive RL\n(Dempster and Leemans 2006)"]
    RL --> ANFIS["ANFIS + RL\n(Tan et al. 2011)"]
    RL --> DDR["Deep Direct RL\n(Deng et al. 2016)"]

    NLP --> TWIT["Twitter Sentiment\n(Bollen et al. 2011)"]
    NLP --> GTREND["Google Trends\n(Preis et al. 2013)"]
    NLP --> WIKI["Wikipedia Patterns\n(Moat et al. 2013)"]
    NLP --> EVENT["Event-Driven DL\n(Ding et al. 2015)"]

    HFT --> EXEC["RL for Trade Execution\n(Nevmyvaka et al. 2006)"]
    HFT --> DARK["Dark Pool Problem\n(Ganchev et al. 2010)"]
    HFT --> LOB["Limit Order Books DL\n(Sirignano 2016)"]
    HFT --> JUMP["Jump and Volatility\n(Ait-Sahalia and Jacod 2012)"]
```

Sources: [papers.md:5-79]()

---

### Portfolio Management

[papers.md:80-85]()

The `## Portfolio Management` section contains two papers covering online portfolio optimization and deep learning approaches to portfolio construction.

| Paper | Year | Technique |
|---|---|---|
| Li and Hoi, "Online portfolio selection", *ACM Comput. Surv.* | 2014 | Online Portfolio Selection |
| Heaton, Polson, and Witte, "Deep Portfolio Theory" | 2016 | Deep Portfolio Theory |

Sources: [papers.md:80-85]()

---

## Paper Count Summary

| Section in `papers.md` | Papers |
|---|---|
| `## Machine Learning Related` (survey, top-level) | 1 |
| `### Low Frequency Prediction` | 8 |
| `### Reinforcement Learning` | 4 |
| `### Natual Language Processing Related` | 5 |
| `### High Frequency Trading` | 7 |
| `## Portfolio Management` | 2 |
| **Total** | **27** |

Sources: [papers.md:1-86]()

---

## Contribution Model

The file header at [papers.md:3]() states:

> "This is a joint effort on collecting latest papers related to quantitative finance. Please fork to add your wisdom!"

The contribution workflow follows the standard GitHub fork-and-pull-request model. Each entry in the file follows a consistent citation format: author(s), title, publication venue, year, and a `[(link)](url)` anchor for the source.

**Contribution workflow diagram:**

```mermaid
flowchart LR
    FORK["Fork\nthuquant/awesome-quant"]
    EDIT["Edit papers.md\n(add citation under correct ## or ### heading)"]
    PR["Open Pull Request"]
    MERGE["Merged into\npapers.md"]

    FORK --> EDIT --> PR --> MERGE
```

Sources: [papers.md:1-4](), [README.md:194-195]()

---

## Entry Format

Each paper entry in `papers.md` follows this pattern:

```
* Author(s). "Title." Journal/Conference, Year. [(link)](url)
```

Some entries omit quotation marks around the title and vary slightly in punctuation, but all entries include at minimum: author names, title text, publication year, and an external link.

Sources: [papers.md:7-84]()

---

## Relationship to README.md

`README.md` does not list any papers directly. Its `## 论文` section [README.md:194-195]() contains a single entry pointing to `papers.md` on GitHub. This design keeps the main index lean while allowing `papers.md` to grow independently as a collaborative document.

For detailed per-paper documentation of the Machine Learning section, see [Machine Learning in Finance](#2.1). For the Portfolio Management section, see [Portfolio Management Research](#2.2).

---

# Page: Machine Learning in Finance

# Machine Learning in Finance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [papers.md](papers.md)

</details>



This page documents the **Machine Learning Related** section of [papers.md:5-78](), which is part of the `papers.md` academic papers collection in the awesome-quant repository. It covers all four sub-categories of ML applied to finance: Low Frequency Prediction, Reinforcement Learning, Natural Language Processing, and High Frequency Trading, along with a general survey entry.

For coverage of the Portfolio Management papers section, see [Portfolio Management Research](#2.2). For the broader context of how `papers.md` fits into the repository, see [Academic Papers](#2).

---

## Overview

The ML section of `papers.md` collects peer-reviewed and preprint research applying machine learning techniques to financial markets. The papers span from 2006 to 2016, covering both theoretical frameworks and empirical applications across different market frequencies and data types.

**Taxonomy diagram of the Machine Learning section in `papers.md`:**

```mermaid
graph TD
    ML["papers.md: Machine Learning Related\n[lines 5-78]"]

    ML --> SURVEY["General Survey\n[line 7]"]
    ML --> LFP["Low Frequency Prediction\n[lines 9-33]"]
    ML --> RL["Reinforcement Learning\n[lines 35-43]"]
    ML --> NLP["Natural Language Processing\n[lines 46-60]"]
    ML --> HFT["High Frequency Trading\n[lines 62-78]"]

    LFP --> LFP1["Soft Computing Survey\nAtsalakis & Valavanis 2009"]
    LFP --> LFP2["RBM Feature Extraction\nCai & Lin 2012"]
    LFP --> LFP3["Decision Tree-Neuro-Fuzzy\nNair et al. 2010"]
    LFP --> LFP4["ICA + SVR\nLu et al. 2009"]
    LFP --> LFP5["Boosting & Expert Weighting\nCreamer & Freund 2010"]
    LFP --> LFP6["Deep Learning Time Series\nBatres-Estrada 2015"]
    LFP --> LFP7["Google Trends Volatility\nXiong et al. 2015"]
    LFP --> LFP8["ML Derivatives Trading\nSharang & Rao 2015"]

    RL --> RL1["Adaptive RL FX System\nDempster & Leemans 2006"]
    RL --> RL2["ANFIS + RL Stock Trading\nTan et al. 2011"]
    RL --> RL3["RL Agent Simulation\nRutkauskas & Ramanauskas 2009"]
    RL --> RL4["Deep Direct RL\nDeng et al. 2016"]

    NLP --> NLP1["Twitter Mood\nBollen et al. 2011"]
    NLP --> NLP2["Google Trends\nPreis et al. 2013"]
    NLP --> NLP3["Wikipedia Patterns\nMoat et al. 2013"]
    NLP --> NLP4["Event-Driven Deep Learning\nDing et al. 2015"]
    NLP --> NLP5["Financial Disclosures\nFehrer & Feuerriegel 2015"]

    HFT --> HFT1["RL Trade Execution\nNevmyvaka et al. 2006"]
    HFT --> HFT2["Dark Pool Problem\nGanchev et al. 2010"]
    HFT --> HFT3["ML for Microstructure\nKearns & Nevmyvaka 2013"]
    HFT --> HFT4["Deep Learning LOB\nSirignano 2016"]
    HFT --> HFT5["Sparse Coding HFT\nDeng et al. 2015"]
    HFT --> HFT6["Mean-Reverting LOB\nAhuja et al. 2016"]
    HFT --> HFT7["Jump & Volatility HFD\nAit-Sahalia & Jacod 2012"]
```

Sources: [papers.md:1-78]()

---

## General Survey

[papers.md:7]() lists one overarching survey entry for the entire ML section:

| Authors | Title | Venue | Year |
|---|---|---|---|
| Cavalcante, R.C. et al. | Computational Intelligence and Financial Markets: A Survey and Future Directions | *Expert Systems with Applications* 55, 194–211 | 2016 |

**Contribution:** A broad survey of computational intelligence methods applied to financial markets, providing a taxonomy of approaches and identifying open research directions. This is a useful entry point before reading the more focused papers below.

Sources: [papers.md:7]()

---

## Low Frequency Prediction

[papers.md:9-33]() covers papers that use ML to forecast stock prices, trends, or volatility at daily or lower frequencies.

**Technique-to-paper mapping diagram (Low Frequency Prediction):**

```mermaid
graph LR
    subgraph "Techniques"
        RBM["Restricted Boltzmann Machine\n(Deep Feature Extraction)"]
        SVM["Support Vector Regression\n(ICA + SVR)"]
        BOOST["Gradient Boosting\n(Expert Weighting)"]
        FUZZY["Neuro-Fuzzy + Decision Tree\n(Hybrid Classifier)"]
        DL["Deep Learning\n(Multivariate Time Series)"]
        SURVEY_T["Soft Computing Survey\n(Taxonomy)"]
        GTREND["Deep Learning +\nGoogle Domestic Trends"]
        MLDERIV["ML for Derivatives\n(Medium Frequency)"]
    end

    subgraph "papers.md entries [lines 9-33]"
        P1["Atsalakis & Valavanis 2009\n[line 11]"]
        P2["Cai & Lin 2012\n[line 14]"]
        P3["Nair et al. 2010\n[line 18]"]
        P4["Lu et al. 2009\n[line 22]"]
        P5["Creamer & Freund 2010\n[line 25]"]
        P6["Batres-Estrada 2015\n[line 28]"]
        P7["Xiong et al. 2015\n[line 30]"]
        P8["Sharang & Rao 2015\n[line 32]"]
    end

    SURVEY_T --> P1
    RBM --> P2
    FUZZY --> P3
    SVM --> P4
    BOOST --> P5
    DL --> P6
    GTREND --> P7
    MLDERIV --> P8
```

Sources: [papers.md:9-33]()

| Authors | Title | Venue | Year | Core Technique |
|---|---|---|---|---|
| Atsalakis, G.S. & Valavanis, K.P. | Surveying stock market forecasting techniques Part II: Soft computing methods | *Expert Systems with Applications* 36(3), 5932–5941 | 2009 | Survey of neural networks, fuzzy logic, neuro-fuzzy systems |
| Cai, X. & Lin, X. | Feature Extraction Using Restricted Boltzmann Machine for Stock Price Prediction | *IEEE CSAE 2012*, 80–83 | 2012 | Restricted Boltzmann Machine (RBM) as a feature extractor |
| Nair, B.B., Dharini, N.M. & Mohandas, V.P. | A stock market trend prediction system using a hybrid decision tree-neuro-fuzzy system | *ARTCom 2010*, 381–385 | 2010 | Decision tree combined with adaptive neuro-fuzzy inference system |
| Lu, C.J., Lee, T.S. & Chiu, C.C. | Financial time series forecasting using independent component analysis and support vector regression | *Decision Support Systems* 47(2), 115–125 | 2009 | ICA for feature extraction, SVR for regression |
| Creamer, G. & Freund, Y. | Automated trading with boosting and expert weighting | *Quantitative Finance* 10(4), 401–420 | 2010 | Boosting algorithm with expert weighting for trade signals |
| Batres-Estrada, B. | Deep learning for multivariate financial time series | (thesis) | 2015 | Stacked autoencoders / deep nets on multivariate price series |
| Xiong, R., Nicholas, E.P. & Shen, Y. | Deep Learning Stock Volatilities with Google Domestic Trends | *arXiv:1512.04916* | 2015 | LSTM + Google Trends as external signals for volatility forecasting |
| Sharang, A. & Rao, C. | Using machine learning for medium frequency derivative portfolio trading | *arXiv:1512.06228* | 2015 | ML applied to option/derivative portfolio at medium frequency |

Sources: [papers.md:9-33]()

---

## Reinforcement Learning

[papers.md:35-43]() collects papers that frame trading as a sequential decision problem solved by reinforcement learning agents.

| Authors | Title | Venue | Year | Core Technique |
|---|---|---|---|---|
| Dempster, M.A.H. & Leemans, V. | An automated FX trading system using adaptive reinforcement learning | *Expert Systems with Applications* 30(3), 543–552 | 2006 | Adaptive RL agent for foreign exchange trading |
| Tan, Z., Quek, C. & Cheng, P.Y.K. | Stock trading with cycles: A financial application of ANFIS and reinforcement learning | *Expert Systems with Applications* 38(5), 4741–4755 | 2011 | ANFIS (adaptive neuro-fuzzy) combined with RL reward signals |
| Rutkauskas, A.V. & Ramanauskas, T. | Building an artificial stock market populated by reinforcement‐learning agents | *Journal of Business Economics and Management* 10(4), 329–341 | 2009 | Multi-agent simulation; individual agents learn via RL |
| Deng, Y. et al. | Deep Direct Reinforcement Learning for Financial Signal Representation and Trading | (IEEE, 2016) | 2016 | Deep recurrent net trained end-to-end via direct RL policy gradient |

Sources: [papers.md:35-43]()

**RL agent workflow as described across these papers:**

```mermaid
flowchart LR
    MKTSTATE["Market State\n(prices, indicators, cycles)"]
    AGENT["RL Agent\n(ANFIS / Deep RNN / Policy Net)"]
    ACTION["Action\n(buy / sell / hold)"]
    REWARD["Reward Signal\n(P&L, Sharpe ratio)"]
    UPDATE["Policy Update\n(Q-learning / Direct RL gradient)"]

    MKTSTATE --> AGENT
    AGENT --> ACTION
    ACTION --> REWARD
    REWARD --> UPDATE
    UPDATE --> AGENT
```

Sources: [papers.md:35-43]()

---

## Natural Language Processing

[papers.md:46-60]() groups papers that derive trading signals from unstructured text and social media data.

> **Note:** The section heading in `papers.md` is spelled "Natual Language Processing Related" (a typo at [papers.md:46]()).

**NLP data source to technique mapping:**

```mermaid
graph TD
    subgraph "Data Sources [papers.md lines 46-60]"
        TW["Twitter\nBollen et al. 2011 [line 48]"]
        GT["Google Trends\nPreis et al. 2013 [line 51]"]
        WK["Wikipedia Page Views\nMoat et al. 2013 [line 54]"]
        NW["News Events\nDing et al. 2015 [line 57]"]
        FD["Financial Disclosures\nFehrer & Feuerriegel 2015 [line 59]"]
    end

    subgraph "Techniques"
        SENT["Sentiment Analysis\n(OpinionFinder, GPOMS)"]
        CORR["Correlation / Regression\n(Granger causality)"]
        WIKI_CORR["Behavioral Signal\n(Wikipedia browsing before moves)"]
        EVTDL["Event Extraction +\nDeep Learning (Knowledge Graph)"]
        DLDISCL["Deep Learning\n(Text classification of 8-K filings)"]
    end

    TW --> SENT
    GT --> CORR
    WK --> WIKI_CORR
    NW --> EVTDL
    FD --> DLDISCL
```

Sources: [papers.md:46-60]()

| Authors | Title | Venue | Year | Signal Source | Method |
|---|---|---|---|---|---|
| Bollen, J., Mao, H. & Zeng, X. | Twitter mood predicts the stock market | *Journal of Computational Science* 2(1), 1–8 | 2011 | Twitter public timeline | Sentiment scoring (OpinionFinder, GPOMS); Granger causality vs. DJIA |
| Preis, T. et al. | Quantifying trading behavior in financial markets using Google Trends | *Scientific Reports* 3, 1684 | 2013 | Google search volume | Trading strategy based on search term frequency changes |
| Moat, H.S. et al. | Quantifying Wikipedia Usage Patterns Before Stock Market Moves | *Scientific Reports* 3, 1–5 | 2013 | Wikipedia page views | Behavioral signal: pre-crash browsing of finance articles |
| Ding, X. et al. | Deep learning for event-driven stock prediction | *IJCAI 2015* | 2015 | Structured news events | Event extraction into tuples; CNN/RNN for price movement prediction |
| Fehrer, R. & Feuerriegel, S. | Improving Decision Analytics with Deep Learning: The Case of Financial Disclosures | *arXiv:1508.01993* | 2015 | SEC 8-K filings | Deep learning text classifier mapping disclosures to price reactions |

Sources: [papers.md:46-60]()

---

## High Frequency Trading

[papers.md:62-78]() contains papers applying ML to trade execution optimization, market microstructure modeling, and limit order book dynamics.

| Authors | Title | Venue | Year | Core Focus |
|---|---|---|---|---|
| Nevmyvaka, Y., Feng, Y. & Kearns, M. | Reinforcement learning for optimized trade execution | *ICML 2006*, 673–680 | 2006 | RL to minimize execution cost / slippage |
| Ganchev, K. et al. | Censored exploration and the dark pool problem | *Communications of the ACM* 53(5), 99 | 2010 | Exploration strategy for dark pool order routing |
| Kearns, M. & Nevmyvaka, Y. | Machine learning for market microstructure and high frequency trading | *HFT Risk Books*, 1–21 | 2013 | Survey: order book features, execution, adverse selection |
| Sirignano, J.A. | Deep Learning for Limit Order Books | *arXiv:1601.01987* | 2016 | Deep net predicting queue dynamics and mid-price from LOB state |
| Deng, Y. et al. | Sparse coding-inspired optimal trading system for HFT industry | *IEEE Trans. Industrial Informatics* 11(2), 467–475 | 2015 | Sparse coding to represent order flow for trade signal generation |
| Ahuja, S. et al. | Limit order trading with a mean reverting reference price | *arXiv:1607.00454* | 2016 | Stochastic control for optimal limit order placement with mean-reversion |
| Aït-Sahalia, Y. & Jacod, J. | Analyzing the spectrum of asset returns: Jump and volatility components in high frequency data | *Journal of Economic Literature* 50(4), 1007–1050 | 2012 | Statistical decomposition of high-frequency returns into jump and diffusion |

Sources: [papers.md:62-78]()

**HFT problem areas and their paper locations in `papers.md`:**

```mermaid
graph TD
    subgraph "papers.md: High Frequency Trading [lines 62-78]"
        EXEC["Trade Execution Optimization\n[lines 64, 74]"]
        DARK["Dark Pools\n[line 66]"]
        MICRO["Market Microstructure Survey\n[line 69]"]
        LOB["Limit Order Book Modeling\n[lines 72, 76]"]
        JUMPS["Jump & Volatility Analysis\n[line 78]"]
    end

    subgraph "Techniques"
        RL_EXEC["Reinforcement Learning\n(Nevmyvaka et al. 2006)"]
        CENS["Censored Exploration\n(Ganchev et al. 2010)"]
        SURVEY_HFT["ML Survey\n(Kearns & Nevmyvaka 2013)"]
        DL_LOB["Deep Neural Network\n(Sirignano 2016)"]
        SPARSE["Sparse Coding\n(Deng et al. 2015)"]
        STOCH["Stochastic Control\n(Ahuja et al. 2016)"]
        STAT["Non-Parametric Statistics\n(Ait-Sahalia & Jacod 2012)"]
    end

    RL_EXEC --> EXEC
    SPARSE --> EXEC
    CENS --> DARK
    SURVEY_HFT --> MICRO
    DL_LOB --> LOB
    STOCH --> LOB
    STAT --> JUMPS
```

Sources: [papers.md:62-78]()

---

## Cross-Cutting Summary

The table below summarizes the primary ML paradigm and market frequency across all papers in this section.

| Sub-category | Primary ML Paradigm | Market Frequency | Typical Input |
|---|---|---|---|
| Low Frequency Prediction | Supervised learning, deep learning | Daily / Weekly | OHLCV prices, macro indicators |
| Reinforcement Learning | Policy learning, agent simulation | Intraday to daily | Price signals, reward = P&L |
| NLP | Text classification, sentiment analysis | Daily | Twitter, news, filings, search trends |
| High Frequency Trading | RL, deep learning, stochastic control | Milliseconds–seconds | Limit order book snapshots, trade flow |

Sources: [papers.md:5-78]()

---

# Page: Portfolio Management Research

# Portfolio Management Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [papers.md](papers.md)

</details>



This page documents the **Portfolio Management** section of `papers.md` [papers.md:80-85](), the academic papers collection in the awesome-quant repository. It covers the two papers indexed there, summarizing the problem each addresses, the technique proposed, and its relevance to quantitative practice.

For coverage of the broader machine learning papers (Low Frequency Prediction, Reinforcement Learning, NLP, High Frequency Trading), see [Machine Learning in Finance](#2.1). For an introduction to `papers.md` as a whole and its contribution guidelines, see [Academic Papers](#2).

---

## Position Within `papers.md`

The Portfolio Management section is a top-level category in `papers.md`, separate from the Machine Learning Related section. It currently contains two papers focusing on how to construct and manage a portfolio of assets — as opposed to predicting individual asset prices or optimizing execution.

**Taxonomy diagram: `papers.md` structure**

```mermaid
graph TD
    papersmd["papers.md"]
    ML["Machine Learning Related"]
    PM["Portfolio Management"]
    LFP["Low Frequency Prediction"]
    RL["Reinforcement Learning"]
    NLP["Natural Language Processing"]
    HFT["High Frequency Trading"]
    OPS["Online Portfolio Selection\n(Li and Hoi, 2014)"]
    DPT["Deep Portfolio Theory\n(Heaton et al., 2016)"]

    papersmd --> ML
    papersmd --> PM
    ML --> LFP
    ML --> RL
    ML --> NLP
    ML --> HFT
    PM --> OPS
    PM --> DPT
```

Sources: [papers.md:1-87]()

---

## Indexed Papers

### Paper 1 — Online Portfolio Selection

| Field | Detail |
|---|---|
| **Authors** | B. Li, S. C. H. Hoi |
| **Title** | Online portfolio selection |
| **Venue** | *ACM Computing Surveys*, vol. 46, no. 3, pp. 1–36 |
| **Year** | 2014 |
| **Index location** | [papers.md:82]() |

**Summary.** This paper is a comprehensive survey of the *online portfolio selection* (OPS) problem. In OPS, a manager sequentially redistributes wealth across assets over time using only information available up to the current period — no future price knowledge is assumed. The paper categorizes existing algorithms into families (Follow-the-Winner, Follow-the-Loser, Pattern Matching, Meta-Learning) and evaluates them on benchmark datasets.

Key aspects covered in the survey:

- **Sequential decision framework.** At each time step $t$, a portfolio vector $\mathbf{b}_t$ (weights summing to 1) is chosen before observing returns. Wealth evolves as $S_T = S_0 \prod_{t=1}^{T} \mathbf{b}_t \cdot \mathbf{r}_t$.
- **Universal portfolios.** Algorithms such as Cover's Universal Portfolio achieve asymptotically optimal performance relative to the best constant-rebalanced portfolio in hindsight.
- **Mean-reversion exploitation.** Algorithms like OLMAR (Online Moving Average Reversion) and PAMR (Passive Aggressive Mean Reversion) exploit the empirical tendency of asset prices to revert, outperforming passive buy-and-hold benchmarks on historical data.
- **Computational tractability.** A focus throughout is whether strategies can be implemented efficiently (polynomial time per step), which is a prerequisite for practical deployment.

---

### Paper 2 — Deep Portfolio Theory

| Field | Detail |
|---|---|
| **Authors** | J. B. Heaton, N. G. Polson, J. H. Witte |
| **Title** | Deep Portfolio Theory |
| **Venue** | arXiv preprint arXiv:1605.07230 |
| **Year** | 2016 |
| **Index location** | [papers.md:84]() |

**Summary.** This paper applies deep learning autoencoders to the classical Markowitz mean-variance portfolio construction problem. Rather than estimating expected returns and a covariance matrix by classical statistical methods (which suffer from estimation error, especially in high dimensions), the authors use a deep neural network trained end-to-end to learn a mapping from raw return data directly to portfolio weights.

Key aspects:

- **Autoencoder architecture.** The network learns a compressed latent representation of asset returns, analogous to finding latent factors (compare to PCA or factor models), but without imposing a linear structure.
- **Replicate, Require, Regulate, Respond.** The paper organizes four tasks for which deep learning can be applied in portfolio management: replicating an index, satisfying regulatory constraints, regularizing toward a target, and responding to signals.
- **Estimation error reduction.** By learning from data directly rather than estimating a sample covariance matrix, the deep approach is empirically more robust when the number of assets is large relative to the number of observations.
- **Practical implication.** The framework provides a blueprint for replacing classical portfolio optimization pipelines with learned, data-driven alternatives.

---

## Technique Comparison

| Dimension | Online Portfolio Selection (Li & Hoi) | Deep Portfolio Theory (Heaton et al.) |
|---|---|---|
| **Core method** | Sequential algorithmic rebalancing | Deep autoencoder neural network |
| **Input data** | Historical price relatives $\mathbf{r}_t$ | Raw asset return time series |
| **Output** | Portfolio weight vector $\mathbf{b}_t$ per period | Portfolio weights (static or dynamic) |
| **Key assumption** | Mean reversion or universality | Learnable nonlinear factor structure |
| **Classical alternative** | Buy-and-hold, constant-rebalanced portfolio | Markowitz mean-variance optimization |
| **Primary challenge addressed** | Online (no lookahead) adaptivity | Estimation error in covariance matrices |
| **Evaluation method** | Cumulative wealth on historical benchmarks | Out-of-sample portfolio performance |
| **Computational requirement** | Polynomial per step (for tractable variants) | GPU/deep learning training pipeline |

Sources: [papers.md:82-85]()

---

## Relationship to Repository Tools

Both papers are conceptually relevant to several tool categories documented in the repository. The diagram below maps the techniques to the repository infrastructure that would be used to implement them.

**Diagram: Portfolio Management techniques mapped to repository tool categories**

```mermaid
flowchart LR
    DS["Data Sources\n(TuShare, AkShare,\nQuandl)"]
    DB["Databases\n(Arctic, kdb,\nTimescaleDB)"]
    PY["Python Libraries\n(pandas, pyfolio,\nStatsModels, ffn)"]
    BT["Backtesting\n(Zipline, rqalpha,\nQUANTAXIS)"]
    OPS["Online Portfolio Selection\nAlgorithms\n(papers.md line 82)"]
    DPT["Deep Portfolio Theory\nAutoencoder\n(papers.md line 84)"]

    DS -->|"price relative vectors"| DB
    DB -->|"return series"| OPS
    DB -->|"return series"| DPT
    PY -->|"numpy/scipy for weight computation"| OPS
    PY -->|"deep learning frameworks"| DPT
    OPS -->|"weight vectors tested in"| BT
    DPT -->|"weight vectors tested in"| BT
```

Sources: [papers.md:80-85]()

---

## Position of These Papers in the Research Landscape

**Diagram: Lineage of approaches to portfolio construction**

```mermaid
graph TD
    MV["Classical Mean-Variance\n(Markowitz, 1952)"]
    UP["Universal Portfolio\n(Cover, 1991)"]
    MR["Mean-Reversion Algorithms\n(OLMAR, PAMR)"]
    OPS["Online Portfolio Selection Survey\nLi and Hoi 2014\npapers.md line 82"]
    FM["Factor Models\n(Fama-French, PCA)"]
    DPT["Deep Portfolio Theory\nHeaton et al. 2016\npapers.md line 84"]
    AE["Autoencoder\nLatent Representation"]

    MV -->|"estimation error motivates"| DPT
    UP -->|"surveyed in"| OPS
    MR -->|"surveyed in"| OPS
    FM -->|"nonlinear generalization via"| AE
    AE -->|"used in"| DPT
```

Sources: [papers.md:80-85]()

---

## Contributing

The `papers.md` file includes a standing invitation to contribute additional papers:

> *"This is a joint effort on collecting latest papers related to quantitative finance. Please fork to add your wisdom!"*

[papers.md:3]()

To add a paper to the Portfolio Management section, append a bullet point following the existing format at [papers.md:82-84](), providing the full citation and a link to the paper.