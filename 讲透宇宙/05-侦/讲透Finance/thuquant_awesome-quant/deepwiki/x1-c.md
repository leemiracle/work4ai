<!-- source: DeepWiki mcp.deepwiki.com · repo thuquant/awesome-quant · extra page C++ · fetched 2026-11-12 -->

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

