<!-- source: DeepWiki mcp.deepwiki.com · repo waditu/czsc · page 14 Reference and Philosophy · fetched 2026-11-12 -->

# Reference and Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [czsc/aphorism.py](czsc/aphorism.py)
- [docs/source/conf.py](docs/source/conf.py)

</details>



This page introduces the philosophical and theoretical foundations on which czsc is built. It covers the origins in the 缠中说禅 (Chán Zhōng Shuō Chán) blog, the key philosophical tenets that shape the library's design, and a high-level reference map to domain vocabulary and aphorisms.

For the technical implementation of Chan theory structures, see [2.1](#2.1) (data structures) and [2.2](#2.2) (analysis lifecycle). For deeper treatment of each topic covered here, see the child pages: Chan Theory Aphorisms [14.1](#14.1), Trading Philosophy 不测而测 [14.2](#14.2), and the Glossary [14.3](#14.3).

---

## Origins: 缠中说禅

czsc is named after and built on the analytical system described in the **缠中说禅** blog, authored under the pen name 缠中说禅 on Sina Blog between roughly 2006 and 2009. The blog is no longer at its original location. Community-maintained archives:

- `http://www.fxgan.com`
- `https://chzhshch.blog`

The czsc codebase embeds 102 direct quotations from these writings in [czsc/aphorism.py:10-955]().

Curated compilations referenced in `README.md` [README.md:91-100]():

| Title | Subject |
|---|---|
| 缠中说禅重新编排版《论语》 | Philosophical commentary |
| 缠中说禅交易指南 | Trading guidelines |
| 缠中说禅技术原理 | Technical principles |
| 缠中说禅图解分析示范 | Illustrated analysis examples |
| 缠中说禅教你打坐 | Meditation / self-knowledge |

---

## Four Philosophical Pillars

The library's architecture reflects four ideas drawn directly from the original writings.

### 1. Classification Over Prediction — 不测而测

From `README.md` [README.md:40-44]():

> 真正的预测，就是不测而测。所有预测的基础，就是分类，把所有可能的情况进行完全分类。  
> 对于预测分类的唯一正确原则就是不进行任何排除，而是要严格分清每种情况的边界条件。  
> 边界条件分段后，就要确定一旦发生哪种情况就如何操作……然后，把所有情况交给市场本身。

In code: the `Signal`/`Event`/`Position` abstraction (see [4](#4)) implements this directly — every trading decision is a deterministic branch on observable market state, not a price forecast.

### 2. Self-Similarity Across Levels — 自相似性

From aphorism 57 [czsc/aphorism.py:505-513]():

> 分型、走势类型的本质就是自相似性……分型，在1分钟级别是这样的结构，在年线上也是这样的结构。

The same `FX`, `BI`, and `ZS` structures repeat at every timeframe. `BarGenerator` plus `CzscTrader` stack them across frequencies without changing the detection logic.

### 3. Boundary Conditions and Mechanical Operation — 机械化操作

From aphorism 18 [czsc/aphorism.py:158-163]():

> 机械化操作的本质就是目无全牛而合其关节，根据本ID的理论，市场的结构已经被彻底分解……机械化操作，就是逐步合于其关节的节奏。

This motivates fully rule-based, code-expressible signal functions in `czsc/signals/` where every condition is a deterministic function of bar data with no human discretion at execution time.

### 4. Present-Moment Observation — 当下直观

From aphorism 8 [czsc/aphorism.py:73-78]():

> 技术分析的最终意义不是去预测市场要干什么，而是市场正在干什么，是一种当下的直观。

The incremental update pattern throughout the codebase — `CZSC.update()`, `CzscTrader.on_bar()` — reflects this: every new bar produces a complete, self-consistent analysis state immediately.

---

## Philosophy-to-Code Mapping

**Diagram: Philosophical Concepts Mapped to Code Entities**

```mermaid
flowchart LR
  subgraph "Philosophy (缠中说禅)"
    P1["完全分类\n(Complete Classification)"]
    P2["自相似性\n(Self-Similarity)"]
    P3["级别\n(Level / Grade)"]
    P4["边界条件\n(Boundary Conditions)"]
    P5["当下直观\n(Present-Moment)"]
    P6["背驰\n(Divergence)"]
  end

  subgraph "czsc/analyze.py + czsc/objects.py"
    C1["FX\n(fractal dataclass)"]
    C2["BI\n(bi/pen dataclass)"]
    C3["ZS\n(central pivot dataclass)"]
    C4["Signal / Event / Position"]
    C5["CZSC.update()"]
  end

  subgraph "czsc/signals/ + czsc/traders/"
    S1["signal functions\n(tas_*, cxt_*, bar_*)"]
    S2["BarGenerator\n(multi-freq bars)"]
    S3["CzscTrader.on_bar()"]
  end

  P2 --> C1
  P2 --> C2
  P3 --> C3
  P3 --> S2
  P3 --> S3
  P1 --> C4
  P4 --> C4
  P5 --> C5
  P6 --> S1
  C1 --> C2
  C2 --> C3
  C3 --> S1
  S1 --> C4
  S2 --> S3
  C5 --> S3
```

Sources: [czsc/aphorism.py:1-960](), [README.md:34-54]()

---

## The Aphorism Module

`czsc/aphorism.py` embeds 102 quotations as a plain dictionary and a single helper function.

**Diagram: czsc/aphorism.py Module Structure**

```mermaid
graph LR
  subgraph "czsc/aphorism.py"
    texts["texts: dict[str, str]\nkeys '1' through '102'"]
    print_one["print_one()\nrandom.choice + print"]
  end
  texts --> print_one
  print_one -->|"stdout"| out["stripped aphorism + source citation"]
```

Sources: [czsc/aphorism.py:958-960]()

- `texts` [czsc/aphorism.py:10-955]() — string-keyed dictionary; each value is a multi-line string ending with `--摘自《...》` (source attribution).
- `print_one()` [czsc/aphorism.py:958-960]() — selects a random key via `random.choice(list(texts.keys()))` and prints the stripped text to stdout.

### Aphorism Thematic Categories

The 102 aphorisms are not formally tagged in code, but cluster around consistent themes:

| Theme | Representative Keys | Core Idea |
|---|---|---|
| Market psychology | 1, 2, 4, 8, 28 | Participants driven by greed and fear |
| Complete classification | 24, 27, 30, 34 | Boundary-condition-based decisions |
| Self-similarity & levels | 31, 47, 57, 79 | Fractal structure repeats across timeframes |
| Operational discipline | 29, 66, 93 | Rule-based execution, post-trade review |
| Philosophy & mindset | 51, 53, 55, 56 | Chan Buddhism, self-knowledge |
| Risk management | 9, 22, 73, 77 | Capital preservation, position sizing |
| Present-moment observation | 41, 60, 70, 95 | Act on current state, not speculation |

---

## Theory Layers to Implementation Layers

**Diagram: Chan Theory Concepts to Implementation Modules**

```mermaid
flowchart TB
  subgraph "Original Theory"
    T1["分型识别\n(Fractal Detection)"]
    T2["笔的划分\n(BI Segmentation)"]
    T3["中枢定义\n(ZS Definition)"]
    T4["趋势与盘整\n(Trend vs Consolidation)"]
    T5["买卖点体系\n(Buy/Sell Point System)"]
  end

  subgraph "czsc/analyze.py + czsc/objects.py"
    I1["remove_include()\ncheck_fx()\ncheck_bi()"]
    I2["CZSC.bi_list: List[BI]"]
    I3["ZS dataclass"]
    I4["signal functions in czsc/signals/"]
    I5["Signal / Event / Position\nin czsc/objects.py"]
  end

  subgraph "czsc/traders/"
    O1["CzscTrader\ntrader.py"]
    O2["WeightBacktest\nweight_backtest.py"]
  end

  T1 --> I1
  T2 --> I2
  T3 --> I3
  T4 --> I4
  T5 --> I5
  I1 --> I2
  I2 --> I3
  I3 --> I4
  I4 --> I5
  I5 --> O1
  O1 --> O2
```

Sources: [README.md:49-53](), [czsc/aphorism.py:269-275](), [czsc/aphorism.py:505-513]()

---

## Quick-Reference: Key Domain Terms

A full glossary is in [14.3](#14.3). The table below covers the most frequently encountered terms.

| Chinese | Pinyin | Code Symbol | Meaning |
|---|---|---|---|
| 分型 | fēnxíng | `FX` | Fractal: top/bottom pattern across three bars |
| 笔 | bǐ | `BI` | A confirmed price swing between two fractals |
| 中枢 | zhōngshū | `ZS` | Central pivot: overlap zone of ≥3 BIs |
| 线段 | xiànduàn | `XD` | Larger swing composed of multiple BIs |
| 级别 | jíbié | `freq` parameter | Timeframe level (1m, 5m, 30m, D, etc.) |
| 背驰 | bèichí | divergence signal functions | Momentum divergence implying reversal |
| 买卖点 | mǎimài diǎn | `Signal` conditions | Entry/exit points derived from structure |
| 信号 | xìnhào | `Signal` class | Atomic market-state descriptor |
| 事件 | shìjiàn | `Event` class | Logical combination of `Signal` objects |
| 持仓 | chí cāng | `Position` class | Holding state driven by `Event` conditions |
| 不患 | bù huàn | — | "Non-fixed" / stochastic; things that cannot be pinned down |
| 贪嗔痴疑慢 | tān chēn chī yí màn | — | Five afflictions: greed, anger, delusion, doubt, arrogance |

Sources: [README.md:49-51](), [czsc/aphorism.py:280-285](), [czsc/aphorism.py:348-352]()

---

## Further Reading

| Topic | Page |
|---|---|
| Chan Theory Foundations (full introduction) | [1.3](#1.3) |
| Core data structures: FX, BI, ZS | [2.1](#2.1) |
| CZSC analysis lifecycle | [2.2](#2.2) |
| Signal-Event-Position framework | [4](#4) |
| Chan Theory Aphorisms: `texts` dict and `print_one()` | [14.1](#14.1) |
| Trading philosophy: 不测而测 in depth | [14.2](#14.2) |
| Full glossary of terms | [14.3](#14.3) |

---

