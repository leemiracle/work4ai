<!-- source: DeepWiki mcp.deepwiki.com · repo LLMQuant/quant-wiki · page 3 Getting Started · fetched 2026-11-12 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/index.md](docs/advanced/index.md)
- [docs/industry/overview.md](docs/industry/overview.md)
- [docs/library/overview.md](docs/library/overview.md)
- [docs/start/translated_Quant_Trading_101.md](docs/start/translated_Quant_Trading_101.md)
- [docs/start/translated_Quant_Trading_Competitions.md](docs/start/translated_Quant_Trading_Competitions.md)
- [docs/start/translated_Quantitative_Finance_Portfolio_Projects.md](docs/start/translated_Quantitative_Finance_Portfolio_Projects.md)

</details>



This page serves as an entry point for newcomers to the Quant Wiki, providing fundamental concepts of quantitative finance and guidance on navigating this resource. Whether you're a student exploring career options, an industry professional looking to expand your knowledge, or simply curious about quantitative finance, this guide will help you get started on your learning journey.

For in-depth information about specific career paths, see [Industry Guide](#4) and for advanced technical topics, see [AI in Quant Finance](#6).

## What is Quantitative Finance?

Quantitative finance applies mathematical and statistical methods to financial markets. It involves using computational algorithms, data analysis, and mathematical models to make trading decisions, manage risk, and optimize portfolios.

```mermaid
flowchart LR
    subgraph "Quantitative Finance Domains"
        A["Quantitative Trading"] --> B["Market Making"]
        A --> C["Statistical Arbitrage"]
        A --> D["Algorithmic Execution"]
        
        E["Quantitative Research"] --> F["Factor Models"]
        E --> G["Risk Models"]
        E --> H["Backtesting"]
        
        I["Quantitative Development"] --> J["Trading Systems"]
        I --> K["Data Infrastructure"]
        I --> L["Optimization Engines"]
    end
```

Sources: docs/start/translated_Quant_Trading_101.md, docs/industry/overview.md

## Core Trading Concepts

Understanding the fundamental concepts of trading is essential before diving into quantitative methods.

### Exchanges and Markets

Exchanges are marketplaces where financial instruments are traded. They facilitate the buying and selling of securities, derivatives, commodities, and other assets.

### Orders and Execution

An order is a legal instruction to buy or sell a financial product at a specific price. Different order types have different execution rules:

```mermaid
graph TD
    A["Order Types"] --> B["Market Orders"]
    A --> C["Limit Orders"]
    A --> D["Stop Orders"]
    
    B --> B1["Execute immediately at best available price"]
    C --> C1["Execute only at specified price or better"]
    D --> D1["Become market orders when price reaches trigger"]
    
    E["Order Matching"] --> F["Continuous Auction"]
    E --> G["Order Book"]
    E --> H["Price-Time Priority"]
```

Sources: docs/start/translated_Quant_Trading_101.md

### Market Making

Market making is a strategy where traders simultaneously place buy and sell orders for the same asset, profiting from the bid-ask spread while providing liquidity to the market.

Sources: docs/start/translated_Quant_Trading_101.md

## Learning Pathways

The Quant Wiki offers multiple learning pathways depending on your interests and goals.

```mermaid
flowchart TD
    A["New User"] --> B{"Interest Area"}
    
    B -->|"Fundamental Knowledge"| C["Trading Basics"]
    B -->|"Strategy Development"| D["Portfolio Projects"]
    B -->|"Career Planning"| E["Industry Guides"]
    B -->|"Advanced Topics"| F["Research Papers"]
    
    C --> C1["Exchanges & Orders"]
    C --> C2["Market Mechanics"]
    C --> C3["Basic Strategies"]
    
    D --> D1["Trading Engine"]
    D --> D2["ML Visualization"]
    D --> D3["Option Pricing"]
    D --> D4["Backtesting"]
    
    E --> E1["Role Descriptions"]
    E --> E2["Employer Profiles"]
    E --> E3["Salary Information"]
    E --> E4["Interview Guides"]
    
    F --> F1["QUANT-SCHOLAR"]
    F --> F2["AI Applications"]
    F --> F3["Advanced Strategies"]
```

Sources: docs/start/translated_Quantitative_Finance_Portfolio_Projects.md, docs/industry/overview.md, docs/library/overview.md

## Getting Practical Experience

Theory alone is insufficient in quantitative finance. Here are ways to gain practical experience:

### Portfolio Projects

Developing personal projects is an excellent way to demonstrate your skills to potential employers. Consider these projects:

1. **Building a Trading Engine** - Create a simplified trading system that processes market data and generates trading signals
2. **Machine Learning Visualization** - Develop tools to visualize ML concepts like K-means clustering
3. **Data-Driven Investment Strategy** - Research and backtest investment strategies using open data
4. **Option Pricing Model** - Implement models like Monte Carlo simulation, Binomial Trees, or Black-Scholes
5. **Trading Strategy Backtesting** - Design and test strategies like pairs trading or Bollinger Bands

Sources: docs/start/translated_Quantitative_Finance_Portfolio_Projects.md

### Trading Competitions

Participating in trading competitions offers risk-free experience and networking opportunities:

```mermaid
graph LR
    A["Trading Competitions"] --> B["Ready Trader Go (Optiver)"]
    A --> C["Prosperity (IMC Trading)"]
    A --> D["UChicago Trading Competition"]
    A --> E["Berkeley Trading Club Competition"]
    A --> F["Kalshi Event Contracts"]
    
    B --> B1["Algorithmic Trading"]
    C --> C1["Manual & Algorithmic Trading"]
    D --> D1["Market Making & Research"]
    E --> E1["Inter-university Competition"]
    F --> F1["Event Contract Trading"]
```

Trading competitions typically offer:
- Virtual trading environment with simulated markets
- Exposure to industry professionals and recruiters
- Potential prizes and internship opportunities
- Practical experience with various asset classes

Sources: docs/start/translated_Quant_Trading_Competitions.md

## Educational Resources

The Quant Wiki provides various educational resources to support your learning:

### Library of Quantitative Finance

The wiki contains a comprehensive library of resources categorized by topic:

| Category | Topics |
|----------|--------|
| AI & Machine Learning | Financial AI, Deep Learning, Machine Learning Applications |
| Quantitative Trading | Algorithmic Trading, High-Frequency Trading, Strategy Research |
| Mathematical Foundations | Statistics, Financial Mathematics, Optimization Methods |
| Programming | Python, R, Data Analysis, Backtesting Frameworks |
| Risk Management | Risk Models, Portfolio Optimization, Stress Testing |

Sources: docs/library/overview.md

### Open Source Tools

Several open-source tools and libraries are available for quantitative finance:

```mermaid
graph TD
    A["Quant Finance Tools"] --> B["Data Processing"]
    A --> C["Backtesting"]
    A --> D["Statistical Analysis"]
    A --> E["Machine Learning"]
    
    B --> B1["pandas"]
    B --> B2["numpy"]
    B --> B3["yfinance"]
    
    C --> C1["Backtrader"]
    C --> C2["Zipline"]
    C --> C3["vnpy"]
    
    D --> D1["statsmodels"]
    D --> D2["scipy"]
    D --> D3["ta-lib"]
    
    E --> E1["scikit-learn"]
    E --> E2["TensorFlow"]
    E --> E3["PyTorch"]
```

Sources: docs/library/overview.md

## Next Steps

After mastering the basics, you can explore more advanced topics in the wiki:

1. **Quant Scholar** - Access curated research papers in quantitative finance (See [QUANT-SCHOLAR](#2))
2. **Advanced Trading Strategies** - Learn about long-short strategies and high-frequency trading (See [Quant Trading Fundamentals](#3.1))
3. **Career Development** - Explore different quant roles and prepare for interviews (See [Career Development](#5))
4. **AI Applications** - Discover how AI is transforming quantitative finance (See [AI in Quant Finance](#6))

Remember that quantitative finance is a continuously evolving field. Regular practice, staying updated with research, and building a network in the industry are all crucial for success.

Sources: docs/advanced/index.md, docs/industry/overview.md

## Navigating the Wiki

The Quant Wiki is organized into major sections, each addressing different aspects of quantitative finance:

```mermaid
graph TD
    A["Quant Wiki"] --> B["QUANT-SCHOLAR"]
    A --> C["Getting Started"]
    A --> D["Industry Guide"]
    A --> E["Career Development"]
    A --> F["AI in Quant Finance"]
    A --> G["Resources"]
    
    C --> C1["Trading Fundamentals"]
    C --> C2["Portfolio Projects"]
    C --> C3["Risk Management"]
    
    D --> D1["Quant Roles"]
    D --> D2["Employers"]
    D --> D3["Compensation"]
    
    E --> E1["Educational Paths"]
    E --> E2["Interview Preparation"]
    E --> E3["Internship Guides"]
    
    F --> F1["LLM Applications"]
    F --> F2["LangChain Analysis"]
    F --> F3["FinRobot Framework"]
    
    G --> G1["Quant Libraries"]
    G --> G2["Trading Competitions"]
    G --> G3["Industry Events"]
```

Sources: Various file paths from the provided JSON structure

---

