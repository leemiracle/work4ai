<!-- source: DeepWiki mcp.deepwiki.com · repo paperswithbacktest/awesome-systematic-trading · page 5 Internationalization · fetched 2026-11-12 -->

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README_zh.md](README_zh.md)
- [static/images/awesome-systematic-trading.jpeg](static/images/awesome-systematic-trading.jpeg)

</details>



## Overview

This document describes the internationalization (i18n) approach used in the awesome-systematic-trading repository. The repository primarily offers resources in English, with a parallel Chinese translation available for the main README content. Internationalization enables the systematic trading resources to reach a broader audience, particularly in Chinese-speaking regions where quantitative trading is gaining significant traction.

Sources: [README_zh.md:1-569]()

## Resource Availability by Language

The table below summarizes the current languages available in the repository and their corresponding content coverage:

| Language | Main README | Strategies Documentation | Resource Listings | Implementation Examples |
|----------|-------------|--------------------------|-------------------|-------------------------|
| English  | ✓           | ✓                        | ✓                 | ✓                       |
| Chinese  | ✓           | ✓                        | ✓                 | ✓                       |

Sources: [README_zh.md:1-10]()

## Translation Structure

### Content Organization

The internationalization approach maintains parallel document structures between languages. The Chinese translation preserves the same section hierarchy, categorization of resources, and overall organization as the English version, ensuring consistency across language versions.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["awesome-systematic-trading"]
        README["README.md\n(English Version)"]
        README_zh["README_zh.md\n(Chinese Version)"]
        Static["static/\n(Shared Resources)"]
        
        Root --> README
        Root --> README_zh
        Root --> Static
        
        Static --> Images["images/\n(Language-Neutral)"]
        Static --> Strategies["strategies/\n(Implementation Code)"]
    end
    
    style Root stroke-width:2px
    style README stroke-width:2px
    style README_zh stroke-width:2px
```

Sources: [README_zh.md:1-10]()

### Translation Mapping

The Chinese translation maintains strict content parity with the English version, with each section having a direct correspondence. The diagram below illustrates how content sections are mapped between languages:

```mermaid
graph LR
    subgraph "English Content (README.md)"
        E_Intro["Introduction"]
        E_Libs["Libraries and Packages"]
        E_Strat["Strategies"]
        E_Books["Books"]
        E_Videos["Videos"]
        E_Blogs["Blogs"]
        E_Courses["Courses"]
    end
    
    subgraph "Chinese Content (README_zh.md)"
        C_Intro["介绍"]
        C_Libs["库和包"]
        C_Strat["战略"]
        C_Books["书籍"]
        C_Videos["视频"]
        C_Blogs["博客"]
        C_Courses["课程"]
    end
    
    E_Intro --> C_Intro
    E_Libs --> C_Libs
    E_Strat --> C_Strat
    E_Books --> C_Books
    E_Videos --> C_Videos
    E_Blogs --> C_Blogs
    E_Courses --> C_Courses
```

Sources: [README_zh.md:11-63]()

## Chinese Version Content

The Chinese version (`README_zh.md`) includes translated content for all major sections of the repository:

1. Introduction and overview of resources
2. Libraries and packages (97 entries categorized by functionality)
3. Trading strategies (40+ strategies with performance metrics)
4. Books (55 books categorized by topic)
5. Videos (23 videos on systematic trading)
6. Blogs and courses

The translation maintains metadata such as GitHub stars, programming languages, and rating information for all resources.

Sources: [README_zh.md:7-16](), [README_zh.md:72-92]()

### Resource Categorization

Both language versions maintain the same hierarchical categorization system for resources. For instance, libraries and packages are organized into the following structure:

```mermaid
graph TD
    LibPkg["库和包\nLibraries and Packages"]
    
    LibPkg --> Backtest["回溯测试和真实交易\nBacktesting and Trading"]
    LibPkg --> TradingBots["交易机器人\nTrading Bots"]
    LibPkg --> Analytics["分析\nAnalytics"]
    LibPkg --> BrokerAPI["经纪人API\nBroker APIs"]
    LibPkg --> DataSrc["数据来源\nData Sources"]
    LibPkg --> DataSci["数据科学\nData Science"]
    LibPkg --> DB["数据库\nDatabases"]
    LibPkg --> Graph["图形计算\nGraph Computing"]
    LibPkg --> ML["机器学习\nMachine Learning"]
    LibPkg --> TimeSeries["时间序列分析\nTime Series Analysis"]
    LibPkg --> Viz["视觉化\nVisualization"]
    
    Backtest --> EventDriven["一般 - 事件驱动框架\nGeneral - Event-driven Frameworks"]
    Backtest --> VectorBased["一般 - 基于矢量的框架\nGeneral - Vector-based Frameworks"]
    Backtest --> Crypto["加密货币\nCryptocurrency"]
    
    Analytics --> Indicators["指标\nIndicators"]
    Analytics --> Metrics["度量衡计算\nMetrics"]
    Analytics --> Optimization["优化\nOptimization"]
    Analytics --> Pricing["定价\nPricing"]
    Analytics --> Risk["风险\nRisk"]
```

Sources: [README_zh.md:21-42](), [README_zh.md:72-187]()

## Implementation Details

### Filename Convention

The repository uses a simple filename suffix convention for internationalization:

- `README.md` - English version (default)
- `README_zh.md` - Chinese version

This pattern allows for potential expansion to other languages (e.g., `README_fr.md` for French) while maintaining a clear relationship to the original document.

Sources: [README_zh.md:1]()

### Translation Approach

The translation approach focuses on:

1. Maintaining consistent information architecture between language versions
2. Preserving technical terminology accuracy
3. Ensuring that all resource metadata (stars, ratings, etc.) remains consistent
4. Providing culturally appropriate explanations where necessary

For resource listings like libraries, books, and strategies, the repository maintains identical data structure across languages, changing only the descriptive text.

Sources: [README_zh.md:72-402]()

## Translation Example

Below is an example of how a resource entry is translated between English and Chinese versions:

**English Version:**
```
| [vectorbt](https://github.com/polakowo/vectorbt) | vectorbt takes a novel approach to backtesting: it operates entirely on pandas and NumPy objects, and is powered by Numba for speed. This allows for testing of thousands of strategies in seconds. | ![GitHub stars](https://badgen.net/github/stars/polakowo/vectorbt) | ![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg) |
```

**Chinese Version:**
```
| [vectorbt](https://github.com/polakowo/vectorbt) | vectorbt采取了一种新颖的回测方法：它完全在pandas和NumPy对象上运行，并由Numba加速，以速度和规模分析任何数据。这允许在几秒钟内对成千上万的策略进行测试。 | ![GitHub stars](https://badgen.net/github/stars/polakowo/vectorbt) | ![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg) |
```

Sources: [README_zh.md:109-110]()

## Strategy Documentation Internationalization

Trading strategies documentation maintains consistent structure between languages, with each strategy entry including the same performance metrics (Sharpe ratio, volatility, rebalancing frequency) in both languages. This ensures that quantitative information remains accurate and comparable regardless of language.

Sources: [README_zh.md:294-404]()

## Future Internationalization Considerations

While only Chinese translation is currently implemented, the repository structure readily supports expansion to additional languages. The content organization and naming conventions established with the Chinese version provide a template for future language additions.

For contributors interested in adding new language translations, the recommended approach would be to:

1. Create a new `README_[language_code].md` file
2. Maintain the same section structure and resource metadata
3. Translate descriptive content while preserving technical terminology
4. Keep links, badges, and code references identical to the original

Sources: [README_zh.md:65-68]()