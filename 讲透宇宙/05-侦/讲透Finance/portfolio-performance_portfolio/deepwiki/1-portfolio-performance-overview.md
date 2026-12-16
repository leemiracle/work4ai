<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 1 Portfolio Performance Overview · fetched 2026-11-12 -->

# Portfolio Performance Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF](name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.bootstrap/pom.xml](name.abuchen.portfolio.bootstrap/pom.xml)
- [name.abuchen.portfolio.feature/feature.xml](name.abuchen.portfolio.feature/feature.xml)
- [name.abuchen.portfolio.feature/pom.xml](name.abuchen.portfolio.feature/pom.xml)
- [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.tests/pom.xml](name.abuchen.portfolio.tests/pom.xml)
- [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui/pom.xml](name.abuchen.portfolio.ui/pom.xml)
- [name.abuchen.portfolio/META-INF/MANIFEST.MF](name.abuchen.portfolio/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio/pom.xml](name.abuchen.portfolio/pom.xml)
- [portfolio-app/pom.xml](portfolio-app/pom.xml)
- [portfolio-product/name.abuchen.portfolio.distro.product](portfolio-product/name.abuchen.portfolio.distro.product)
- [portfolio-product/name.abuchen.portfolio.p2.inf](portfolio-product/name.abuchen.portfolio.p2.inf)
- [portfolio-product/name.abuchen.portfolio.product](portfolio-product/name.abuchen.portfolio.product)
- [portfolio-product/pom.xml](portfolio-product/pom.xml)

</details>



Portfolio Performance is an open-source application designed for tracking and analyzing investment portfolios. It enables investors to manage their securities, accounts, and transactions while providing sophisticated performance calculation capabilities. This document provides a technical overview of the application's architecture, components, and core functionality.

For information about installing the application, see [Installation and Requirements](#1.1).

## System Architecture

Portfolio Performance follows a modular architecture based on Eclipse RCP (Rich Client Platform) and OSGi (Open Service Gateway Initiative). The application is structured into several key modules that work together to provide its functionality.

```mermaid
flowchart TD
    A["portfolio-app"] --> B["portfolio-target-definition"]
    A --> C["name.abuchen.portfolio.pdfbox1"]
    A --> D["name.abuchen.portfolio.pdfbox3"]
    A --> E["name.abuchen.portfolio (Core)"]
    A --> F["name.abuchen.portfolio.junit"]
    A --> G["name.abuchen.portfolio.tests"]
    A --> H["name.abuchen.portfolio.ui"]
    A --> I["name.abuchen.portfolio.ui.tests"]
    A --> J["name.abuchen.portfolio.feature"]
    A --> K["name.abuchen.portfolio.bootstrap"]
    A --> L["portfolio-product"]
    
    E --> C
    E --> D
    G --> E
    G --> F
    H --> E
    I --> H
    J --> E
    J --> H
    J --> K
    L --> J
```

**Module Structure**

- **Core Module (`name.abuchen.portfolio`)**: Contains the business logic, data model, and financial calculations.
- **UI Module (`name.abuchen.portfolio.ui`)**: Provides the user interface components, views, and interactions.
- **Bootstrap Module (`name.abuchen.portfolio.bootstrap`)**: Handles application startup and initialization.
- **PDF Modules (`pdfbox1` and `pdfbox3`)**: Support parsing bank statements and financial documents.
- **Testing Modules**: Support unit and integration testing.
- **Feature Module**: Defines the features for the Eclipse product.
- **Product Module**: Handles packaging and product configuration.

Each module is implemented as an OSGi bundle, allowing for modular development and deployment.

Sources: [portfolio-app/pom.xml:28-41](), [name.abuchen.portfolio/META-INF/MANIFEST.MF:1-83](), [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:1-131](), [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF:1-31]()

## Core Data Model

The application's functionality revolves around a central domain model that represents financial data structures:

```mermaid
classDiagram
    Client "1" --> "*" Security : securities
    Client "1" --> "*" Account : accounts
    Client "1" --> "*" Portfolio : portfolios
    Client "1" --> "*" Watchlist : watchlists
    Client "1" --> "*" Taxonomy : taxonomies
    Client "1" --> "*" Dashboard : dashboards
    Client "1" --> "*" InvestmentPlan : plans
    
    Portfolio "1" --> "1" Account : referenceAccount
    Portfolio "1" --> "*" PortfolioTransaction : transactions
    Account "1" --> "*" AccountTransaction : transactions
    
    PortfolioTransaction "1" --> "1" Security : security
    AccountTransaction "0..1" --> "1" Security : security
    
    Security "1" --> "*" SecurityPrice : prices
    Security "1" --> "0..1" LatestSecurityPrice : latestPrice
    
    class Client {
        String baseCurrency
        List~Security~ securities
        List~Account~ accounts
        List~Portfolio~ portfolios
    }
    
    class Security {
        String uuid
        String name
        String isin
        String tickerSymbol
        String currencyCode
        List~SecurityPrice~ prices
    }
    
    class Account {
        String uuid
        String name
        String currencyCode
        boolean isRetired
    }
    
    class Portfolio {
        String uuid
        String name
        Account referenceAccount
        boolean isRetired
    }
```

**Key Entity Relationships**

- The `Client` class serves as the root entity containing all financial data.
- A `Client` has multiple `Security` objects representing stocks, bonds, and other financial instruments.
- `Account` objects represent bank accounts and are associated with `AccountTransaction` objects.
- `Portfolio` objects represent investment accounts and are linked to a `referenceAccount` (for cash settlement).
- `PortfolioTransaction` objects (buys, sells) involve both a `Portfolio` and a `Security`.
- `SecurityPrice` objects store historical price data for securities.

This domain model follows a domain-driven design approach, with clearly defined aggregate roots and entities that closely match financial concepts.

Sources: [name.abuchen.portfolio/META-INF/MANIFEST.MF:7-29]()

## File Storage and Data Format

Portfolio Performance stores user data in XML files by default. These files contain all portfolio data including securities, accounts, transactions, and user preferences. In addition to XML, the application also supports a binary format for efficient storage.

Key aspects of the storage system:

- The XML format is designed to be human-readable and editable
- Files include configuration data like dashboard layouts and reporting periods
- Data is organized around the `Client` object as the root entity
- The latest version supports an alternative XML format using "id" attributes for references, which makes it easier for third-party programs to manipulate data

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:1-22]()

## User Interface Architecture

The user interface is built on Eclipse E4 and SWT (Standard Widget Toolkit). It follows a modular approach with different views for specific aspects of portfolio management.

```mermaid
flowchart TD
    Application["Application (E4 Application Model)"]
    Application --> Model["Model (name.abuchen.portfolio)"]
    Application --> UIComponents["UI Components (name.abuchen.portfolio.ui)"]
    
    UIComponents --> Views["Views"]
    UIComponents --> Dialogs["Dialogs"]
    UIComponents --> Charts["Charts & Visualization"]
    
    Views --> SecuritiesView["Securities View"]
    Views --> AccountsView["Accounts View"]
    Views --> PortfolioView["Portfolio View"]
    Views --> DashboardView["Dashboard"]
    Views --> PerformanceView["Performance View"]
    
    Charts --> SwtChart["SWTChart Library"]
    Charts --> CustomCharts["Custom Chart Components"]
```

**Key UI Components**

- **Views**: Specialized views for different aspects of portfolio management (securities, accounts, performance).
- **Dashboard**: Configurable widgets displaying portfolio information.
- **Charts**: Visualization components for price history, performance analysis, and asset allocation.
- **Dialogs**: Input forms for adding/editing securities, transactions, and other entities.

The UI is highly customizable, with support for light and dark themes and internationalization for multiple languages.

Sources: [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:1-131](), [name.abuchen.portfolio.feature/feature.xml:1-116](), [portfolio-product/name.abuchen.portfolio.product:1-94]()

## PDF Import System

One of the key features of Portfolio Performance is its ability to extract financial data from PDF bank statements and broker documents.

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFInputFile["PDF Input File"]
    PDFInputFile --> PDFExtractor["PDF Text Extractor"]
    PDFExtractor --> TextBlocks["Extracted Text Blocks"]
    TextBlocks --> DocumentMatchers["Document Type Matchers"]
    DocumentMatchers --> BankExtractors["Bank-Specific Extractors"]
    BankExtractors --> Transactions["Transaction Parsers"]
    Transactions --> ClientModel["Client Model"]
    
    subgraph BankTypes ["Bank Extractors"]
        TradeRepublic["TradeRepublicExtractor"]
        Comdirect["ComdirectExtractor"]
        DKB["DKBExtractor"]
        Degiro["DegiroExtractor"]
        Others["Other Banks..."]
    end
    
    BankExtractors --> BankTypes
    
    subgraph TransactionTypes ["Transaction Types"]
        BuySell["BuySellEntry"]
        Dividends["DividendEntry"]
        Deposit["DepositEntry"]
        Interest["InterestEntry"]
        Fee["FeeEntry"]
    end
    
    Transactions --> TransactionTypes
```

**PDF Import Process**

1. PDF documents are processed to extract text content
2. The text is analyzed to determine the document type and issuing bank
3. Bank-specific extractors parse the text to identify transactions
4. Parsed transactions are converted to model objects (buys, sells, dividends, etc.)
5. The transactions are added to the client model

The system supports numerous banks and brokers, with specialized extractors for each institution's document format.

Sources: [name.abuchen.portfolio/META-INF/MANIFEST.MF:9-14]()

## Performance Calculation

Portfolio Performance provides sophisticated performance calculation capabilities, including time-weighted rate of return and internal rate of return calculations.

**Key Calculation Features**

- Time-weighted rate of return (TWRR) for measuring portfolio performance
- Internal rate of return (IRR) for measuring the actual investor experience
- Performance attribution by security, sector, or asset class
- Return/volatility charts for risk assessment
- Benchmark comparison functionality
- Calculation of realized and unrealized capital gains
- Multiple methodologies for cost basis calculation (FIFO, LIFO, moving average)

The performance calculation system uses snapshot classes to capture the portfolio state at specific points in time, allowing for accurate period-based performance analysis.

Sources: [name.abuchen.portfolio/META-INF/MANIFEST.MF:23-27]()

## Quote Data Retrieval

Portfolio Performance can retrieve security price data from various online sources to keep portfolio valuations up-to-date.

```mermaid
flowchart TD
    Application["Portfolio Application"] --> QuoteProviders["Quote Providers"]
    
    QuoteProviders --> YahooFinance["Yahoo Finance Provider"]
    QuoteProviders --> AlphaVantage["AlphaVantage Provider"]
    QuoteProviders --> PortfolioReport["Portfolio Report"]
    QuoteProviders --> FinnHub["FinnHub Provider"]
    QuoteProviders --> CoinGecko["CoinGecko (Crypto)"]
    QuoteProviders --> JSONFeed["JSON Feed Provider"]
    QuoteProviders --> ECB["ECB (Exchange Rates)"]
    QuoteProviders --> TwelveData["TwelveData Provider"]
    QuoteProviders --> MutualFundAPI["Mutual Fund API"]
    
    QuoteProviders --> QuoteFactory["QuoteFactory"]
    QuoteFactory --> SecurityPrices["Security Prices"]
    SecurityPrices --> ClientModel["Client Model"]
```

**Quote Provider System**

- Multiple providers support different types of securities (stocks, bonds, ETFs, cryptocurrencies)
- Exchange rate data for currency conversion
- Historical prices for performance calculation
- Latest prices for current portfolio valuation
- Cache system to reduce API calls and adhere to rate limits
- Configurable for API keys and user credentials where required

The quote provider system is extensible, allowing for the addition of new data sources as needed.

Sources: [name.abuchen.portfolio/META-INF/MANIFEST.MF:22]()

## Multi-Platform Support

Portfolio Performance is designed to run on multiple operating systems and hardware architectures.

| Platform | Architectures | Notes |
|----------|---------------|-------|
| Windows  | x86_64, aarch64 | Windows installer available |
| macOS    | x86_64, aarch64 | Native app bundle (.app) |
| Linux    | x86_64, aarch64 | GTK-based UI |

The application requires Java 21 or later to run, with bundled JRE options available in the distributed packages.

Sources: [portfolio-app/pom.xml:101-131](), [portfolio-product/name.abuchen.portfolio.product:10-17](), [portfolio-product/pom.xml:1-498]()

## Internationalization

Portfolio Performance supports multiple languages through a comprehensive internationalization system.

- UI translations for German, English, Spanish, French, Italian, Dutch, Portuguese, Chinese, Russian, Czech, Slovak, Polish, Danish, and Turkish
- Language-specific date and number formatting
- Regional settings for currency display
- Trading calendar support for different stock exchanges worldwide

The internationalization is implemented using Eclipse's translation features, with resource bundles for each supported language.

Sources: [portfolio-product/name.abuchen.portfolio.product:46-60](), [portfolio-product/name.abuchen.portfolio.p2.inf:112]()

## Build and Packaging System

Portfolio Performance uses Maven with Eclipse Tycho for building and packaging the application.

```mermaid
flowchart TD
    MavenBuild["Maven Build"] --> Tycho["Tycho Build"]
    Tycho --> TargetPlatform["Target Platform Definition"]
    Tycho --> Product["E4 Product Build"]
    
    Product --> WindowsExe["Windows Executable"]
    Product --> MacApp["macOS Application"]
    Product --> LinuxPackage["Linux Package"]
    
    WindowsExe --> Installer["Windows Installer"]
    MacApp --> DMG["macOS DMG"]
    
    subgraph Signing ["Code Signing"]
        WindowsSigning["Windows Code Signing"]
        MacSigning["macOS Code Signing"]
    end
    
    Installer --> WindowsSigning
    DMG --> MacSigning
```

**Build System Features**

- Eclipse Tycho for OSGi bundle and product building
- Cross-platform build support
- Code signing for Windows and macOS packages
- Automated tests using JUnit
- Continuous integration with SonarCloud
- Release management with version control

The build system produces native application packages for all supported platforms, including installers for Windows and DMG files for macOS.

Sources: [portfolio-app/pom.xml:51-496](), [portfolio-product/pom.xml:22-493]()

## Summary

Portfolio Performance is a sophisticated financial portfolio management application with a modular architecture, comprehensive data model, and powerful features for managing and analyzing investment portfolios. Its core strengths include:

- Detailed tracking of securities, accounts, and transactions
- Sophisticated performance calculations
- PDF import for automated data extraction
- Extensible quote provider system
- Cross-platform support
- Rich visualization and reporting capabilities

The application is actively developed and maintained, with regular updates and an active user community.

---

