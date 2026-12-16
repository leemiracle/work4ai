<!-- source: DeepWiki mcp.deepwiki.com · repo thuquant/awesome-quant · page 1 Overview · fetched 2026-11-12 -->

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

