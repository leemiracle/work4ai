<!-- source: DeepWiki mcp.deepwiki.com · repo cybergeekgyan/Quant-Developers-Resources · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QuantCompaniesList.md](QuantCompaniesList.md)
- [QuantCompetition_Fellowships.md](QuantCompetition_Fellowships.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This wiki documents the **Quant-Developers-Resources** repository — a curated, self-study reference for people entering or advancing in quantitative finance careers. The repository aggregates role descriptions, hiring-process guidance, mathematics and financial theory references, programming language resources, AI/ML material, computer science infrastructure content, and hands-on projects into a single structured collection.

This page describes the repository's high-level layout and how to navigate it. For role-specific career paths, see [Quant Roles and Career Paths](#1.1). For the firm directory, see [Quant Companies and Firms](#1.2). For competitions and fellowship programs, see [Quant Competitions and Fellowships](#1.3).

---

## Repository File Layout

The repository consists of three primary resource files, each covering a distinct scope.

| File | Line Range | Primary Content |
|---|---|---|
| `README.md` | 1–466 | Core curriculum: roles, hiring pipeline, topics, math, programming, books, companies, fellowships |
| `QuantCompaniesList.md` | 1–406 | Extended directory of 400+ quant firms with LinkedIn/website links |
| `QuantCompetition_Fellowships.md` | 1–71 | Comprehensive list of 70+ competitions and fellowship programs |

Sources: [README.md:1-10](), [QuantCompaniesList.md:1-5](), [QuantCompetition_Fellowships.md:1-5]()

---

**Diagram: Repository files and their content sections**

```mermaid
graph TD
    READMEmd["README.md"]
    QCL["QuantCompaniesList.md"]
    QCF["QuantCompetition_Fellowships.md"]

    READMEmd --> R1["Quant Roles [lines 5-9]"]
    READMEmd --> R2["Hiring Process [lines 11-19]"]
    READMEmd --> R3["Interview Topics [lines 22-44]"]
    READMEmd --> R4["Mathematics and Stochastic Calculus [lines 46-99]"]
    READMEmd --> R5["Programming Languages [lines 101-109]"]
    READMEmd --> R6["Data Stack and ML [lines 111-138]"]
    READMEmd --> R7["Lecture Resources [lines 139-146]"]
    READMEmd --> R8["Books: Interview Prep [lines 154-175]"]
    READMEmd --> R9["Books: Quant Developers [lines 177-191]"]
    READMEmd --> R10["Books: Quant Traders [lines 193-205]"]
    READMEmd --> R11["Books: FPGA [lines 234-241]"]
    READMEmd --> R12["Companies in India [lines 243-283]"]
    READMEmd --> R13["Undergraduate Hiring Firms [lines 285-352]"]
    READMEmd --> R14["Fellowships list [lines 354-380]"]
    READMEmd --> R15["Bank and Risk Positions [lines 381-460]"]

    QCL --> C1["400+ global quant firms with roles and websites"]
    QCF --> F1["70+ competitions: Citadel, Jane Street, Two Sigma, IMC, Optiver, AQR, DE Shaw, SIG, WorldQuant"]
```

Sources: [README.md:1-466](), [QuantCompaniesList.md:1-406](), [QuantCompetition_Fellowships.md:1-71]()

---

## Major Content Domains

The repository content is organized into seven functional domains. Each domain maps to one or more wiki sub-sections.

| Domain | Key Topics | Wiki Section |
|---|---|---|
| **Career Preparation** | Roles, firms, competitions, fellowships, resume templates, hiring pipeline | [1.1](#1.1), [1.2](#1.2), [1.3](#1.3), [2](#2) |
| **Mathematics** | Linear algebra, calculus, probability, statistics, stochastic calculus, optimization, numerical methods | [3](#3)–[3.7](#3.7) |
| **Financial Theory** | Portfolio theory, derivatives, fixed income, risk management, technical indicators, econometrics, game theory | [4](#4)–[4.6](#4.6) |
| **Programming Languages** | Python, C++, R, SQL, MATLAB | [5](#5)–[5.5](#5.5) |
| **AI / ML** | Machine learning, deep learning, reinforcement learning, NLP, LLMs, generative AI | [6](#6)–[6.5](#6.5) |
| **CS Infrastructure** | Distributed systems, networking, HPC, OS, computer architecture, digital logic, signal processing, FPGA, quantum computing | [7](#7)–[7.9](#7.9) |
| **Projects** | Algorithmic trading strategies, options pricing and analysis, credit risk modeling | [9](#9)–[9.3.2](#9.3.2) |

Sources: [README.md:46-138](), [README.md:101-109]()

---

**Diagram: Inter-domain dependencies**

```mermaid
graph TD
    Math["Mathematics [3]"]
    FinTheory["Financial Theory [4]"]
    Prog["Programming Languages [5]"]
    AIML["AI and ML [6]"]
    CS["CS Infrastructure [7]"]
    Projects["Projects [9]"]
    Career["Career Preparation [1, 2]"]

    Math --> FinTheory
    Math --> AIML
    Math --> Projects
    FinTheory --> Projects
    Prog --> AIML
    Prog --> Projects
    CS --> Projects
    AIML --> Projects
    Career --> FinTheory
    Career --> Math
    Career --> Prog
```

Sources: [README.md:22-44]()

---

## Quant Roles Covered

The repository addresses the following roles, each with distinct required skill sets. See [Quant Roles and Career Paths](#1.1) for detailed coverage.

| Role | Core Skill Emphasis |
|---|---|
| `Quant Analyst` | Statistics, financial modeling, derivatives pricing |
| `Quant Researcher` | Mathematics, ML, signal research |
| `Quant Trader` | Market microstructure, options theory, real-time decision-making |
| `Quant Developer` | C++, Python, low-latency systems, HPC |
| `Algorithmic Trader` | Strategy development, backtesting, risk management |
| `Quant Risk Analyst` | VaR, CVaR, credit risk, regulatory frameworks |
| `Model Validation Analyst` | Statistical testing, model review, documentation |

Sources: [README.md:5-9]()

---

## Hiring Process Overview

The seven-stage hiring pipeline documented in `README.md` maps directly to the interview preparation content. See [The Hiring Process](#2.1) and [Key Interview Topics](#2.2) for detailed breakdowns.

| Stage | What It Tests |
|---|---|
| 1. Mental Math / Numerical Tests | Arithmetic speed and accuracy |
| 2. Brain Teasers and Puzzles | Logical reasoning under pressure |
| 3. Probability and Statistics | Core quantitative foundations |
| 4. Market Making / Betting Games | Trading intuition, EV reasoning |
| 5. Pattern Finding and Logic | Analytical thinking |
| 6. Technical Rounds | Domain knowledge (math, finance, programming) |
| 7. Behavioral / Role Fit | Communication, motivation, team fit |

Sources: [README.md:11-19]()

The 21 most frequently tested technical topics are listed at [README.md:22-44](), covering probability and statistics, derivatives, option pricing models, the Greeks, stochastic calculus, machine learning, econometrics, risk-neutral valuation, interest rate models, volatility, numerical methods, and portfolio theory among others.

---

## Recommended Books by Role

The repository organizes book recommendations into three tracks. See [Recommended Reading](#8) for the full annotated list.

**Diagram: Books mapped to role tracks and README sections**

```mermaid
graph LR
    QD["Quant Developer track<br/>[README.md:177-191]"]
    QT["Quant Trader track<br/>[README.md:193-205]"]
    INT["Interview Prep track<br/>[README.md:154-175]"]
    FPGA["FPGA track<br/>[README.md:234-241]"]

    QD --> B1["Effective Modern C++"]
    QD --> B2["C++ High Performance 2nd ed."]
    QD --> B3["C++ Concurrency in Action"]
    QD --> B4["The Linux Programming Interface"]
    QD --> B5["Design Patterns - Gamma et al."]
    QD --> B6["But How Do It Know - J. Clark Scott"]

    QT --> B7["Option Volatility and Pricing - Natenberg"]
    QT --> B8["Dynamic Hedging - Taleb"]
    QT --> B9["Hull - Options Futures and Other Derivatives"]
    QT --> B10["Sinclair - Volatility Trading"]
    QT --> B11["Harris - Trading and Exchanges"]

    INT --> B12["A Practical Guide to Quant Finance Interviews - Zhou"]
    INT --> B13["Fifty Challenging Problems in Probability - Mosteller"]
    INT --> B14["Heard on the Street - Crack"]

    FPGA --> B15["High-Performance FPGA-Based Accelerators for Financial Applications"]
    FPGA --> B16["FPGA Prototyping by VHDL Examples"]
```

Sources: [README.md:154-241]()

---

## Companies and Firms

The repository maintains two company lists:

- `README.md` lines [243–352]() list firms hiring quant developers and undergraduates in India, including Quadeye, Graviton Trading, AlphaGrep, iRage, Tower Research Capital, WorldQuant, Jane Street, Jump Trading, Citadel, Two Sigma, DE Shaw, and others.
- `QuantCompaniesList.md` provides a global directory of 400+ firms with direct LinkedIn/website links, spanning HFT shops, prop trading firms, hedge funds, market makers, and investment banks.

For firm categorization and role-type breakdowns, see [Quant Companies and Firms](#1.2).

---

## Competitions and Fellowships

`QuantCompetition_Fellowships.md` catalogs 70+ structured programs run by top quant firms, including:

- **Citadel**: Datathon / Data Open, Trading Invitational, Discover Citadel
- **Jane Street**: JSIP, INSIGHT, IN FOCUS, Graduate Research Fellowship, WiSE, AMP, SEE, Unboxed
- **DE Shaw**: Discovery, Latitude, Momentum, and Nexus Fellowships
- **Two Sigma**: PhD Fellowship, Undergraduate Scholarship, Financial Modeling Challenge
- **Optiver**: Ready Trader Go, Market Making Competition, Trading Day
- **IMC**: Prosperity Trading Competition, UK Masterclass
- **SIG**: Multiple Sophomore Discovery Days (Trading, Technology, Capital Markets)
- **WorldQuant**: BRAIN program
- **AQR**: Quanta Academy, Early Engagement Day

See [Quant Competitions and Fellowships](#1.3) for a complete breakdown by program type and target audience.

Sources: [QuantCompetition_Fellowships.md:1-71](), [README.md:354-380]()

---

## How to Navigate This Repository

The recommended entry path depends on background:

| Background | Suggested Starting Point |
|---|---|
| New to quant finance | [Quant Roles](#1.1) → [Interview Preparation](#2) → [Mathematical Foundations](#3) |
| Strong math, weak CS | [Programming Languages](#5) → [CS Infrastructure](#7) → [Projects](#9) |
| Software engineer pivoting to quant | [Financial Theory](#4) → [Key Interview Topics](#2.2) → [Books for Quant Developers](#8.1) |
| Targeting trading roles | [Derivatives and Options Pricing](#4.2) → [Brain Teasers](#2.3) → [Books for Quant Traders](#8.2) |
| Targeting research roles | [Mathematical Foundations](#3) → [AI and ML](#6) → [Algorithmic Trading Strategies](#9.2) |
| Preparing for a specific firm | [Quant Companies and Firms](#1.2) → [Competitions and Fellowships](#1.3) → [Hiring Process](#2.1) |

Sources: [README.md:1-466]()

---

