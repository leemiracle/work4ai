# Page: Portfolio Performance Overview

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

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [portfolio-product/name.abuchen.portfolio.distro.product](portfolio-product/name.abuchen.portfolio.distro.product)
- [portfolio-product/name.abuchen.portfolio.p2.inf](portfolio-product/name.abuchen.portfolio.p2.inf)

</details>



This page documents the system requirements and installation process for Portfolio Performance. For information about release history and version features, see [Release History](#1.2).

## System Requirements

Portfolio Performance is a cross-platform application built on the Eclipse RCP framework that runs on Windows, macOS, and Linux systems.

### Hardware Requirements

Portfolio Performance has modest hardware requirements:

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| Processor | 1 GHz dual-core   | 2 GHz quad-core or better |
| Memory    | 1 GB RAM          | 2 GB RAM or more |
| Disk Space| 250 MB            | 500 MB + space for data files |
| Display   | 1024×768          | 1920×1080 or higher |

Sources: [portfolio-product/name.abuchen.portfolio.distro.product:11-12]()

### Java Requirements

Portfolio Performance requires Java to run, but this is bundled with the application, so you don't need to install Java separately. The bundled version is:

- Java 21 (as of version 0.76.2)

The application is configured with the following JVM settings:
- Minimum heap size: 512 MB
- Maximum heap size: 1 GB
- G1 Garbage Collector enabled
- String deduplication enabled

Sources: [portfolio-product/name.abuchen.portfolio.distro.product:11-12](), [portfolio-product/name.abuchen.portfolio.distro.product:68](), [portfolio-product/name.abuchen.portfolio.distro.product:83]()

### Operating System Requirements

| Operating System | Minimum Version | Notes |
|------------------|-----------------|-------|
| Windows          | Windows 8.1 and above | Windows 7 is no longer supported since Eclipse framework updates |
| macOS            | macOS 10.14 (Mojave) and above | macOS High Sierra (10.13) and lower are no longer supported |
| Linux            | Most modern distributions with GTK3 | Ubuntu 18.04 LTS and newer are known to work well |

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:6-11]()

## Application Architecture Overview

The following diagram illustrates how Portfolio Performance is installed and executed on the user's system:

```mermaid
flowchart TD
    subgraph "User's System"
        Installation["Installation Package"]
        PortfolioApp["Portfolio Performance Application"]
        DataFiles["User Data Files (.xml)"]
        WorkspaceDir["Workspace Directory"]
        
        Installation --> PortfolioApp
        PortfolioApp --> DataFiles
        PortfolioApp --> WorkspaceDir
    end
    
    subgraph "Bundled Components"
        JavaRuntime["Bundled Java Runtime (Zulu JRE)"]
        EclipseRCP["Eclipse RCP Framework"]
        PPFeatures["Portfolio Performance Features"]
        
        JavaRuntime --> EclipseRCP
        EclipseRCP --> PPFeatures
    end
    
    PortfolioApp --> JavaRuntime
```

Sources: [portfolio-product/name.abuchen.portfolio.distro.product:40-68]()

## Installation Process

### Default Installation Locations

Portfolio Performance uses these default locations for its workspace and data:

```mermaid
flowchart LR
    subgraph "Default Workspace Locations"
        Win["Windows: %LOCALAPPDATA%\PortfolioPerformance\workspace"]
        Mac["macOS: ~/Library/Application Support/name.abuchen.portfolio.product/workspace"]
        Linux["Linux: ~/.PortfolioPerformance/workspace"]
    end
```

Sources: [portfolio-product/name.abuchen.portfolio.distro.product:80-82]()

### Windows Installation

1. Download the installer from the [official website](https://www.portfolio-performance.info/en/)
2. Run the installer executable (PortfolioPerformance-x.xx.x-setup.exe)
3. Follow the installation wizard
4. The application creates its workspace in `%LOCALAPPDATA%\PortfolioPerformance\workspace`

### macOS Installation

1. Download the DMG file from the [official website](https://www.portfolio-performance.info/en/)
2. Open the DMG file and drag the Portfolio Performance application to your Applications folder
3. The application creates its workspace in `~/Library/Application Support/name.abuchen.portfolio.product/workspace`

**Note:** For macOS, the application requires the `-XstartOnFirstThread` JVM argument and has specific settings for handling small fonts.

Sources: [portfolio-product/name.abuchen.portfolio.distro.product:15-16]()

### Linux Installation

1. Download the tar.gz archive from the [official website](https://www.portfolio-performance.info/en/)
2. Extract the archive to your preferred location
3. Run the PortfolioPerformance executable file from the extracted directory
4. The application creates its workspace in `~/.PortfolioPerformance/workspace`

**Note:** For Linux, the application has a specific JVM setting `-Djdk.gtk.version=3` to ensure proper GTK integration.

Sources: [portfolio-product/name.abuchen.portfolio.distro.product:13-14]()

## Update Mechanism

Portfolio Performance includes an integrated update mechanism that allows you to keep your application up to date without reinstalling.

### Automatic Updates

The application will periodically check for updates. When an update is available:

1. You'll receive a notification
2. You can choose to download and install the update
3. The application will restart after the update is applied

### Manual Updates

To manually check for updates:

1. Open Portfolio Performance
2. Go to Help → Check for Updates
3. If updates are available, follow the prompts to install them

**Note:** Some major updates might require a manual download and reinstallation rather than using the built-in update feature, particularly for macOS.

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:4-11]()

## Troubleshooting Installation Issues

### Windows-Specific Issues

- If updating fails, you may need to run Portfolio Performance as administrator, especially if you've installed it in the Program Files directory
- In some cases, you might need to restart the application twice after an update

### macOS-Specific Issues

- Online updates for macOS might not be supported for certain versions due to structural changes in the file organization
- If you encounter issues with the update, download the latest version from the official website

### Common Issues

- If the application doesn't start after an update, try starting it again
- If you still encounter issues, check that your operating system meets the minimum requirements
- For update issues, you may need to download the latest version from the website and perform a clean installation

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:8-11]()

---

# Page: Release History

# Release History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [portfolio-product/name.abuchen.portfolio.p2.inf](portfolio-product/name.abuchen.portfolio.p2.inf)
- [portfolio-target-definition/pom.xml](portfolio-target-definition/pom.xml)

</details>



This page documents the version history of Portfolio Performance, including major framework upgrades, feature additions, and improvements over time. It serves as a chronological record of the application's evolution from version 0.60.0 to the current version.

## Version Numbering Scheme

Portfolio Performance follows a version numbering scheme of `major.minor.patch`:
- **Major versions (0.x.0)**: Significant changes, often including framework updates
- **Minor versions (0.xx.y)**: Feature additions and substantial improvements
- **Patch versions (0.xx.y)**: Bug fixes and smaller enhancements

The current development version can be found in the project POM file as [portfolio-target-definition/pom.xml:10]().

## Framework Evolution Timeline

The application has undergone several significant framework upgrades that form the backbone of its evolution.

```mermaid
timeline
    title "Major Framework Upgrades"
    section Java & Eclipse Updates
        0.61.0 (2022): "Java 17 + Eclipse 2022-12"
        0.64.0 (2023): "Eclipse 2023-06"
        0.67.0 (2023): "Eclipse 4.30 (2023-12)"
        0.72.0 (2024): "Java 21 + Eclipse 2024-09"
        0.73.0 (2024): "Eclipse 2024-12"
        0.74.0 (2024): "PDFBox library update"
```

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

## Key Feature Evolution

Portfolio Performance has added numerous features across different domains. The diagram below shows the evolution of major feature categories:

```mermaid
graph LR
    A["Portfolio Performance"]
    
    B["Core Financial Features"]
    C["Data Import Capabilities"]
    D["Visualization"]
    E["Performance Metrics"]
    F["Data Management"]
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    B1["Multi-currency support (0.60+)"]
    B2["Investment plans (0.63+)"]
    B3["Moving average cost basis (0.75+)"]
    
    C1["PDF bank statement import (0.60+)"]
    C2["CSV import improvements (0.62+)"]
    C3["Bank-specific extractors (continuous)"]
    
    D1["Dashboard & pie charts (0.60+)"]
    D2["Heatmaps (0.62+)"]
    D3["Earnings visualization (0.63+)"]
    D4["Drawdown charts (0.70+)"]
    
    E1["IRR calculation (0.60+)"]
    E2["Sharpe Ratio (0.69+)"]
    E3["Derived metrics (0.70+)"]
    
    F1["Filter configurations (0.64+)"]
    F2["Securities management (0.65+)"]
    F3["XML format with ID attributes (0.70+)"]
    
    B --> B1
    B --> B2
    B --> B3
    
    C --> C1
    C --> C2
    C --> C3
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    
    E --> E1
    E --> E2
    E --> E3
    
    F --> F1
    F --> F2
    F --> F3
```

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

## PDF Import System Evolution

One of the most actively developed features has been the PDF import system, with regular additions of support for new financial institutions:

```mermaid
graph TD
    PDFImporter["PDF Import System"]
    
    EarlyBanks["Early Supported Banks (0.60-0.63)"]
    MidBanks["Mid-Period Additions (0.64-0.69)"]
    RecentBanks["Recent Additions (0.70-0.76)"]
    
    PDFImporter --> EarlyBanks
    PDFImporter --> MidBanks
    PDFImporter --> RecentBanks
    
    EarlyBanks --> EB1["ING DiBa"]
    EarlyBanks --> EB2["Baader Bank"]
    EarlyBanks --> EB3["TradeRepublic"]
    EarlyBanks --> EB4["Consorsbank"]
    EarlyBanks --> EB5["DKB"]
    
    MidBanks --> MB1["Swissquote"]
    MidBanks --> MB2["LGT Bank"]
    MidBanks --> MB3["Vanguard"]
    MidBanks --> MB4["Bondora"]
    MidBanks --> MB5["Merkur PrivatBank"]
    
    RecentBanks --> RB1["ABN AMRO Group"]
    RecentBanks --> RB2["C24 Bank"]
    RecentBanks --> RB3["Saxo Bank"]
    RecentBanks --> RB4["E*TRADE Securities"]
    RecentBanks --> RB5["Bourso Bank"]
```

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

## Chronological Release History

### Recent Major Releases (0.70.0 - 0.76.x)

| Version | Release Date | Key Features |
|---------|--------------|--------------|
| 0.76.x  | 2024         | Treemap coloring by performance/category, Rebalancing dashboard widgets, TwelveData subscription support |
| 0.75.0  | 2024         | Moving average for capital gains, New security search dialog, Turkish translation |
| 0.74.0  | 2024         | Updated PDFBox library, Security events widget, US trading calendar updates |
| 0.73.0  | 2024         | Eclipse 2024-12, Additional derived data series, Price range indicator, Windows ARM support |
| 0.72.0  | 2024         | Java 21, Eclipse 2024-09, Weekly/bi-weekly investment plans, New colorblind-friendly themes |
| 0.71.0  | 2024         | Summary row in Securities performance view, KFintech PDF importer, India's First Free Mutual Fund API |
| 0.70.0  | 2023         | Drawdown chart, Derived metrics dashboard, Alternative XML format with ID attributes |

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

### Middle-Period Releases (0.65.0 - 0.69.x)

| Version | Release Date | Key Features |
|---------|--------------|--------------|
| 0.69.0  | 2023         | Cryptocurrency support in Portfolio Report, Security account charts, Sharpe Ratio widget |
| 0.68.0  | 2023         | Stacked area chart for category values, Simplified CSV number format definition |
| 0.67.0  | 2023         | Eclipse 4.30 (2023-12), 'Taxes' data series, Expanded PDF importer support |
| 0.66.0  | 2023         | Improved chart tooltips, Transparency in Windows icons, Account transaction requirements |
| 0.65.0  | 2023         | Historical price suggestions, Security matching during import, Earnings by taxonomy chart |

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

### Early Releases (0.60.0 - 0.64.x)

| Version | Release Date | Key Features |
|---------|--------------|--------------|
| 0.64.0  | 2023         | Eclipse 2023-06, Annual earnings overview, Improved tooltips for earnings |
| 0.63.0  | 2022         | Earnings analysis widgets, Optional percentage axis in price chart |
| 0.62.0  | 2022         | Performance widget improvements, Extended account transaction columns, JSON quote provider configuration |
| 0.61.0  | 2022         | Java 17, Eclipse 2022-12, Chinese translation, Detailed transaction filters |
| 0.60.0  | 2021         | Pie charts on dashboard, Trading calendar updates, PDF importer improvements |

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

## Language Support Evolution

The application has expanded its international reach by adding support for multiple languages over time:

| Version | Added Language |
|---------|---------------|
| 0.61.0  | Chinese       |
| 0.61.1  | Danish        |
| 0.65.2  | Traditional Chinese, Brazilian Portuguese |
| 0.75.0  | Turkish       |

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

## Notable Technical Improvements

### Performance and Architecture Improvements

| Version | Improvement |
|---------|-------------|
| 0.69.1  | Performance improvements for 'Statement of Assets' with many columns |
| 0.70.0  | Alternative XML format that uses "id" attributes for references |
| 0.61.3  | Fixed issues with file locking on network drives |
| 0.65.4  | Eclipse Framework update to version 4.29 |
| 0.68.0  | Simplified "Save" and "Save as" options |

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

### Data Analysis and Visualization

| Version | Feature |
|---------|---------|
| 0.62.0  | Performance widget shows top/bottom 5 positions in tooltip |
| 0.64.2  | MACD indicator in price charts, Measurement Tool for distance analysis |
| 0.68.0  | Stacked area chart with valuation of individual taxonomy categories |
| 0.70.0  | Drawdown chart for the dashboard |
| 0.76.0  | Treemap coloring based on performance or category |

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

## Compatibility Notes

Some versions have special compatibility requirements or migration notes:

- **Version 0.61.0**: Required Java 17, may have needed two attempts to start after update
- **Version 0.64.0**: Special notes for Windows users about administrator rights
- **Version 0.72.0**: Java 21 update, may have required restart after update
- **Version 0.73.0**: No longer supported macOS High Sierra or Windows 7

Sources: [portfolio-product/name.abuchen.portfolio.p2.inf:5-13]()

## Future Development

The current development version is 0.76.3-SNAPSHOT as shown in the project's pom.xml file. The application continues to evolve with regular updates to:

1. Add support for more financial institutions in the PDF importer
2. Enhance visualization and analysis capabilities
3. Keep pace with technology updates (Java, Eclipse framework)
4. Improve performance for larger portfolios
5. Add new financial metrics and analysis tools

Sources: [portfolio-target-definition/pom.xml:7-12]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.bootstrap/Application.e4xmi](name.abuchen.portfolio.bootstrap/Application.e4xmi)
- [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF](name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties)
- [name.abuchen.portfolio.bootstrap/pom.xml](name.abuchen.portfolio.bootstrap/pom.xml)
- [name.abuchen.portfolio.feature/feature.xml](name.abuchen.portfolio.feature/feature.xml)
- [name.abuchen.portfolio.feature/pom.xml](name.abuchen.portfolio.feature/pom.xml)
- [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.tests/pom.xml](name.abuchen.portfolio.tests/pom.xml)
- [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui/pom.xml](name.abuchen.portfolio.ui/pom.xml)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java)
- [name.abuchen.portfolio/META-INF/MANIFEST.MF](name.abuchen.portfolio/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio/pom.xml](name.abuchen.portfolio/pom.xml)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java)
- [portfolio-app/pom.xml](portfolio-app/pom.xml)
- [portfolio-product/name.abuchen.portfolio.product](portfolio-product/name.abuchen.portfolio.product)
- [portfolio-product/pom.xml](portfolio-product/pom.xml)

</details>



This page provides an overview of the Portfolio Performance application's architecture, including its module structure, build system, core components, and key subsystems. The architecture documentation helps developers understand how the various parts of the system work together to provide portfolio tracking and analysis functionality.

For details about the Core Data Model (Client, Securities, Transactions), see [Core Data Model](#3). For information about the User Interface components, see [User Interface](#4).

## Overall Architecture

Portfolio Performance is built as an Eclipse RCP (Rich Client Platform) application using the Eclipse E4 platform. It follows a modular architecture with clear separation of concerns:

```mermaid
flowchart TD
    subgraph "Eclipse RCP Foundation"
        RCP["Eclipse RCP/E4"]
        OSGI["OSGi Framework"]
        SWT["SWT/JFace UI"]
    end
    
    subgraph "Core Application"
        CORE["name.abuchen.portfolio\n(Business Logic)"]
        UI["name.abuchen.portfolio.ui\n(User Interface)"]
        BOOTSTRAP["name.abuchen.portfolio.bootstrap\n(Application Startup)"]
        PDF1["name.abuchen.portfolio.pdfbox1\n(PDF Support)"]
        PDF3["name.abuchen.portfolio.pdfbox3\n(PDF Support)"]
    end
    
    subgraph "Build & Packaging"
        FEATURE["name.abuchen.portfolio.feature"]
        PRODUCT["portfolio-product"]
    end
    
    subgraph "Testing"
        TESTS["name.abuchen.portfolio.tests"]
        UITESTS["name.abuchen.portfolio.ui.tests"]
        JUNIT["name.abuchen.portfolio.junit"]
    end
    
    BOOTSTRAP --> RCP
    BOOTSTRAP --> CORE
    BOOTSTRAP --> UI
    
    UI --> CORE
    UI --> SWT
    
    CORE --> PDF1
    CORE --> PDF3
    
    FEATURE --> CORE
    FEATURE --> UI
    FEATURE --> BOOTSTRAP
    
    PRODUCT --> FEATURE
    
    TESTS --> CORE
    TESTS --> JUNIT
    UITESTS --> UI
    
    RCP --> OSGI
    RCP --> SWT
```

The architecture follows these key principles:
- **Modularity**: Distinct modules with well-defined responsibilities
- **OSGi-based**: Components are OSGi bundles with clear dependencies
- **Eclipse E4**: Modern Eclipse application model with dependency injection
- **Domain-driven design**: Core business entities reflect financial domain concepts

Sources: [portfolio-app/pom.xml:29-41](), [name.abuchen.portfolio/META-INF/MANIFEST.MF:4-29](), [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:4-8](), [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF:4-29]()

## Module Structure

Portfolio Performance consists of the following key modules:

| Module | Description | Role |
|--------|-------------|------|
| `name.abuchen.portfolio` | Core module | Contains business logic, data model, and financial calculations |
| `name.abuchen.portfolio.ui` | UI module | Contains UI components, views, and Eclipse E4 integration |
| `name.abuchen.portfolio.bootstrap` | Bootstrap module | Handles application startup and configuration |
| `name.abuchen.portfolio.pdfbox1` | PDFBox 1.x integration | Support for older PDF format handling |
| `name.abuchen.portfolio.pdfbox3` | PDFBox 3.x integration | Support for newer PDF format handling |
| `name.abuchen.portfolio.feature` | Feature definition | Eclipse feature for bundling the application |
| `portfolio-product` | Product definition | Eclipse product configuration and packaging |
| `name.abuchen.portfolio.tests` | Core tests | Unit and integration tests for core module |
| `name.abuchen.portfolio.ui.tests` | UI tests | Tests for UI components |
| `name.abuchen.portfolio.junit` | JUnit utilities | Testing utilities and frameworks |

The modular architecture allows for separation of concerns and independent development of different parts of the application.

Sources: [portfolio-app/pom.xml:29-41](), [portfolio-product/name.abuchen.portfolio.product:41-68](), [name.abuchen.portfolio.feature/feature.xml:22-115]()

## Build System

Portfolio Performance uses Maven with Eclipse Tycho for building. Tycho is a set of Maven plugins that integrate Maven with OSGi and Eclipse RCP development.

```mermaid
flowchart TD
    subgraph "Build System"
        MVN["Maven"]
        TYCHO["Eclipse Tycho"]
        POM["portfolio-app/pom.xml\n(Parent POM)"]
        TARGET["portfolio-target-definition\n(Target Platform)"]
    end
    
    subgraph "Build Artifacts"
        BINARY["Binary Artifacts\n(JAR, OSGi Bundles)"]
        PRODUCT_ARTIFACT["Product Artifacts\n(Installers, Packages)"]
    end
    
    subgraph "Platforms"
        WIN["Windows"]
        MAC["macOS"]
        LINUX["Linux"]
    end
    
    MVN --> TYCHO
    POM --> MVN
    TARGET --> TYCHO
    
    TYCHO --> BINARY
    BINARY --> PRODUCT_ARTIFACT
    
    PRODUCT_ARTIFACT --> WIN
    PRODUCT_ARTIFACT --> MAC
    PRODUCT_ARTIFACT --> LINUX
```

Key build system components:
- **Parent POM**: `portfolio-app/pom.xml` defines common configuration
- **Target Platform**: Defines Eclipse dependencies and versions
- **Tycho Plugins**: Build OSGi bundles and Eclipse applications
- **Product Configuration**: `portfolio-product/name.abuchen.portfolio.product` defines the final application

Maven and Tycho handle dependency management, compilation, testing, and packaging for multiple platforms including Windows, macOS, and Linux, with support for both x86_64 and aarch64 architectures.

Sources: [portfolio-app/pom.xml:51-497](), [portfolio-product/pom.xml:21-196](), [portfolio-product/name.abuchen.portfolio.product:1-94]()

## Application Startup Flow

The application startup process follows the Eclipse E4 lifecycle:

```mermaid
sequenceDiagram
    participant Launcher as "Eclipse Launcher"
    participant OSGi as "OSGi Framework"
    participant Bootstrap as "name.abuchen.portfolio.bootstrap"
    participant E4 as "E4 Application Model"
    participant UI as "name.abuchen.portfolio.ui"
    participant Core as "name.abuchen.portfolio"
    
    Launcher->>OSGi: Start OSGi framework
    OSGi->>Bootstrap: Activate bootstrap bundle
    Bootstrap->>E4: Load Application.e4xmi
    E4->>UI: Create main window
    UI->>Core: Initialize client model
    E4->>UI: Show welcome part
```

The application is defined in `Application.e4xmi`, which contains:
- Main window definition
- Menu structure
- Command handlers
- Initial perspectives and parts

The Bootstrap module bridges the Eclipse E4 application model with the Portfolio Performance specific components. It establishes the main application window and initializes key services.

Sources: [name.abuchen.portfolio.bootstrap/Application.e4xmi:1-20](), [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF:10-29]()

## PDF Import Architecture

The PDF import system is a sophisticated subsystem for extracting financial data from bank statements and other PDF documents.

```mermaid
flowchart TD
    subgraph "PDF Import System"
        PDF["PDF Document"]
        PDFText["Extracted Text"]
        EXTRACTOR["AbstractPDFExtractor"]
        BANK_EXT["Bank-Specific Extractors"]
        ITEMS["Extracted Items"]
        ACTIONS["Import Actions\n(Validation)"]
        CLIENT["Client Model"]
    end
    
    subgraph "Bank Extractors"
        TRADE_REP["TradeRepublicExtractor"]
        DKB["DKBExtractor"]
        ING["INGExtractor"]
        COMDIRECT["ComdirectExtractor"]
        OTHER["..."]
    end
    
    subgraph "Item Types"
        BUY_SELL["BuySellEntry"]
        ACC_TX["AccountTransaction"]
        PORT_TX["PortfolioTransaction"]
        SECURITY["SecurityItem"]
    end
    
    PDF --> PDFText
    PDFText --> EXTRACTOR
    EXTRACTOR --> BANK_EXT
    
    BANK_EXT --> TRADE_REP
    BANK_EXT --> DKB
    BANK_EXT --> ING
    BANK_EXT --> COMDIRECT
    BANK_EXT --> OTHER
    
    BANK_EXT --> ITEMS
    
    ITEMS --> BUY_SELL
    ITEMS --> ACC_TX
    ITEMS --> PORT_TX
    ITEMS --> SECURITY
    
    ITEMS --> ACTIONS
    ACTIONS --> CLIENT
```

The PDF import process involves:
1. Converting PDF to text
2. Using bank-specific extractors to parse the text
3. Extracting financial transactions and securities
4. Validating the extracted items
5. Importing into the client model

The system is extensible with a plugin architecture for supporting different bank formats and document types. The `name.abuchen.portfolio.datatransfer` package contains the core extraction framework, while bank-specific extractors are implemented in the `name.abuchen.portfolio.datatransfer.pdf` package.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java:1-184](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java:1-150](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java:1-197](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java:1-125]()

## Internationalization

Portfolio Performance has robust internationalization support with translations for multiple languages:

```mermaid
flowchart TD
    subgraph "Internationalization Framework"
        MSG["Messages Classes"]
        PROP["Properties Files"]
        E4_TRANS["E4 Translation Service"]
    end
    
    subgraph "Language Support"
        EN["English (Default)"]
        DE["German"]
        ES["Spanish"]
        NL["Dutch"]
        FR["French"]
        IT["Italian"]
        RU["Russian"]
        ZH["Chinese"]
        OTHER_LANG["Other Languages"]
    end
    
    PROP --> EN
    PROP --> DE
    PROP --> ES
    PROP --> NL
    PROP --> FR
    PROP --> IT
    PROP --> RU
    PROP --> ZH
    PROP --> OTHER_LANG
    
    MSG --> PROP
    E4_TRANS --> PROP
```

The application uses standard Java resource bundles for internationalization, with language-specific properties files containing translations. The Eclipse E4 platform's translation service is used to manage localization.

Key internationalization files:
- `bundle.properties` - Default (English) strings
- `bundle_de.properties` - German translations
- `bundle_es.properties` - Spanish translations
- And so on for other supported languages

Sources: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties:1-100](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties:1-93](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties:1-87](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties:1-86](), [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties:1-87]()

## Cross-Platform Support

Portfolio Performance provides native support for multiple operating systems and architectures:

```mermaid
flowchart TD
    subgraph "Cross-Platform Architecture"
        CORE["Core Application\n(Java/OSGi)"]
        UI["SWT UI Layer"]
        OS_BRIDGES["OS-Specific Bridges"]
    end
    
    subgraph "Operating Systems"
        WIN["Windows"]
        MAC["macOS"]
        LINUX["Linux"]
    end
    
    subgraph "CPU Architectures"
        X86_64["x86_64"]
        AARCH64["aarch64 (ARM64)"]
    end
    
    CORE --> UI
    UI --> OS_BRIDGES
    
    OS_BRIDGES --> WIN
    OS_BRIDGES --> MAC
    OS_BRIDGES --> LINUX
    
    WIN --> X86_64
    WIN --> AARCH64
    MAC --> X86_64
    MAC --> AARCH64
    LINUX --> X86_64
    LINUX --> AARCH64
```

The application uses:
- Java for cross-platform compatibility
- SWT (Standard Widget Toolkit) for native UI components
- OS-specific packaging (DMG for macOS, EXE for Windows, etc.)
- Platform-specific integrations where needed

The build system produces packages for Windows, macOS, and Linux on both x86_64 and aarch64 architectures.

Sources: [portfolio-app/pom.xml:101-133](), [portfolio-product/pom.xml:130-196]()

## Summary

Portfolio Performance has a well-structured architecture following modern application design principles:

1. **Modular Design**: Clear separation between core business logic, UI, and application bootstrap
2. **Eclipse RCP Foundation**: Built on the Eclipse E4 platform for rich client applications
3. **Extensible Import System**: Sophisticated PDF processing for financial document import
4. **Cross-Platform**: Support for multiple operating systems and architectures
5. **Internationalized**: Translations for multiple languages

This architecture allows for maintainability, extensibility, and a good user experience across different platforms.

---

# Page: Module Structure

# Module Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF](name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.bootstrap/pom.xml](name.abuchen.portfolio.bootstrap/pom.xml)
- [name.abuchen.portfolio.feature/feature.xml](name.abuchen.portfolio.feature/feature.xml)
- [name.abuchen.portfolio.feature/pom.xml](name.abuchen.portfolio.feature/pom.xml)
- [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.tests/pom.xml](name.abuchen.portfolio.tests/pom.xml)
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui.tests/pom.xml](name.abuchen.portfolio.ui.tests/pom.xml)
- [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui/pom.xml](name.abuchen.portfolio.ui/pom.xml)
- [name.abuchen.portfolio/META-INF/MANIFEST.MF](name.abuchen.portfolio/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio/pom.xml](name.abuchen.portfolio/pom.xml)
- [portfolio-app/pom.xml](portfolio-app/pom.xml)
- [portfolio-product/name.abuchen.portfolio.product](portfolio-product/name.abuchen.portfolio.product)
- [portfolio-product/pom.xml](portfolio-product/pom.xml)

</details>



This document provides a detailed overview of the modules that make up the Portfolio Performance application, their responsibilities, and their relationships with each other. For information about the higher-level architecture, see [Architecture](#2). For details about the build system that assembles these modules, see [Build System](#2.2).

## Overview

Portfolio Performance follows a modular architecture based on OSGi (Open Service Gateway initiative) principles. The application is built using Eclipse plugins and features, allowing for a clean separation of concerns and well-defined interfaces between components.

```mermaid
graph TD
    subgraph "Core Modules"
        core["name.abuchen.portfolio<br>Core Business Logic"]
        ui["name.abuchen.portfolio.ui<br>User Interface"]
        bootstrap["name.abuchen.portfolio.bootstrap<br>Application Bootstrap"]
    end
    
    subgraph "Support Modules"
        pdf1["name.abuchen.portfolio.pdfbox1<br>PDF Processing (Legacy)"]
        pdf3["name.abuchen.portfolio.pdfbox3<br>PDF Processing (Modern)"]
    end
    
    subgraph "Testing Modules"
        junit["name.abuchen.portfolio.junit<br>Test Utilities"]
        coreTests["name.abuchen.portfolio.tests<br>Core Tests"]
        uiTests["name.abuchen.portfolio.ui.tests<br>UI Tests"]
    end
    
    subgraph "Packaging Modules"
        feature["name.abuchen.portfolio.feature<br>Eclipse Feature Definition"]
        product["portfolio-product<br>Product Packaging"]
        target["portfolio-target-definition<br>Target Platform Definition"]
    end
    
    core --> pdf1
    core --> pdf3
    ui --> core
    bootstrap --> ui
    feature --> core
    feature --> ui
    feature --> bootstrap
    feature --> pdf1
    feature --> pdf3
    product --> feature
    coreTests --> core
    coreTests --> junit
    uiTests --> ui
    uiTests --> junit
```

Sources: [portfolio-app/pom.xml:29-41](), [name.abuchen.portfolio.feature/feature.xml:22-55](), [portfolio-product/name.abuchen.portfolio.product:40-68]()

## Core Modules

Portfolio Performance is composed of three main core modules that form the foundation of the application:

### Core Module (name.abuchen.portfolio)

The core module contains the domain model, business logic, and services that make up the fundamental functionality of Portfolio Performance. It is designed to be UI-agnostic, allowing the business logic to be used independently of how it's presented to the user.

Key responsibilities:
- Financial data model (Client, Security, Account, Portfolio)
- Transaction processing
- Performance calculations
- Data import/export
- Market data retrieval
- PDF data extraction

Package structure:
- `name.abuchen.portfolio` - Core classes
- `name.abuchen.portfolio.model` - Domain model
- `name.abuchen.portfolio.money` - Money handling
- `name.abuchen.portfolio.snapshot` - Performance calculation
- `name.abuchen.portfolio.datatransfer` - Import/export functionality
- `name.abuchen.portfolio.online` - Online data retrieval

Sources: [name.abuchen.portfolio/META-INF/MANIFEST.MF:7-29](), [name.abuchen.portfolio/pom.xml:14-15]()

### UI Module (name.abuchen.portfolio.ui)

The UI module provides the user interface components built on Eclipse RCP (Rich Client Platform). It depends on the core module to present and manipulate the underlying data model.

Key responsibilities:
- Views and editors for data visualization
- User input handling
- Charts and reports
- Wizards for data import/export
- Preferences and settings

The UI module leverages Eclipse's extension mechanisms to provide a flexible and extensible user interface.

Sources: [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:4-8](), [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:118-125](), [name.abuchen.portfolio.ui/pom.xml:13-14]()

### Bootstrap Module (name.abuchen.portfolio.bootstrap)

The bootstrap module serves as the entry point for the application. It initializes the application context, sets up the UI framework, and connects the UI components with the core business logic.

Key responsibilities:
- Application startup
- Integration with Eclipse E4 platform
- UI initialization
- Theme and styling setup

Sources: [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF:4-29](), [name.abuchen.portfolio.bootstrap/pom.xml:13-14]()

## Module Dependencies

The following diagram illustrates the dependencies between the main modules:

```mermaid
flowchart TD
    app["portfolio-app (Root)"]
    target["portfolio-target-definition"]
    pdf1["name.abuchen.portfolio.pdfbox1"]
    pdf3["name.abuchen.portfolio.pdfbox3"]
    core["name.abuchen.portfolio"]
    junit["name.abuchen.portfolio.junit"]
    coreTests["name.abuchen.portfolio.tests"]
    ui["name.abuchen.portfolio.ui"]
    uiTests["name.abuchen.portfolio.ui.tests"]
    feature["name.abuchen.portfolio.feature"]
    bootstrap["name.abuchen.portfolio.bootstrap"]
    product["portfolio-product"]
    
    app --> target
    app --> pdf1
    app --> pdf3
    app --> core
    app --> junit
    app --> coreTests
    app --> ui
    app --> uiTests
    app --> feature
    app --> bootstrap
    app --> product
    
    core --> pdf1
    core --> pdf3
    ui --> core
    bootstrap --> ui
    
    coreTests --> core
    coreTests --> junit
    uiTests --> ui
    uiTests --> junit
    
    feature --> core
    feature --> ui
    feature --> bootstrap
    feature --> pdf1
    feature --> pdf3
    
    product --> feature
```

Sources: [portfolio-app/pom.xml:29-41](), [name.abuchen.portfolio/META-INF/MANIFEST.MF:72-79](), [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:118-125](), [name.abuchen.portfolio.feature/feature.xml:22-55]()

## Support Modules

Beyond the core modules, Portfolio Performance includes several supporting modules that provide specialized functionality:

### PDF Processing Modules

Two modules handle PDF document processing for importing financial statements:

1. **name.abuchen.portfolio.pdfbox1** - Provides integration with Apache PDFBox 1.x for legacy PDF processing.
2. **name.abuchen.portfolio.pdfbox3** - Provides integration with Apache PDFBox 3.x for modern PDF processing.

The application maintains both versions to ensure compatibility with different PDF formats and to support a gradual migration path.

Sources: [portfolio-app/pom.xml:31-32](), [name.abuchen.portfolio/META-INF/MANIFEST.MF:78-79](), [name.abuchen.portfolio.feature/feature.xml:22-34]()

### Testing Modules

Three modules provide testing infrastructure:

1. **name.abuchen.portfolio.junit** - Contains common test utilities and mocks.
2. **name.abuchen.portfolio.tests** - Contains unit and integration tests for the core module.
3. **name.abuchen.portfolio.ui.tests** - Contains tests for the UI module.

The testing modules are designed as Eclipse fragments that attach to their host plugins at runtime, allowing them to access internal implementation details for testing purposes.

Sources: [portfolio-app/pom.xml:34-37](), [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF:6-25](), [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:6-21]()

### Packaging Modules

These modules handle the packaging and distribution of the application:

1. **portfolio-target-definition** - Defines the target platform (required Eclipse components) for building the application.
2. **name.abuchen.portfolio.feature** - An Eclipse feature that defines the components included in the final product.
3. **portfolio-product** - Defines the final product configuration, including branding, startup parameters, and platform-specific settings.

Sources: [portfolio-app/pom.xml:30](), [portfolio-app/pom.xml:38-40](), [name.abuchen.portfolio.feature/feature.xml:3-115](), [portfolio-product/name.abuchen.portfolio.product:4-94]()

## Module Properties

This table summarizes the key properties of each module:

| Module | Type | Dependencies | Export Packages | Main Responsibilities |
|--------|------|--------------|----------------|----------------------|
| name.abuchen.portfolio | Eclipse Plugin | PDFBox modules | Core packages for model, datatransfer, snapshots | Financial data model, business logic |
| name.abuchen.portfolio.ui | Eclipse Plugin | Core module | UI utility packages | User interface, visualization |
| name.abuchen.portfolio.bootstrap | Eclipse Plugin | UI module, Eclipse E4 | None | Application startup, E4 integration |
| name.abuchen.portfolio.pdfbox1 | Eclipse Plugin | None | PDF processing | Legacy PDF extraction |
| name.abuchen.portfolio.pdfbox3 | Eclipse Plugin | None | PDF processing | Modern PDF extraction |
| name.abuchen.portfolio.junit | Eclipse Plugin | None | Test utilities | Common test functionality |
| name.abuchen.portfolio.tests | Eclipse Test Fragment | Core module, JUnit | None | Testing core functionality |
| name.abuchen.portfolio.ui.tests | Eclipse Test Fragment | UI module, JUnit | None | Testing UI functionality |
| name.abuchen.portfolio.feature | Eclipse Feature | All application plugins | None | Component bundling |
| portfolio-product | Eclipse Product | Feature module | None | Product packaging, branding |

Sources: [name.abuchen.portfolio/META-INF/MANIFEST.MF:7-29](), [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF:129-130](), [name.abuchen.portfolio.bootstrap/META-INF/MANIFEST.MF:10-29](), [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF:6-25](), [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:6-21]()

## Build System Integration

The modules are assembled by Maven and Eclipse Tycho, with each module containing a `pom.xml` file defining its build configuration. The parent POM in `portfolio-app` coordinates the overall build process, including:

- Defining the module build order
- Configuring the Tycho plugin for Eclipse integration
- Setting up common build properties
- Configuring target platforms for different operating systems

For more details on the build system, see [Build System](#2.2).

Sources: [portfolio-app/pom.xml:29-41](), [portfolio-app/pom.xml:51-497]()

## Internationalization 

Portfolio Performance supports multiple languages through Eclipse's internationalization mechanism. The Babel NLS (National Language Support) features for various languages are included in the product definition:

- German (de)
- Spanish (es)
- Dutch (nl)
- Portuguese (pt, pt_BR)
- French (fr)
- Italian (it)
- Czech (cs)
- Russian (ru)
- Slovak (sk)
- Polish (pl)
- Chinese (zh, zh_TW)
- Danish (da)
- Turkish (tr)

For more details on internationalization, see [Internationalization](#8).

Sources: [portfolio-product/name.abuchen.portfolio.product:46-60](), [portfolio-product/pom.xml:112]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.feature/feature.xml](name.abuchen.portfolio.feature/feature.xml)
- [name.abuchen.portfolio.feature/pom.xml](name.abuchen.portfolio.feature/pom.xml)
- [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.tests/pom.xml](name.abuchen.portfolio.tests/pom.xml)
- [name.abuchen.portfolio.ui/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui/pom.xml](name.abuchen.portfolio.ui/pom.xml)
- [name.abuchen.portfolio/META-INF/MANIFEST.MF](name.abuchen.portfolio/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio/pom.xml](name.abuchen.portfolio/pom.xml)
- [portfolio-app/pom.xml](portfolio-app/pom.xml)
- [portfolio-product/name.abuchen.portfolio.product](portfolio-product/name.abuchen.portfolio.product)
- [portfolio-product/pom.xml](portfolio-product/pom.xml)
- [portfolio-target-definition/pom.xml](portfolio-target-definition/pom.xml)

</details>



The Portfolio Performance application uses Maven with Eclipse Tycho as its build system. This document explains how the application is built, packaged, and prepared for distribution across multiple platforms.

## Overview

Portfolio Performance uses a modular build system consisting of the following key components:

- **Maven**: The primary build tool used for dependency management and build orchestration
- **Eclipse Tycho**: A set of Maven plugins specifically designed for building Eclipse RCP (Rich Client Platform) applications
- **Target Platform**: Defines the Eclipse runtime dependencies required by the application

The build system produces platform-specific distributions for Windows, macOS, and Linux, in both x86_64 and ARM64 (aarch64) architectures.

Sources: [portfolio-app/pom.xml:1-27](), [portfolio-product/pom.xml:1-20]()

## Build Architecture

```mermaid
flowchart TD
    A["portfolio-app (Parent POM)"] --> B["portfolio-target-definition"]
    A --> C["Core Modules"]
    A --> D["UI Modules"]
    A --> E["Packaging Modules"]
    
    B --> |"defines dependencies"| TP["Target Platform"]
    
    C --> C1["name.abuchen.portfolio"]
    C --> C2["name.abuchen.portfolio.pdfbox1"]
    C --> C3["name.abuchen.portfolio.pdfbox3"]
    
    D --> D1["name.abuchen.portfolio.ui"]
    D --> D2["name.abuchen.portfolio.bootstrap"]
    
    E --> E1["name.abuchen.portfolio.feature"]
    E --> E2["portfolio-product"]
    
    C1 --> |"jar"| PKG["Package Phase"]
    D1 --> |"jar"| PKG
    D2 --> |"jar"| PKG
    E1 --> |"feature"| PKG
    
    PKG --> E2
    E2 --> |"p2 repo"| P2["P2 Repository"]
    E2 --> |"product"| PROD["Product Materialization"]
    
    PROD --> WIN["Windows (.exe)"]
    PROD --> MAC["macOS (.app)"]
    PROD --> LIN["Linux (.tar.gz)"]
    
    WIN --> |"optional"| WINP["Windows Installer"]
    MAC --> |"optional"| MACP["macOS DMG"]
```

Sources: [portfolio-app/pom.xml:29-41](), [portfolio-product/pom.xml:20-76]()

## Maven and Tycho Configuration

The build uses Maven with Tycho plugins to build the Eclipse-based application. Key configuration details include:

- **Java Version**: 21
- **Tycho Version**: 4.0.12 
- **Minimum Maven Version**: 3.5.2

The parent POM (`portfolio-app/pom.xml`) defines the overall project configuration, including:

- Common properties
- Module structure
- Plugin versions
- Dependency management

```mermaid
classDiagram
    class MavenBuildSystem {
        +Compile
        +Test
        +Package
        +Verify
    }

    class TychoExtensions {
        +target-platform-configuration
        +tycho-maven-plugin
        +tycho-packaging-plugin
        +tycho-p2-publisher-plugin
        +tycho-p2-repository-plugin
        +tycho-p2-director-plugin
    }

    class ModuleTypes {
        +eclipse-plugin
        +eclipse-feature
        +eclipse-test-plugin
        +eclipse-repository
        +eclipse-target-definition
    }

    MavenBuildSystem --> TychoExtensions : extends
    TychoExtensions --> ModuleTypes : produces
```

Sources: [portfolio-app/pom.xml:13-27](), [portfolio-app/pom.xml:51-81]()

## Module Structure

The application is organized into several Maven modules, each with a specific role:

| Module | Type | Purpose |
|--------|------|---------|
| portfolio-app | pom | Parent project defining common configuration |
| portfolio-target-definition | eclipse-target-definition | Defines the target platform (Eclipse dependencies) |
| name.abuchen.portfolio.pdfbox1 | eclipse-plugin | PDF processing module (PDFBox 1.x) |
| name.abuchen.portfolio.pdfbox3 | eclipse-plugin | PDF processing module (PDFBox 3.x) |
| name.abuchen.portfolio | eclipse-plugin | Core business logic and data model |
| name.abuchen.portfolio.junit | eclipse-plugin | JUnit test utilities |
| name.abuchen.portfolio.tests | eclipse-test-plugin | Tests for the core module |
| name.abuchen.portfolio.ui | eclipse-plugin | User interface components |
| name.abuchen.portfolio.ui.tests | eclipse-test-plugin | Tests for the UI module |
| name.abuchen.portfolio.feature | eclipse-feature | Feature definition (bundles grouping) |
| name.abuchen.portfolio.bootstrap | eclipse-plugin | Application bootstrap mechanism |
| portfolio-product | eclipse-repository | Product definition and packaging |

Sources: [portfolio-app/pom.xml:29-41](), [name.abuchen.portfolio/pom.xml:14-15](), [name.abuchen.portfolio.ui/pom.xml:13-14](), [name.abuchen.portfolio.feature/pom.xml:13-14](), [portfolio-product/pom.xml:14-15]()

## Target Platform

The target platform defines all the Eclipse plugins and features that the application depends on. It's defined in the `portfolio-target-definition` module. This approach ensures build reproducibility by explicitly specifying all dependencies.

The target platform configuration in the parent POM defines:

- Supported operating systems and architectures (Windows, macOS, Linux on x86_64 and aarch64)
- Required execution environment (JavaSE-21)
- Dependency filters to exclude unnecessary components

Sources: [portfolio-app/pom.xml:84-346](), [portfolio-target-definition/pom.xml:1-31]()

## Build Process

The build process follows these steps:

1. **Initialization**: Maven initializes the build environment and validates configuration
2. **Target Platform Resolution**: Tycho resolves all dependencies defined in the target platform
3. **Compilation**: Java sources are compiled for each module
4. **Testing**: Tests are executed for test modules
5. **Packaging**: Modules are packaged as OSGi bundles, features, or other artifacts
6. **Product Building**: The product is materialized for different platforms
7. **Signing (Optional)**: Artifacts can be signed for distribution
8. **Distribution Packaging (Optional)**: Platform-specific installers are created

Additional processes during the build include:

- Code quality checks (Checkstyle)
- Code coverage analysis (JaCoCo)
- SonarQube analysis
- Protocol Buffer compilation

Sources: [portfolio-app/pom.xml:51-496](), [name.abuchen.portfolio/pom.xml:21-105](), [portfolio-product/pom.xml:21-118]()

## Product Packaging

The `portfolio-product` module defines how the final application is packaged. Key components include:

- **Product Definition**: [portfolio-product/name.abuchen.portfolio.product]() defines the product configuration
- **P2 Repository**: Built artifacts are assembled into a P2 repository
- **Product Materialization**: Platform-specific products are created

The product is materialized for multiple platforms:
- Windows (x86_64, aarch64)
- macOS (x86_64, aarch64)
- Linux (x86_64, aarch64)

Sources: [portfolio-product/pom.xml:20-75](), [portfolio-product/name.abuchen.portfolio.product:1-94]()

## Distribution Packaging

The build system includes optional profiles for creating distribution packages:

- **Windows**: An installer EXE is created using NSIS
- **macOS**: DMG files are created and signed, including Apple notarization
- **Linux**: .tar.gz archives are created

These additional packaging steps are controlled by the `package-distro` profile in the product POM.

```mermaid
flowchart TD
    A["Product Materialization"] --> MAC["macOS (.app)"]
    A --> WIN["Windows (directory)"]
    A --> LIN["Linux (directory)"]
    
    MAC --> |"Code Sign"| MACS["Signed macOS App"]
    MACS --> |"create-dmg"| DMG["macOS DMG"]
    DMG --> |"notarytool"| NOTARY["Notarized DMG"]
    NOTARY --> |"stapler"| STAPLE["Stapled DMG"]
    
    WIN --> |"makensis"| INSTALLER["Windows Installer (.exe)"]
    
    LIN --> |"tar/gzip"| TARGZ["Linux Archive (.tar.gz)"]
```

Sources: [portfolio-product/pom.xml:120-496]()

## Build Profiles and Properties

The build system uses Maven properties and profiles to control build behavior:

### Key Properties

| Property | Purpose |
|----------|---------|
| tycho-version | Version of Tycho plugins |
| jarsigner.skip | Controls JAR signing |
| gpgsigner.skip | Controls GPG signing |
| applesigner.skip | Controls macOS app signing |
| installer.skip | Controls Windows installer creation |

### Profiles

The `package-distro` profile in the product POM enables additional packaging steps for creating distribution-ready packages.

Sources: [portfolio-app/pom.xml:13-27](), [portfolio-product/pom.xml:120-496]()

## Testing Framework

The build system includes a comprehensive testing framework:

- JUnit tests in dedicated test modules
- Code coverage analysis using JaCoCo
- Test results integration with SonarQube

Tests are executed during the build process to ensure code quality.

Sources: [name.abuchen.portfolio.tests/pom.xml:1-57](), [name.abuchen.portfolio.tests/META-INF/MANIFEST.MF:1-26]()

## Conclusion

The build system of Portfolio Performance combines Maven and Eclipse Tycho to create a flexible, modular build process that can target multiple platforms. The use of target platform definitions ensures reproducible builds, while additional profiles enable customized packaging for distribution.

For more details on the module structure and architectural aspects, see [Module Structure](#2.1).

---

# Page: Core Data Model

# Core Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java)

</details>



The Core Data Model represents the fundamental data structures for financial management in Portfolio Performance. This page documents the primary entities and their relationships, following the domain-driven design approach used throughout the application.

## Overview

Portfolio Performance uses a centralized data model with the `Client` class at its core, which contains all financial entities including securities, accounts, portfolios, and transactions. This structure enables comprehensive financial tracking, analysis, and reporting capabilities.

```mermaid
classDiagram
    class "Client" {
        +String baseCurrency
        +List securities
        +List accounts
        +List portfolios
        +List watchlists
        +List taxonomies
        +List dashboards
        +List investmentPlans
        +Map properties
        +ClientSettings settings
    }
    
    "Client" "1" --> "*" "Security" : contains
    "Client" "1" --> "*" "Account" : contains
    "Client" "1" --> "*" "Portfolio" : contains
    "Client" "1" --> "*" "Watchlist" : contains
    "Client" "1" --> "*" "Taxonomy" : contains
    "Client" "1" --> "*" "Dashboard" : contains
    "Client" "1" --> "*" "InvestmentPlan" : contains
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:24-686]()

## Primary Entities

### Client

The `Client` class serves as the central repository for all financial data and is the root of the object graph. It maintains collections of all other entities and provides methods for data management.

```mermaid
classDiagram
    class "Client" {
        +String baseCurrency
        +List~Security~ securities
        +List~Account~ accounts
        +List~Portfolio~ portfolios
        +List~Watchlist~ watchlists
        +List~Taxonomy~ taxonomies
        +List~Dashboard~ dashboards
        +List~InvestmentPlan~ plans
        +Map~String, String~ properties
        +ClientSettings settings
        +int version
        +getBaseCurrency()
        +setBaseCurrency(String)
        +addSecurity(Security)
        +removeSecurity(Security)
        +getActiveSecurities()
        +addAccount(Account)
        +removeAccount(Account)
        +getActiveAccounts()
        +addPortfolio(Portfolio)
        +removePortfolio(Portfolio)
        +getActivePortfolios()
        +getAllTransactions()
        +markDirty()
        +touch()
    }
```

Key features:
- Defines the base currency for the entire portfolio system
- Maintains collections of all financial entities
- Provides methods to access active (non-retired) entities
- Implements versioning for file format compatibility
- Provides methods to mark data as modified (`markDirty()` and `touch()`)

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:24-686]()

### Security

The `Security` class represents investment vehicles such as stocks, bonds, ETFs, cryptocurrencies, or other financial instruments.

```mermaid
classDiagram
    class "Security" {
        +String uuid
        +String name
        +String currencyCode
        +String targetCurrencyCode
        +String note
        +String isin
        +String tickerSymbol
        +String wkn
        +String calendar
        +String feed
        +String feedURL
        +List~SecurityPrice~ prices
        +LatestSecurityPrice latest
        +Attributes attributes
        +List~SecurityEvent~ events
        +boolean isRetired
    }

    class "SecurityPrice" {
        +LocalDate date
        +long value
    }

    class "LatestSecurityPrice" {
        +LocalDate date
        +long value
        +long high
        +long low
        +long volume
        +long previousClose
    }

    "Security" o-- "SecurityPrice"
    "Security" o-- "LatestSecurityPrice"
```

Key features:
- Maintains identifying information (name, ISIN, ticker symbol, WKN)
- Stores historical price data through the `SecurityPrice` objects
- Tracks the latest market price with additional data (high, low, volume)
- Can represent an exchange rate when `targetCurrencyCode` is set
- Configurable for automatic quote updates through external feed sources
- Can be marked as retired to hide inactive securities

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java:32-932]()

### Account

The `Account` class represents a bank account or similar cash-holding entity.

```mermaid
classDiagram
    class "Account" {
        +String uuid
        +String name
        +String currencyCode
        +String note
        +boolean isRetired
        +List~AccountTransaction~ transactions
        +Attributes attributes
    }

    class "AccountTransaction" {
        +Type type
        +Security security
        +long amount
        +Units units
    }

    "Account" o-- "AccountTransaction"
```

Key features:
- Tracks cash movements through AccountTransactions
- Enforces all transactions to use the account's currency code
- Calculates current balance based on the sum of transactions
- Can be marked as retired to hide inactive accounts
- Supports custom attributes for user-defined properties

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java:11-192]()

### Portfolio

The `Portfolio` class represents a collection of securities and their transactions. It tracks security holdings and their performance.

```mermaid
classDiagram
    class "Portfolio" {
        +String uuid
        +String name
        +String note
        +boolean isRetired
        +Account referenceAccount
        +List~PortfolioTransaction~ transactions
        +Attributes attributes
    }

    class "PortfolioTransaction" {
        +Type type
        +Security security
        +long shares
        +long amount
        +Units units
    }

    "Portfolio" o-- "PortfolioTransaction"
    "Portfolio" --> "1" "Account" : referenceAccount
```

Key features:
- Links to a reference account for cash movements
- Tracks security transactions (buy, sell, transfer, delivery)
- Each transaction records the number of shares and monetary amount
- Can be marked as retired to hide inactive portfolios
- Supports custom attributes for user-defined properties

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java:8-156]()

## Transaction System

Transactions record financial activities and form the foundation of the reporting system. They are divided into two main types:

```mermaid
classDiagram
    class "Transaction" {
        +String uuid
        +LocalDateTime dateTime
        +long amount
        +String currencyCode
        +String note
        +CrossEntry crossEntry
    }
    
    class "AccountTransaction" {
        +Type type
        +Security security
        +Units units
    }
    
    class "PortfolioTransaction" {
        +Type type
        +Security security
        +long shares
        +Units units
    }
    
    class "AccountTransaction.Type" {
        <<enumeration>>
        DEPOSIT
        REMOVAL
        INTEREST
        INTEREST_CHARGE
        DIVIDENDS
        FEES
        FEES_REFUND
        TAXES
        TAX_REFUND
        BUY
        SELL
        TRANSFER_IN
        TRANSFER_OUT
    }
    
    class "PortfolioTransaction.Type" {
        <<enumeration>>
        BUY
        SELL
        TRANSFER_IN
        TRANSFER_OUT
        DELIVERY_INBOUND
        DELIVERY_OUTBOUND
    }
    
    "Transaction" <|-- "AccountTransaction"
    "Transaction" <|-- "PortfolioTransaction"
    "AccountTransaction" --> "AccountTransaction.Type"
    "PortfolioTransaction" --> "PortfolioTransaction.Type"
```

Key features:
- Common `Transaction` base class with shared properties (date, amount, currency)
- `AccountTransaction` handles cash movements with types like DEPOSIT, REMOVAL, DIVIDENDS
- `PortfolioTransaction` handles security movements with types like BUY, SELL, DELIVERY_INBOUND
- CrossEntry system links related transactions (e.g., a BUY with a corresponding REMOVAL)
- Units structure tracks additional cost components like fees and taxes

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java]()

## Common Interfaces

The model uses several interfaces to create commonality across different entity types:

```mermaid
classDiagram
    class "InvestmentVehicle" {
        <<interface>>
        +String getUUID()
        +String getName()
        +String getCurrencyCode()
        +String getNote()
    }
    
    class "Attributable" {
        <<interface>>
        +Attributes getAttributes()
        +setAttributes(Attributes)
    }
    
    class "Named" {
        <<interface>>
        +String getName()
        +setName(String)
    }
    
    class "TransactionOwner~T~" {
        <<interface>>
        +List~T~ getTransactions()
        +addTransaction(T)
        +deleteTransaction(T, Client)
    }
    
    "Security" --|> "InvestmentVehicle"
    "Account" --|> "InvestmentVehicle"
    
    "Security" --|> "Attributable"
    "Account" --|> "Attributable"
    "Portfolio" --|> "Attributable"
    
    "Account" --|> "TransactionOwner"
    "Portfolio" --|> "TransactionOwner"
```

These interfaces enable:
- Common treatment of entities that can be classified in taxonomies (`InvestmentVehicle`)
- Consistent handling of custom attributes across entity types (`Attributable`)
- Uniform transaction management across different container types (`TransactionOwner`)

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/InvestmentVehicle.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Attributable.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/TransactionOwner.java]()

## Additional Components

### Watchlist

The `Watchlist` class represents a user-defined collection of securities for monitoring.

```mermaid
classDiagram
    class "Watchlist" {
        +String name
        +List~Security~ securities
        +getName()
        +setName(String)
        +getSecurities()
        +addSecurity(Security)
        +removeSecurity(Security)
    }
    
    "Watchlist" o-- "Security"
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java:68-577]()

### Taxonomy

The `Taxonomy` system provides classification capabilities for investment vehicles, enabling user-defined categorization (e.g., asset classes, industries).

```mermaid
classDiagram
    class "Taxonomy" {
        +String id
        +String name
        +Root root
        +getName()
        +setName(String)
        +getRoot()
        +getClassifications()
        +getClassificationById(String)
    }
    
    class "Classification" {
        +String id
        +String name
        +String key
        +Classification parent
        +List~Classification~ children
        +List~Assignment~ assignments
    }
    
    class "Assignment" {
        +InvestmentVehicle investmentVehicle
        +int rank
        +int weight
    }
    
    "Taxonomy" o-- "Classification" : root
    "Classification" o-- "Classification" : children
    "Classification" o-- "Assignment"
    "Assignment" o-- "1" "InvestmentVehicle"
```

This hierarchical system allows:
- Creation of custom classification schemes (e.g., asset classes, regions, industries)
- Assignment of investment vehicles to multiple classifications
- Weighted assignments for partial categorization (e.g., 60% to one category, 40% to another)
- Complex reporting based on taxonomic classification

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java:124-5077]()

## Comprehensive Model Relationships

This diagram shows the complete relationships between the core entities in the data model:

```mermaid
classDiagram
    "Client" "1" --> "*" "Security" : contains
    "Client" "1" --> "*" "Account" : contains
    "Client" "1" --> "*" "Portfolio" : contains
    "Client" "1" --> "*" "Watchlist" : contains
    "Client" "1" --> "*" "Taxonomy" : contains
    "Client" "1" --> "*" "Dashboard" : contains
    "Client" "1" --> "*" "InvestmentPlan" : contains
    
    "Portfolio" --> "1" "Account" : referenceAccount
    "Portfolio" --> "*" "PortfolioTransaction" : contains
    "Account" --> "*" "AccountTransaction" : contains
    
    "Transaction" <|-- "AccountTransaction"
    "Transaction" <|-- "PortfolioTransaction"
    
    "PortfolioTransaction" "1" --> "1" "Security" : references
    "AccountTransaction" --> "0..1" "Security" : references
    
    "Security" --> "*" "SecurityPrice" : contains
    "Security" --> "0..1" "LatestSecurityPrice" : contains
    
    "Watchlist" --> "*" "Security" : contains
    
    "Taxonomy" --> "1" "Classification" : root
    "Classification" --> "*" "Classification" : children
    "Classification" --> "*" "Assignment" : contains
    "Assignment" --> "1" "InvestmentVehicle" : references
    
    "InvestmentVehicle" <|-- "Security"
    "InvestmentVehicle" <|-- "Account"
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:24-686]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java:68-577]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java:124-5077]()

## Persistence and File Format

The model is persisted using a versioned file format managed by the `ClientFactory` class:

```mermaid
classDiagram
    class "ClientFactory" {
        +load(File, char[], IProgressMonitor)
        +load(Reader)
        +load(InputStream)
        +save(Client, File)
        +saveAs(Client, File, char[], Set~SaveFlag~)
        -upgradeModel(Client)
    }
    
    class "SaveFlag" {
        <<enumeration>>
        XML
        COMPRESSED
        ENCRYPTED
        AES128
        AES256
        BINARY
        ID_REFERENCES
    }
    
    "ClientFactory" --> "SaveFlag"
```

Key features:
- XML-based serialization using XStream
- Optional compression (ZIP)
- Optional encryption (AES128/AES256)
- Versioning for backward compatibility (`Client.CURRENT_VERSION = 66`)
- Automatic model upgrading for older file versions via `upgradeModel()`

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java:93-922]()

---

# Page: Client and Portfolio

# Client and Portfolio

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java)

</details>



This document details the core data model classes `Client` and `Portfolio`, which serve as central components in Portfolio Performance's data structure. The `Client` class acts as the root container for all financial data, while the `Portfolio` class represents a collection of investment holdings. For information about transactions in the system, see [Transactions](#3.2), and for details on securities and price management, see [Securities and Prices](#3.3).

## Client Class Overview

The `Client` class serves as the main container for all financial data within Portfolio Performance. It represents a user's complete financial situation by aggregating accounts, portfolios, securities, and other financial objects.

### Structure and Responsibilities

```mermaid
classDiagram
    class Client {
        +String baseCurrency
        +List~Security~ securities
        +List~Account~ accounts
        +List~Portfolio~ portfolios
        +List~Watchlist~ watchlists
        +List~Taxonomy~ taxonomies
        +List~Dashboard~ dashboards
        +List~InvestmentPlan~ plans
        +Map~String,String~ properties
        +ClientSettings settings
        
        +void addAccount(Account)
        +void removeAccount(Account)
        +void addPortfolio(Portfolio)
        +void removePortfolio(Portfolio)
        +void addSecurity(Security)
        +void removeSecurity(Security)
        +List getAllTransactions()
        +void markDirty()
    }
```

The `Client` class contains:

- A base currency for value calculations
- Collections of financial objects (securities, accounts, portfolios, watchlists, etc.)
- User-specific properties and settings
- Methods to manage these collections and track modifications

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:24-145](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:162-206]()

### Version Management

The `Client` class includes version tracking to facilitate model upgrades between software releases. The current version is stored in `CURRENT_VERSION`, and the `ClientFactory` class handles upgrading older models when loading files.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:31-48](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java:736-922]()

## Portfolio Class Overview

The `Portfolio` class represents a collection of securities and their associated transactions. Each portfolio is linked to a reference account that tracks cash-related activities.

```mermaid
classDiagram
    class Portfolio {
        -String uuid
        -String name
        -String note
        -boolean isRetired
        -Account referenceAccount
        -List~PortfolioTransaction~ transactions
        -Attributes attributes
        
        +String getUUID()
        +String getName()
        +void setName(String)
        +String getNote()
        +void setNote(String)
        +boolean isRetired()
        +void setRetired(boolean)
        +Account getReferenceAccount()
        +void setReferenceAccount(Account)
        +List~PortfolioTransaction~ getTransactions()
        +void addTransaction(PortfolioTransaction)
    }
```

Key features of the `Portfolio` class:

- Each portfolio has a unique identifier (`uuid`)
- It tracks its transactions via a list of `PortfolioTransaction` objects
- It's linked to an `Account` through the `referenceAccount` property
- It can be marked as retired to hide it from active views
- It supports custom attributes via the `Attributes` mechanism

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java:8-155]()

## Core Data Model Relationships

The following diagram illustrates the relationships between the key classes in the data model:

```mermaid
classDiagram
    Client "1" --> "*" Security : contains
    Client "1" --> "*" Account : contains
    Client "1" --> "*" Portfolio : contains
    Client "1" --> "*" Watchlist : contains
    Client "1" --> "*" Taxonomy : contains
    Client "1" --> "*" Dashboard : contains
    Client "1" --> "*" InvestmentPlan : contains
    
    Portfolio --> "1" Account : referenceAccount
    Portfolio --> "*" PortfolioTransaction : contains
    
    PortfolioTransaction "1" --> "1" Security : references
    PortfolioTransaction --> "0..1" CrossEntry : crossEntry
    
    Account --> "*" AccountTransaction : contains
    AccountTransaction --> "0..1" Security : references
    AccountTransaction --> "0..1" CrossEntry : crossEntry
    
    CrossEntry --> "*" Transaction : links
```

This diagram highlights that:

- The `Client` contains collections of all primary financial entities
- A `Portfolio` must have a reference `Account` for cash operations
- `PortfolioTransaction` objects are linked to both a `Portfolio` and a `Security`
- `CrossEntry` objects link related transactions together (e.g., a buy transaction in a portfolio with its payment in an account)

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:52-65](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java:15-17](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java:126-190]()

## Client Implementation Details

### Core Collections Management

The `Client` class offers methods to manage its various collections:

```mermaid
flowchart TD
    A["Client"] --> B["addSecurity(Security)"]
    A --> C["removeSecurity(Security)"]
    A --> D["addAccount(Account)"]
    A --> E["removeAccount(Account)"]
    A --> F["addPortfolio(Portfolio)"]
    A --> G["removePortfolio(Portfolio)"]
    A --> H["addWatchlist(Watchlist)"]
    A --> I["removeWatchlist(Watchlist)"]
    A --> J["addTaxonomy(Taxonomy)"]
    A --> K["removeTaxonomy(Taxonomy)"]
    A --> L["addDashboard(Dashboard)"]
    A --> M["removeDashboard(Dashboard)"]
    A --> N["addPlan(InvestmentPlan)"]
    A --> O["removePlan(InvestmentPlan)"]
```

When removing objects, the `Client` handles cascading deletions. For example, when removing a `Security`:

- It removes the security from all watchlists
- It deletes associated investment plans
- It removes taxonomy assignments
- It deletes account transactions linked to the security
- It deletes portfolio transactions involving the security

Similarly, when removing an `Account` or `Portfolio`, it handles related transaction cleanup.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:193-206](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:276-289](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:308-318](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:599-626]()

### Property Management

The `Client` class includes a flexible property system for storing configuration and state:

```java
// Setting a property
client.setProperty("key", "value");

// Getting a property
String value = client.getProperty("key");

// Checking if a property exists
boolean exists = client.hasProperty("key");

// Getting an integer property
int intValue = client.getPropertyInt("key");

// Removing a property
client.removeProperty("key");
```

This property system is used for various purposes such as storing user preferences and application state.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:423-468]()

### Change Notifications

The `Client` class implements a property change notification system to inform listeners about changes to the model:

```java
// Marks the client as dirty and triggers a recalculation
client.markDirty();

// Marks the client as dirty without triggering recalculation
client.touch();

// Adding a property change listener
client.addPropertyChangeListener(listener);

// Removing a property change listener
client.removePropertyChangeListener(listener);
```

This mechanism is used extensively by the UI to update displays when the model changes.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:634-665]()

## Portfolio Implementation Details

### Transaction Management

The `Portfolio` class manages transactions through the following methods:

```java
// Adding a transaction
portfolio.addTransaction(transaction);

// Getting all transactions
List<PortfolioTransaction> transactions = portfolio.getTransactions();

// Adding multiple transactions at once
portfolio.addAllTransaction(transactionList);
```

The `Portfolio` class implements the `TransactionOwner<PortfolioTransaction>` interface, which provides methods for adding and managing transactions.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java:126-148]()

### Reference Account Handling

Every portfolio must have a reference account that tracks the cash flow associated with portfolio transactions:

```java
// Setting the reference account
portfolio.setReferenceAccount(account);

// Getting the reference account
Account account = portfolio.getReferenceAccount();
```

This relationship is critical because portfolio transactions (buys, sells, etc.) have associated cash movements that must be reflected in an account.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java:89-98](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:523-543]()

## Portfolio View

The UI presents portfolios with key information, including:

- Portfolio name and status (active or retired)
- Reference account
- Current market value of securities
- Balance of the reference account
- Custom attributes

The portfolio list view allows users to:
- Create new portfolios
- Add transactions to portfolios
- Import data from CSV and PDF files
- Manage portfolio properties

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java:64-215](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java:297-333]()

## Cross-References Between Objects

The system maintains integrity across different objects through cross-references:

```mermaid
flowchart TD
    subgraph Client
        Securities["Securities"]
        Accounts["Accounts"]
        Portfolios["Portfolios"]
        InvestmentPlans["Investment Plans"]
    end
    
    subgraph Transactions
        PortfolioTx["Portfolio Transactions"]
        AccountTx["Account Transactions"]
    end
    
    Portfolios --> |owns| PortfolioTx
    Accounts --> |owns| AccountTx
    PortfolioTx --> |references| Securities
    AccountTx --> |may reference| Securities
    PortfolioTx <--> |cross-entry| AccountTx
    Portfolios --> |reference account| Accounts
    InvestmentPlans --> |references| Securities
    InvestmentPlans --> |may target| Portfolios
    InvestmentPlans --> |may target| Accounts
```

This diagram illustrates several important cross-references:

1. Portfolio transactions reference securities
2. Account transactions may reference securities (for dividends, fees, etc.)
3. Portfolio transactions are linked to account transactions via cross-entries
4. Portfolios reference accounts for cash movements
5. Investment plans can reference securities, portfolios, and/or accounts

When objects are deleted, the `Client` class is responsible for maintaining these relationships by cleaning up affected cross-references.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:523-626]()

## UI Representation

The UI uses different views to display and interact with the Client and Portfolio objects:

1. **Portfolio List View**: Displays all portfolios with their key information

2. **Statement of Assets View**: Shows assets across portfolios and accounts

3. **Securities Performance View**: Displays performance of securities across portfolios

The UI provides context menus for operations on portfolios and securities, such as buying, selling, and creating dividend transactions.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java:64-333](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java:27-173]()

## File Storage and Versioning

Client objects are serialized to files using the `ClientFactory` class. The system supports various storage formats:

1. Plain XML
2. Compressed XML (ZIP)
3. Encrypted (AES128 or AES256)
4. Protocol Buffers (binary format)

The `Client` class includes version tracking to enable model upgrades between software releases. When loading a file with an older model version, the `ClientFactory` automatically applies upgrades to bring the model to the current version.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java:92-734](), [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:31-48]()

---

# Page: Transactions

# Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java)
- [name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java](name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java)
- [name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml](name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java)

</details>



This page documents the transaction model in Portfolio Performance, including the different types of transactions, their relationships, and how they interact with other components in the system. For information about the data model overview, see [Core Data Model](#3).

## Overview

Transactions are a core component of Portfolio Performance's data model, representing the record of financial activities that affect accounts and portfolios. The application distinguishes between account transactions (like deposits, withdrawals, and dividend payments) and portfolio transactions (like buying and selling securities).

The transaction system is designed to track not only the basic transaction details but also associated costs like fees and taxes, as well as handling cross-references between related transactions.

```mermaid
classDiagram
    class Transaction {
        <<abstract>>
        +LocalDateTime date
        +String currencyCode
        +long amount
        +Security security
        +long shares
        +String note
        +List~Unit~ units
        +UUID uuid
        +Instant updatedAt
    }
    
    class AccountTransaction {
        +Type type
    }
    
    class PortfolioTransaction {
        +Type type
    }
    
    class Unit {
        +Type type
        +Money amount
        +Money forex
        +BigDecimal exchangeRate
    }
    
    Transaction <|-- AccountTransaction
    Transaction <|-- PortfolioTransaction
    Transaction *-- Unit
    
    class "AccountTransaction.Type" {
        <<enumeration>>
        DEPOSIT
        REMOVAL
        INTEREST
        INTEREST_CHARGE
        DIVIDENDS
        FEES
        FEES_REFUND
        TAXES
        TAX_REFUND
        BUY
        SELL
        TRANSFER_IN
        TRANSFER_OUT
    }
    
    class "PortfolioTransaction.Type" {
        <<enumeration>>
        BUY
        SELL
        TRANSFER_IN
        TRANSFER_OUT
        DELIVERY_INBOUND
        DELIVERY_OUTBOUND
    }
    
    class "Unit.Type" {
        <<enumeration>>
        GROSS_VALUE
        TAX
        FEE
    }
    
    AccountTransaction -- "AccountTransaction.Type"
    PortfolioTransaction -- "PortfolioTransaction.Type"
    Unit -- "Unit.Type"
```

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java]()

## Transaction Base Class

The `Transaction` abstract class serves as the foundation for all transactions in the system, defining common attributes and behaviors.

### Key Attributes

- **Date**: When the transaction occurred (`LocalDateTime`)
- **Currency Code**: Currency in which the transaction is recorded
- **Amount**: Monetary amount of the transaction (stored as `long` for precision)
- **Security**: Optional reference to a security involved in the transaction
- **Shares**: Number of shares involved (for security transactions)
- **Note**: Optional text notes about the transaction
- **Units**: List of additional monetary values (fees, taxes, etc.)
- **UUID**: Unique identifier for the transaction
- **Updated At**: Timestamp of the last update

### Transaction Units

Units represent additional monetary values associated with a transaction, such as:

- **GROSS_VALUE**: The gross value of the transaction
- **TAX**: Taxes paid as part of the transaction
- **FEE**: Fees paid as part of the transaction

Units can include foreign currency information when the unit amount is in a different currency than the transaction's base currency.

```mermaid
classDiagram
    class Transaction {
        +LocalDateTime date
        +String currencyCode
        +long amount
        +Security security
        +long shares
        +String note
        +addUnit(Unit unit)
        +removeUnit(Unit.Type type)
        +Unit getUnit(Unit.Type type)
    }
    
    class Unit {
        +Type type
        +Money amount
        +Money forex
        +BigDecimal exchangeRate
        +split(double weight)
    }
    
    Transaction "1" *-- "*" Unit : contains
    
    class Money {
        +String currencyCode
        +long amount
        +add(Money money)
        +subtract(Money money)
    }
    
    Unit "1" *-- "1" Money : amount
    Unit "1" *-- "0..1" Money : forex
```

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java]()

## Account Transactions

`AccountTransaction` extends the base `Transaction` class and represents financial activities in accounts such as deposits, withdrawals, interest payments, and dividend receipts.

### Types of Account Transactions

Account transactions can be grouped into two categories:

1. **Credit** transactions (money in):
   - **DEPOSIT**: Money added to the account
   - **INTEREST**: Interest earned on the account
   - **DIVIDENDS**: Dividend payments received
   - **TAX_REFUND**: Tax refunds received
   - **SELL**: Money received from selling securities
   - **TRANSFER_IN**: Money transferred in from another account
   - **FEES_REFUND**: Refund of previously paid fees

2. **Debit** transactions (money out):
   - **REMOVAL**: Money withdrawn from the account
   - **INTEREST_CHARGE**: Interest paid on debt
   - **FEES**: Fees paid from the account
   - **TAXES**: Taxes paid from the account
   - **BUY**: Money used to purchase securities
   - **TRANSFER_OUT**: Money transferred to another account

```mermaid
flowchart TD
    Account([Account])
    subgraph "Credit Transactions"
        DEPOSIT["DEPOSIT\n(Money added)"]
        INTEREST["INTEREST\n(Interest earned)"]
        DIVIDENDS["DIVIDENDS\n(Dividend payments)"]
        TAX_REFUND["TAX_REFUND\n(Tax refunds)"]
        SELL["SELL\n(Security sale proceeds)"]
        TRANSFER_IN["TRANSFER_IN\n(From another account)"]
        FEES_REFUND["FEES_REFUND\n(Fee refunds)"]
    end
    
    subgraph "Debit Transactions"
        REMOVAL["REMOVAL\n(Money withdrawn)"]
        INTEREST_CHARGE["INTEREST_CHARGE\n(Interest paid)"]
        FEES["FEES\n(Fees paid)"]
        TAXES["TAXES\n(Taxes paid)"]
        BUY["BUY\n(Security purchase)"]
        TRANSFER_OUT["TRANSFER_OUT\n(To another account)"]
    end
    
    Account --> DEPOSIT
    Account --> INTEREST
    Account --> DIVIDENDS
    Account --> TAX_REFUND
    Account --> SELL
    Account --> TRANSFER_IN
    Account --> FEES_REFUND
    
    Account --> REMOVAL
    Account --> INTEREST_CHARGE
    Account --> FEES
    Account --> TAXES
    Account --> BUY
    Account --> TRANSFER_OUT
```

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java]()

## Portfolio Transactions

`PortfolioTransaction` extends the base `Transaction` class and represents activities involving securities in portfolios, such as buying, selling, and transferring securities.

### Types of Portfolio Transactions

Portfolio transactions can be grouped into two categories:

1. **Purchase** transactions (assets in):
   - **BUY**: Purchasing securities
   - **TRANSFER_IN**: Securities transferred in from another portfolio
   - **DELIVERY_INBOUND**: Securities delivered into the portfolio (not from another tracked portfolio)

2. **Liquidation** transactions (assets out):
   - **SELL**: Selling securities
   - **TRANSFER_OUT**: Securities transferred to another portfolio
   - **DELIVERY_OUTBOUND**: Securities delivered out of the portfolio (not to another tracked portfolio)

```mermaid
flowchart TD
    Portfolio([Portfolio])
    subgraph "Purchase Transactions"
        BUY["BUY\n(Security purchase)"]
        TRANSFER_IN["TRANSFER_IN\n(From another portfolio)"]
        DELIVERY_INBOUND["DELIVERY_INBOUND\n(External inbound delivery)"]
    end
    
    subgraph "Liquidation Transactions"
        SELL["SELL\n(Security sale)"]
        TRANSFER_OUT["TRANSFER_OUT\n(To another portfolio)"]
        DELIVERY_OUTBOUND["DELIVERY_OUTBOUND\n(External outbound delivery)"]
    end
    
    Portfolio --> BUY
    Portfolio --> TRANSFER_IN
    Portfolio --> DELIVERY_INBOUND
    
    Portfolio --> SELL
    Portfolio --> TRANSFER_OUT
    Portfolio --> DELIVERY_OUTBOUND
```

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java]()

## Cross Entries and Transaction Pairs

Many financial operations create related transactions in different accounts or portfolios. Portfolio Performance uses cross entries and transaction pairs to maintain these relationships.

### Cross Entries

Cross entries link related transactions together, ensuring data consistency. Common cross entries include:

- **BuySellEntry**: Links a portfolio BUY/SELL transaction with a corresponding account BUY/SELL transaction
- **AccountTransferEntry**: Links TRANSFER_OUT and TRANSFER_IN transactions between two accounts
- **PortfolioTransferEntry**: Links TRANSFER_OUT and TRANSFER_IN transactions between two portfolios

### Transaction Pairs

A `TransactionPair` associates a transaction with its owner (account or portfolio), helping to track the transaction's context.

```mermaid
classDiagram
    class CrossEntry {
        <<abstract>>
        +updateFrom(Transaction transaction)
    }
    
    class BuySellEntry {
        +PortfolioTransaction getPortfolioTransaction()
        +AccountTransaction getAccountTransaction()
    }
    
    class AccountTransferEntry {
        +AccountTransaction getSourceTransaction()
        +AccountTransaction getTargetTransaction()
    }
    
    class PortfolioTransferEntry {
        +PortfolioTransaction getSourceTransaction()
        +PortfolioTransaction getTargetTransaction()
    }
    
    class TransactionPair~T~ {
        +TransactionOwner~T~ getOwner()
        +T getTransaction()
    }
    
    CrossEntry <|-- BuySellEntry
    CrossEntry <|-- AccountTransferEntry
    CrossEntry <|-- PortfolioTransferEntry
    
    CrossEntry "1" o-- "2..*" Transaction : links
    
    class TransactionOwner~T~ {
        <<interface>>
        +List~T~ getTransactions()
        +void addTransaction(T transaction)
        +void removeTransaction(T transaction)
    }
    
    class Account {
        +List~AccountTransaction~ transactions
    }
    
    class Portfolio {
        +List~PortfolioTransaction~ transactions
    }
    
    TransactionOwner <|.. Account
    TransactionOwner <|.. Portfolio
    
    TransactionPair "1" --> "1" TransactionOwner : owner
    TransactionPair "1" --> "1" Transaction : transaction
```

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java]()

## Common Transaction Flows

This section illustrates how transactions are created and linked in common financial activities.

### Buying and Selling Securities

When buying or selling securities, two transactions are created and linked:

1. A `PortfolioTransaction` (BUY or SELL) in the portfolio to record the security movement
2. An `AccountTransaction` (BUY or SELL) in the account to record the money movement
3. A `BuySellEntry` cross entry links these two transactions

```mermaid
sequenceDiagram
    participant User
    participant System
    participant Portfolio
    participant Account
    
    User->>System: Record a security purchase
    System->>Portfolio: Create BUY PortfolioTransaction
    System->>Account: Create BUY AccountTransaction
    System->>System: Create BuySellEntry to link transactions
    
    User->>System: Record a security sale
    System->>Portfolio: Create SELL PortfolioTransaction
    System->>Account: Create SELL AccountTransaction
    System->>System: Create BuySellEntry to link transactions
```

### Transferring Money Between Accounts

When transferring money between accounts:

1. An `AccountTransaction` of type TRANSFER_OUT is created in the source account
2. An `AccountTransaction` of type TRANSFER_IN is created in the target account
3. An `AccountTransferEntry` links these two transactions

```mermaid
sequenceDiagram
    participant User
    participant System
    participant SourceAccount
    participant TargetAccount
    
    User->>System: Transfer money between accounts
    System->>SourceAccount: Create TRANSFER_OUT AccountTransaction
    System->>TargetAccount: Create TRANSFER_IN AccountTransaction
    System->>System: Create AccountTransferEntry to link transactions
```

### Transferring Securities Between Portfolios

When transferring securities between portfolios:

1. A `PortfolioTransaction` of type TRANSFER_OUT is created in the source portfolio
2. A `PortfolioTransaction` of type TRANSFER_IN is created in the target portfolio
3. A `PortfolioTransferEntry` links these two transactions

```mermaid
sequenceDiagram
    participant User
    participant System
    participant SourcePortfolio
    participant TargetPortfolio
    
    User->>System: Transfer securities between portfolios
    System->>SourcePortfolio: Create TRANSFER_OUT PortfolioTransaction
    System->>TargetPortfolio: Create TRANSFER_IN PortfolioTransaction
    System->>System: Create PortfolioTransferEntry to link transactions
```

Sources:
[name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java]()
[name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java]()

## Tracking Transaction Components: Fees, Taxes, and Forex

Transactions can include additional components such as fees, taxes, and foreign currency amounts. These are tracked using the `Unit` class.

### Transaction Units

Each transaction can have multiple units of different types:

- **GROSS_VALUE**: Records the original value in another currency (for forex transactions)
- **TAX**: Records taxes paid as part of the transaction
- **FEE**: Records fees paid as part of the transaction

Units that involve foreign currency conversion also store:
- The original foreign currency amount
- The exchange rate used for conversion

```mermaid
classDiagram
    class Transaction {
        +addUnit(Unit unit)
        +removeUnit(Unit.Type type)
        +Unit getUnit(Unit.Type type)
        +Stream~Unit~ getUnits()
    }
    
    class Unit {
        +Type type
        +Money amount
        +Money forex
        +BigDecimal exchangeRate
    }
    
    class "Unit.Type" {
        <<enumeration>>
        GROSS_VALUE
        TAX
        FEE
    }
    
    Transaction "1" *-- "*" Unit : contains
    Unit -- "Unit.Type" : type
```

### Example Transactions with Units

Here's how units are used in typical transactions:

1. **Buy transaction with fees and taxes in local currency:**
   - Main transaction amount (purchase price × shares)
   - FEE unit for broker fees
   - TAX unit for transaction taxes

2. **Buy transaction with fees in foreign currency:**
   - Main transaction amount (purchase price × shares)
   - FEE unit with:
     - Amount in transaction currency
     - Forex amount in foreign currency
     - Exchange rate used

3. **Currency conversion transaction:**
   - Main transaction amount (in target currency)
   - GROSS_VALUE unit with:
     - Forex amount in source currency
     - Exchange rate used

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java]()
[name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java]()

## Transaction Management in the Client Model

Transactions are managed through the `Client` class, which serves as the central repository for all financial data. It provides methods to access transactions across accounts and portfolios.

### Getting All Transactions

The `getAllTransactions()` method in the `Client` class returns all transactions in a de-duplicated manner:

- For buy and sell transactions, it includes only the `PortfolioTransaction` (not the matching `AccountTransaction`)
- For transfers, it includes only the outbound transaction (not the matching inbound transaction)

This provides a clean view of all financial activities without duplications.

```mermaid
classDiagram
    class Client {
        +List~Security~ securities
        +List~Account~ accounts
        +List~Portfolio~ portfolios
        +List~TransactionPair~ getAllTransactions()
    }
    
    class Account {
        +List~AccountTransaction~ transactions
        +addTransaction(AccountTransaction)
        +removeTransaction(AccountTransaction)
    }
    
    class Portfolio {
        +Account referenceAccount
        +List~PortfolioTransaction~ transactions
        +addTransaction(PortfolioTransaction)
        +removeTransaction(PortfolioTransaction)
    }
    
    class TransactionPair~T~ {
        +TransactionOwner~T~ owner
        +T transaction
    }
    
    Client "1" --> "*" Account : contains
    Client "1" --> "*" Portfolio : contains
    Portfolio --> "1" Account : referenceAccount
    Client ..> TransactionPair : creates
```

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java]()

## Transaction Impact on Performance Calculations

Transactions form the foundation for all performance calculations in Portfolio Performance. The system uses transaction data to calculate:

1. **Account balances**: Sum of all account transactions, considering their types (credit or debit)
2. **Security positions**: Number of shares held based on buy, sell, and transfer transactions
3. **Performance metrics**: IRR (Internal Rate of Return), dividends, fees, and taxes across time periods

```mermaid
flowchart TD
    Transactions([Transactions]) --> AccountBalances[Account Balances]
    Transactions --> SecurityPositions[Security Positions]
    Transactions --> SecurityPrices[Security Prices]
    
    AccountBalances --> SnapshotCalculations[Snapshot Calculations]
    SecurityPositions --> SnapshotCalculations
    SecurityPrices --> SnapshotCalculations
    
    SnapshotCalculations --> ClientSnapshot[Client Snapshot]
    SnapshotCalculations --> PortfolioSnapshot[Portfolio Snapshot]
    SnapshotCalculations --> AccountSnapshot[Account Snapshot]
    
    ClientSnapshot --> PerformanceCalculations[Performance Calculations]
    PortfolioSnapshot --> PerformanceCalculations
    AccountSnapshot --> PerformanceCalculations
    
    PerformanceCalculations --> IRR[IRR Calculation]
    PerformanceCalculations --> CapitalGains[Capital Gains]
    PerformanceCalculations --> DividendIncome[Dividend Income]
    PerformanceCalculations --> FeesAndTaxes[Fees and Taxes]
```

Sources:
[name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java]()
[name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java]()

## User Interface for Transaction Management

Portfolio Performance provides several views and dialogs for managing transactions:

1. **Account view**: Displays and manages account transactions
2. **Portfolio view**: Displays and manages portfolio transactions
3. **Securities view**: Allows creating transactions related to specific securities
4. **Transaction dialogs**: Specialized forms for different transaction types

```mermaid
flowchart TD
    User([User]) --> Views[Views]
    
    subgraph Views
        AccountListView[Account List View]
        PortfolioListView[Portfolio List View]
        SecurityListView[Security List View]
        StatementOfAssetsView[Statement of Assets View]
    end
    
    Views --> ContextMenus[Context Menus]
    
    subgraph ContextMenus
        AccountContextMenu[Account Context Menu]
        SecurityContextMenu[Security Context Menu]
    end
    
    ContextMenus --> TransactionDialogs[Transaction Dialogs]
    
    subgraph TransactionDialogs
        AccountTransactionDialog[Account Transaction Dialog]
        SecurityTransactionDialog[Security Transaction Dialog]
        SecurityTransferDialog[Security Transfer Dialog]
        AccountTransferDialog[Account Transfer Dialog]
    end
    
    TransactionDialogs --> TransactionCreation[Transaction Creation]
    
    TransactionCreation --> ModelUpdate[Model Update]
    ModelUpdate --> ViewRefresh[View Refresh]
```

The transaction UI flow typically follows these steps:

1. User selects a transaction type from a context menu
2. A specialized dialog opens with fields for the specific transaction type
3. User fills in transaction details (date, amount, security, etc.)
4. On confirmation, the system creates the necessary transaction objects and cross entries
5. Views are refreshed to display the updated data

Sources:
[name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java]()
[name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java]()
[name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java]()
[name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java]()
[name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java]()

## Conclusion

Transactions form the backbone of Portfolio Performance's financial tracking capabilities. The model distinguishes between account transactions (money movements) and portfolio transactions (security movements), creating a comprehensive system for tracking all financial activities.

The transaction model is designed to handle various complexities of financial tracking:

1. **Different transaction types** for various financial activities
2. **Cross entries** to link related transactions
3. **Transaction units** to track fees, taxes, and foreign currency components
4. **Integration with performance calculations** to provide accurate financial metrics

Understanding how transactions are modeled and used in Portfolio Performance is essential for extending the application and implementing new features that interact with financial data.

---

# Page: Securities and Prices

# Securities and Prices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/AccountTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/response_yahoo_historical.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/response_yahoo_historical.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/ProgressMonitorFactory.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/ProgressMonitorFactory.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PortfolioListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Account.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Portfolio.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java)

</details>



This page documents the core data model and functionality related to securities and price data in Portfolio Performance. It covers how securities are represented, how price data is stored, and how the application fetches price information from various sources. For information about transaction handling, see [Transactions](#3.2).

## Security Model

The `Security` class is the central model for investment vehicles in Portfolio Performance. It implements the `Attributable` and `InvestmentVehicle` interfaces, providing a rich set of properties for representing various types of securities.

```mermaid
classDiagram
    class Security {
        +String uuid
        +String name
        +String isin
        +String tickerSymbol
        +String wkn
        +String currencyCode
        +String targetCurrencyCode
        +String feed
        +String feedURL
        +List~SecurityPrice~ prices
        +LatestSecurityPrice latest
        +boolean isRetired
        +String onlineId
        +String note
        +Attributes attributes
    }
    
    Security "1" --> "*" SecurityPrice : contains
    Security "1" --> "0..1" LatestSecurityPrice : contains
    Security --> "0..1" String : calendar
```

### Security Properties

Securities are characterized by several key properties:

- **Identifiers**: ISIN, ticker symbol, WKN (German securities identifier)
- **Currency**: The currency in which the security is traded
- **Price feed**: Configuration for automatic price updates
- **Attributes**: Extensible custom attributes

The `Security` class implements a method to check if it represents an exchange rate through the `isExchangeRate()` method, which is determined based on properties like `targetCurrencyCode`.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java:32-687]()

### Security Management

Securities are managed centrally through the `Client` class, which maintains a list of all securities in the portfolio:

```mermaid
classDiagram
    Client "1" --> "*" Security : contains
    Client "1" --> "*" Account : contains
    Client "1" --> "*" Portfolio : contains
    Client "1" --> "*" Watchlist : contains
    
    class Client {
        +String baseCurrency
        +List~Security~ securities
        +List~Account~ accounts
        +List~Portfolio~ portfolios
        +void addSecurity(Security)
        +void removeSecurity(Security)
        +List~Security~ getActiveSecurities()
    }
```

The `Client` class provides methods for adding, removing, and retrieving securities. The `getActiveSecurities()` method returns securities that are not marked as retired, which is a useful way to filter out securities that are no longer actively used.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Client.java:24-687]()

## Price Model

Securities maintain historical price data through a list of `SecurityPrice` objects, as well as a reference to the latest price data.

```mermaid
classDiagram
    class SecurityPrice {
        +LocalDate date
        +long value
        +SecurityPrice(LocalDate, long)
        +getDate() LocalDate
        +getValue() long
    }
    
    class LatestSecurityPrice {
        +static long NOT_AVAILABLE
        +LocalDate date
        +long value
        +long high
        +long low
        +long volume
    }
    
    SecurityPrice <|-- LatestSecurityPrice
```

### Price Representation

Prices are stored as `long` values using a fixed-point representation to avoid floating-point precision issues. The `Values` class provides utilities for converting between these internal values and human-readable formats:

- The base unit is typically 1/100,000 of the currency unit (5 decimal places)
- This allows for precise representation of small price changes
- For display, these values are formatted according to the appropriate currency format

### Latest Price Data

The `LatestSecurityPrice` class extends `SecurityPrice` with additional information often available for the most recent quote:

- High and low prices for the period
- Trading volume
- A constant `NOT_AVAILABLE` is defined for cases where these extended values aren't available

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java:301-575]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:56-85]()

## Quote Feed System

Portfolio Performance uses a pluggable quote feed system to retrieve price data from various sources. This is implemented through the `QuoteFeed` interface and its various implementations.

```mermaid
classDiagram
    class QuoteFeed {
        <<interface>>
        +String getId()
        +String getName()
        +Optional~LatestSecurityPrice~ getLatestQuote(Security)
        +QuoteFeedData getHistoricalQuotes(Security, boolean)
        +QuoteFeedData previewHistoricalQuotes(Security)
    }
    
    QuoteFeed <|.. YahooFinanceQuoteFeed
    QuoteFeed <|.. HTMLTableQuoteFeed
    QuoteFeed <|.. ManualQuoteFeed
    QuoteFeed <|.. YahooFinanceAdjustedCloseQuoteFeed
    
    class YahooFinanceQuoteFeed {
        +String ID = "YAHOO"
        +Optional~LatestSecurityPrice~ getLatestQuote(Security)
        +QuoteFeedData getHistoricalQuotes(Security, boolean)
        #QuoteFeedData extractQuotes(String)
    }
    
    class HTMLTableQuoteFeed {
        +String ID = "GENERIC_HTML_TABLE"
        -PageCache cache
        -Column[] COLUMNS
    }
    
    class ManualQuoteFeed {
        +String ID = "MANUAL"
    }
```

### Available Quote Feeds

The application includes several quote feed implementations:

1. **YahooFinanceQuoteFeed**: Fetches data from Yahoo Finance API
2. **YahooFinanceAdjustedCloseQuoteFeed**: Similar to above but uses adjusted close prices
3. **HTMLTableQuoteFeed**: Parses HTML tables from websites to extract price data
4. **ManualQuoteFeed**: Allows users to enter prices manually

Each security can be configured with a specific feed for historical data (`feed`, `feedURL`) and optionally a different feed for latest quotes (`latestFeed`, `latestFeedURL`).

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java:13-84]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java:42-319]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:54-353]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java:8-27]()

## Price Fetching Process

The process of updating security prices involves several steps:

```mermaid
sequenceDiagram
    participant UI as "UI Components"
    participant Security
    participant QuoteFeed
    participant ExternalAPI as "External API"
    
    UI->>Security: request price update
    Security->>QuoteFeed: getLatestQuote(security)
    alt Using YahooFinanceQuoteFeed
        QuoteFeed->>ExternalAPI: HTTP request to Yahoo API
        ExternalAPI-->>QuoteFeed: JSON response
        QuoteFeed->>QuoteFeed: parse JSON data
    else Using HTMLTableQuoteFeed
        QuoteFeed->>ExternalAPI: HTTP request to website
        ExternalAPI-->>QuoteFeed: HTML response
        QuoteFeed->>QuoteFeed: parse HTML table
    end
    QuoteFeed-->>Security: LatestSecurityPrice
    Security->>Security: setLatest(price)
    Security-->>UI: price updated
```

### YahooFinanceQuoteFeed Implementation

The YahooFinanceQuoteFeed fetches data from Yahoo Finance's API:

1. Makes HTTP requests to Yahoo Finance API endpoints
2. Parses the JSON response to extract price information
3. Converts the data into `LatestSecurityPrice` objects
4. Returns the price data to the caller

The implementation includes logic to handle different time ranges and retry mechanisms.

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java:67-101]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java:50-68]()

### HTMLTableQuoteFeed Implementation

The HTMLTableQuoteFeed is a flexible parser that can extract price data from arbitrary HTML tables:

1. Makes HTTP requests to the configured URL
2. Parses the HTML to locate tables
3. Uses configurable column patterns to identify date, price, volume, etc.
4. Extracts and converts data into `LatestSecurityPrice` objects

This feed is particularly useful for sources that don't provide an API but display price data in HTML tables.

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:92-421]()

## Price Operations

The `Security` class provides several methods for managing and retrieving price data:

### Adding and Setting Prices

```java
// Add a historical price point
boolean addPrice(SecurityPrice price)

// Set the latest price
boolean setLatest(LatestSecurityPrice price)

// Get the price on a specific date
SecurityPrice getSecurityPrice(LocalDate requestedDate)

// Get the latest two prices for calculating changes
Optional<Pair<SecurityPrice, SecurityPrice>> getLatestTwoSecurityPrices()
```

When adding a price, the system checks for duplicates based on the date. If a price for the same date already exists, it will be replaced only if the value is different.

### Price Lookups

The system provides methods to find prices for specific dates:

- `getSecurityPrice(LocalDate)`: Returns the price on the specified date or the last known price before that date
- `getLatestTwoSecurityPrices()`: Returns the latest price and the one before it, useful for calculating price changes

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Security.java:775-863]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/model/SecurityTest.java:75-93]()

## User Interface Components

Portfolio Performance provides several UI components for displaying and managing securities and their prices:

```mermaid
classDiagram
    AbstractFinanceView <|-- SecurityListView
    AbstractFinanceView <|-- SecuritiesPerformanceView
    
    SecurityListView --> SecuritiesTable
    
    class SecurityListView {
        -SecuritiesTable securities
        -List~Predicate~ filter
        -Watchlist watchlist
    }
    
    class SecuritiesTable {
        -TableViewer securities
        -ShowHideColumnHelper support
        -void updateQuotes(Security)
        -void addColumnLatestPrice()
        -void addQuoteDeltaColumn()
    }
    
    class SecuritiesPerformanceView {
        -TableViewer securities
        -Model model
        -ReportingPeriodDropDown dropDown
    }
```

### Securities List View

The SecurityListView displays a list of all securities or securities in a watchlist. It provides features such as:

- Filtering securities based on various criteria (active/inactive, type, etc.)
- Displaying latest prices and price changes
- Initiating price updates
- Contextual operations through a right-click menu

Sources: 
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityListView.java:68-577]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesTable.java:114-492]()

### Securities Performance View

The SecuritiesPerformanceView shows the performance of securities over selected time periods, including:

- Absolute and percentage returns
- Cost basis information
- Performance metrics like IRR (Internal Rate of Return)
- Aggregated performance data

Sources: 
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesPerformanceView.java:124-330]()

### Statement of Assets Viewer

The StatementOfAssetsViewer provides a comprehensive view of all assets, including securities and their current values:

- Grouping by security types or taxonomies
- Current market values
- Allocation percentages
- Various performance metrics

Sources: 
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsViewer.java:124-445]()

## Security Operations

The application provides various operations for managing securities and their prices:

### Creating and Editing Securities

Users can create new securities through the UI, providing information such as:
- Name, ISIN, ticker symbol
- Currency
- Quote feed configuration

### Price Updates

Prices can be updated manually or automatically:

- Manual entry of price data
- Automatic updates through configured quote feeds
- Batch updates for multiple securities

### Security Context Menu

The SecurityContextMenu provides operations on securities such as:
- Buying and selling transactions
- Dividend entries
- Stock splits
- Custom events

Sources: 
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecurityContextMenu.java:27-119]()

## ISIN Validation

The application includes functionality to validate ISIN (International Securities Identification Number) codes:

```java
// Check if an ISIN is valid
boolean isValid(String isin)
```

The validation includes:
- Length check (must be 12 characters)
- Checksum validation
- Exception handling for certain institutional codes

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/Isin.java:7-54]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/util/IsinTest.java:11-23]()

## Data Persistence

Securities and their prices are part of the client model that is serialized and deserialized when saving and loading portfolio files:

- The `ClientFactory` handles the serialization process
- Security prices are stored in the same file as the client data
- The model supports upgrade paths for older file versions

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/ClientFactory.java:92-922]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.bootstrap/Application.e4xmi](name.abuchen.portfolio.bootstrap/Application.e4xmi)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java)

</details>



This section documents the user interface architecture and components of Portfolio Performance. The UI system is built on the Eclipse RCP platform and provides views for portfolio management, performance analysis, and data visualization. It also includes dialogs and wizards for importing and exporting data, configuring settings, and managing portfolio components.

For information about the underlying data structures that the UI displays, see [Core Data Model](#3).

## Eclipse E4 Architecture

Portfolio Performance uses the Eclipse E4 (Eclipse 4) application model for its UI architecture. The application structure is defined in the Application.e4xmi file.

```mermaid
graph TD
    App["Application (name.abuchen.portfolio.ui.application)"] --> AppModel["Application Model (Application.e4xmi)"]
    AppModel --> MainWindow["Main Window (name.abuchen.portfolio.ui.window.mainwindow)"]
    MainWindow --> PartStack["Part Stack (name.abuchen.portfolio.ui.partstack.main)"]
    PartStack --> WelcomePart["Welcome Part (name.abuchen.portfolio.ui.part.welcome)"]
    PartStack --> ClientEditorPart["Client Editor Part"]
    PartStack --> ErrorLogPart["Error Log Part (name.abuchen.portfolio.ui.part.errorlog)"]
    App --> UIServices["UI Services"]
    UIServices --> CommandService["Command Service"]
    UIServices --> EventService["Event Service"]
    UIServices --> ContextService["Context Service"]
```

Sources:
- [name.abuchen.portfolio.bootstrap/Application.e4xmi]()

The E4 model defines:
- The main application window
- The part stack containing various views
- Parts for Welcome, Client Editor, and Error Log
- Main menu structure with File, Edit, Online, Window, and Help menus
- Commands, handlers, and bindings for user interactions

## Main UI Components

The main window contains various views organized into tabs that provide different perspectives on portfolio data.

```mermaid
graph TD
    MainWindow["Main Window"] --> PartStack["Part Stack"]
    PartStack --> WelcomePart["Welcome Part"]
    PartStack --> ClientEditor["Client Editor"]
    ClientEditor --> GeneralData["General Data Tab (ClientEditorLabelGeneralData)"]
    ClientEditor --> Holdings["Holdings Tab (ClientEditorLabelHoldings)"]
    ClientEditor --> Performance["Performance Tab (ClientEditorLabelPerformance)"]
    ClientEditor --> Chart["Chart Tab (ClientEditorLabelChart)"]
    ClientEditor --> Reports["Reports Tab (ClientEditorLabelReports)"]
    ClientEditor --> ReturnsVolatility["Returns/Volatility Tab (ClientEditorLabelReturnsVolatility)"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:80-87]()
- [name.abuchen.portfolio.bootstrap/Application.e4xmi]()

### Welcome Part

The `WelcomePart` is displayed when the application starts or when no files are open. It provides options to:
- Create a new portfolio file
- Open an existing file
- Access recently used files
- View help resources and samples
- Configure application settings

### Client Editor

The Client Editor is the main interface for viewing and managing portfolio data. It's organized into tabs:

| Tab | Message Key | Description |
|-----|-------------|-------------|
| General Data | ClientEditorLabelGeneralData | Portfolio overview and master data |
| Holdings | ClientEditorLabelHoldings | Current portfolio positions |
| Performance | ClientEditorLabelPerformance | Performance metrics and calculations |
| Chart | ClientEditorLabelChart | Data visualization via charts |
| Reports | ClientEditorLabelReports | Standardized reports and analyses |
| Returns/Volatility | ClientEditorLabelReturnsVolatility | Risk-return analysis |

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:80-87]()

## Internationalization

Portfolio Performance supports multiple languages through Eclipse's Native Language Support (NLS) system. The `Messages` class provides access to localized strings based on the user's locale.

```mermaid
graph TD
    UIComponent["UI Component"] --> MessageField["Messages.fieldName"]
    MessageField --> NLS["NLS.initializeMessages()"]
    NLS --> LocaleDetection["Locale Detection"]
    LocaleDetection --> MessageProperties["messages_*.properties"]
    MessageProperties --> English["messages.properties (English)"]
    MessageProperties --> German["messages_de.properties (German)"]
    MessageProperties --> French["messages_fr.properties (French)"]
    MessageProperties --> Other["Other languages..."]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java:1-8]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties]()

The application currently supports multiple languages including:

| Language | File |
|----------|------|
| English (default) | messages.properties |
| German | messages_de.properties |
| French | messages_fr.properties |
| Spanish | messages_es.properties |
| Dutch | messages_nl.properties |
| Italian | messages_it.properties |
| Portuguese | messages_pt.properties |
| Russian | messages_ru.properties |
| Czech | messages_cs.properties |
| Slovak | messages_sk.properties |
| Polish | messages_pl.properties |

The `Messages` class is automatically generated with static fields for all UI strings:

```java
public class Messages extends NLS
{
    private static final String BUNDLE_NAME = "name.abuchen.portfolio.ui.messages";
    public static String AboutText;
    public static String AboutTextDeveloped;
    // ... more string fields
    
    static {
        NLS.initializeMessages(BUNDLE_NAME, Messages.class);
    }
}
```

## Table and Column Management

Tables are a fundamental UI component for displaying portfolio data. JFace's `TableViewer` is used extensively throughout the application to display:

- Securities listings
- Account transactions
- Performance metrics
- Holdings
- Import/export data

```mermaid
graph TD
    TableViewer["TableViewer"] --> TableViewerColumn["TableViewerColumn"]
    TableViewerColumn --> ColumnLabelProvider["ColumnLabelProvider"]
    ColumnLabelProvider --> getText["getText()"]
    ColumnLabelProvider --> getImage["getImage()"]
    TableViewer --> ColumnViewerToolTipSupport["ColumnViewerToolTipSupport"]
    TableViewer --> TableColumnLayout["TableColumnLayout"]
    TableColumnLayout --> ColumnPixelData["ColumnPixelData/ColumnWeightData"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java:15-37]()

Each table column is defined with:
- A unique identifier
- A translatable label (from Messages)
- A tooltip description
- A label provider for rendering content
- Sorting behavior
- Width constraints

The application provides over 100 different column types for different views, with configurable visibility:

| Column Type | Message Key | Description |
|-------------|-------------|-------------|
| Security | ColumnSecurity | Security name |
| ISIN | ColumnISIN | International Securities ID |
| Quote | ColumnQuote | Current price |
| Shares | ColumnShares | Number of shares |
| Market Value | ColumnMarketValue | Current value |
| Purchase Value | ColumnPurchaseValue | Acquisition cost |
| Performance | ColumnAbsolutePerformance | Performance metrics |
| Dividends | ColumnDividendPayment | Dividend information |

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:90-760]()

## Data Import/Export

One of the key UI features is the ability to import and export data. The application provides specialized wizards for different import sources.

```mermaid
graph LR
    User["User"] --> ImportAction["Import Action"]
    ImportAction --> SelectSource["Select Source (PDF/CSV)"]
    SelectSource --> Extractor["Extractor (Extractor.java)"]
    Extractor --> Items["Extracted Items"]
    Items --> ReviewPage["Review Page (ReviewExtractedItemsPage)"]
    ReviewPage --> Validation["Data Validation"]
    Validation --> ClientModel["Client Model Update"]
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java]()

The import workflow includes:

1. Selection of import type (PDF, CSV, etc.)
2. File selection
3. Data extraction with appropriate extractor
4. Review of extracted items in a wizard page
5. Validation and modification of items
6. Import into the client model

The `ReviewExtractedItemsPage` provides a table to review extracted items with columns for:
- Item type (security, transaction, etc.)
- Date
- Amount
- Security
- Error messages

It allows users to:
- Fix validation errors
- Exclude specific items
- Add missing data
- Match securities to existing database entries

## Chart Components

The application provides rich visualization capabilities through its chart components.

```mermaid
graph TD
    ChartTab["Chart Tab"] --> ChartConfigurator["Chart Configurator"]
    ChartConfigurator --> AddSeries["Add Series (ChartSeriesPickerAddItem)"]
    ChartConfigurator --> AddBenchmark["Add Benchmark (ChartSeriesPickerAddBenchmark)"]
    ChartConfigurator --> StyleOptions["Style Options"]
    StyleOptions --> LineStyle["Line Style (ChartSeriesPickerLineStyle)"]
    StyleOptions --> LineWidth["Line Width (ChartSeriesPickerLineWidth)"]
    StyleOptions --> ShowArea["Show Area (ChartSeriesPickerShowArea)"]
    StyleOptions --> Color["Color (ChartSeriesPickerColor)"]
    ChartConfigurator --> PositionOptions["Position Options"]
    PositionOptions --> BringToFront["Bring to Front (ChartBringToFront)"]
    PositionOptions --> SendToBack["Send to Back (ChartSendToBack)"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:59-79]()

The chart system provides:

- Multiple chart types (line, bar, pie, stacked)
- Customizable series
- Benchmark comparisons
- Color and style options
- Layer ordering
- Interactive tooltips
- Zoom and pan capabilities
- Export options

When configuring charts, users can:
- Add and remove data series
- Add benchmark data for comparison
- Modify line styles, widths, and colors
- Show filled areas under lines
- Bring important series to the front
- Sort elements alphabetically

## Dialog and Wizard System

The UI uses JFace's dialog and wizard framework for complex user interactions. Important wizards include:

1. **Import Wizards**: For CSV, PDF, and other data sources
2. **Export Wizards**: For exporting data to various formats
3. **Edit Wizards**: For securities, accounts, and other entities
4. **Configuration Wizards**: For settings and preferences

```mermaid
graph TD
    Wizard["Wizard"] --> WizardPages["Wizard Pages"]
    WizardPages --> Page1["First Page"]
    WizardPages --> Page2["Second Page"]
    WizardPages --> PageN["Additional Pages"]
    Wizard --> WizardDialog["WizardDialog"]
    WizardDialog --> ValidateInput["Input Validation"]
    WizardDialog --> NavigationButtons["Navigation Buttons"]
    NavigationButtons --> Back["Back"]
    NavigationButtons --> Next["Next"]
    NavigationButtons --> Finish["Finish"]
    NavigationButtons --> Cancel["Cancel"]
```

Sources:
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java]()

Each wizard typically consists of:
- An introduction page explaining the process
- One or more data input/selection pages
- Review and confirmation pages
- Completion summary

The wizards provide validation, error messages, and help text to guide users through complex workflows.

## Menu and Command Structure

The application uses Eclipse's command framework to implement user actions. Commands have:

- A unique ID
- A handler implementation
- Keyboard shortcuts (optional)
- Menu and toolbar placements

Main menu categories include:

| Menu | Description |
|------|-------------|
| File | File operations (new, open, save, import, export) |
| Edit | Editing operations (copy, paste, preferences) |
| Online | Web-based operations (updates, quote feeds) |
| Window | Window management |
| Help | Help resources, about dialog |

Sources:
- [name.abuchen.portfolio.bootstrap/Application.e4xmi]()
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties]()

## Conclusion

The Portfolio Performance UI is built on Eclipse E4 to provide a feature-rich and extensible user interface. Through a combination of views, tables, charts, and wizards, it offers comprehensive portfolio management capabilities while maintaining flexibility and customization options. The internationalization support makes the application accessible to users in multiple languages, and the component-based architecture allows for ongoing enhancement and expansion.

---

# Page: Views

# Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java](name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java)
- [name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml](name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/AbstractChartToolTip.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/AbstractChartToolTip.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ChartUtil.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ChartUtil.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/PlainChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/PlainChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChartToolTip.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChartToolTip.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedChartCSVExporter.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedChartCSVExporter.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedTimelineChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedTimelineChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChartToolTip.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChartToolTip.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/ColoredLabel.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/ColoredLabel.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/StyledLabel.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/StyledLabel.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountBalanceChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountBalanceChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/StackedChartViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/StackedChartViewer.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/InvestmentVehicle.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/InvestmentVehicle.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java)

</details>



This document describes the view system in Portfolio Performance, focusing on the major view components that display financial data to users. For information about the underlying data models that support these views, see [Core Data Model](#3).

Portfolio Performance uses the Eclipse RCP (Rich Client Platform) architecture and SWT (Standard Widget Toolkit) for its user interface. Views are the primary components that display data and visualizations to users. Each view specializes in presenting different aspects of financial information, from performance calculations to asset statements and security charts.

## View Architecture

The view system in Portfolio Performance follows a hierarchical structure with several abstract base classes that provide common functionality, which specific views then extend and customize.

```mermaid
classDiagram
    class AbstractFinanceView
    class AbstractHistoricView
    AbstractFinanceView <|-- AbstractHistoricView
    AbstractFinanceView <|-- StatementOfAssetsView
    AbstractHistoricView <|-- PerformanceView
    
    class SecuritiesChart
    
    AbstractFinanceView : +addButtons(ToolBarManager)
    AbstractFinanceView : +createBody(Composite)
    AbstractFinanceView : +notifyModelUpdated()
    AbstractFinanceView : #addPanePages(List~InformationPanePage~)
    
    AbstractHistoricView : +reportingPeriodUpdated()
    AbstractHistoricView : +updateTitle(String)
    
    StatementOfAssetsView : -StatementOfAssetsViewer assetViewer
    StatementOfAssetsView : -Optional~LocalDate~ snapshotDate
    
    PerformanceView : -TreeViewer calculation
    PerformanceView : -StatementOfAssetsViewer snapshotStart
    PerformanceView : -StatementOfAssetsViewer snapshotEnd
    PerformanceView : -TableViewer earnings
    
    SecuritiesChart : -TimelineChart chart
    SecuritiesChart : -EnumSet~ChartDetails~ chartConfig
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java)

## Key Views

### Statement of Assets View

The Statement of Assets View displays a comprehensive overview of all assets across accounts and portfolios at a specific point in time. It's implemented in the `StatementOfAssetsView` class which extends `AbstractFinanceView`.

```mermaid
flowchart TD
    StatementOfAssetsView["StatementOfAssetsView"] --> ClientSnapshot["ClientSnapshot"]
    ClientSnapshot --> AccountSnapshots["AccountSnapshots"]
    ClientSnapshot --> PortfolioSnapshots["PortfolioSnapshots"]
    AccountSnapshots --> AccountTableViewer["Account Table Viewer"]
    PortfolioSnapshots --> SecuritiesTableViewer["Securities Table Viewer"]
    AccountTableViewer --> StatementUI["Statement of Assets UI"]
    SecuritiesTableViewer --> StatementUI
```

Key features:
- Date-specific view of assets (can be current date or historical)
- Currency conversion for multi-currency portfolios
- Grouping of assets by taxonomy
- Customizable columns through a Show/Hide Column helper

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java), [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java)

### Performance View

The Performance View analyzes and displays portfolio performance over a specified time period. It's implemented in the `PerformanceView` class which extends `AbstractHistoricView`.

```mermaid
flowchart TD
    PerformanceView["PerformanceView"] --> ClientPerformanceSnapshot["ClientPerformanceSnapshot"]
    ClientPerformanceSnapshot --> Categories["Performance Categories"]
    ClientPerformanceSnapshot --> Transactions["Transaction Lists"]
    Categories --> CalculationTree["Calculation Tree View"]
    Transactions --> TransactionTable["Transaction Table Views"]
    CalculationTree --> TabFolder["CTabFolder UI"]
    TransactionTable --> TabFolder
```

The Performance View presents data in multiple tabs:
1. **Calculation** - Shows performance breakdown by category
2. **Assets at Start** - Displays asset allocation at the beginning of the period
3. **Assets at End** - Shows asset allocation at the end of the period
4. **Earnings** - Lists all dividend and interest transactions
5. **Earnings by Account** - Groups earnings by account
6. **Taxes** - Lists all tax-related transactions
7. **Fees** - Lists all fee transactions

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java), [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java)

### Securities Chart

The Securities Chart displays historical price data and related information for securities. Unlike the other views, it's not a standalone view but a component used within other views. It's implemented in the `SecuritiesChart` class.

```mermaid
flowchart TD
    SecuritiesChart["SecuritiesChart"] --> TimelineChart["TimelineChart"]
    TimelineChart --> SWTChart["SWT Chart"]
    SecuritiesChart --> ChartConfig["ChartDetails Configuration"]
    SecuritiesChart --> IntervalSelection["Interval Selection"]
    SecuritiesChart --> MarkerLines["Event Marker Lines"]
    TimelineChart --> ChartToolTip["TimelineChartToolTip"]
```

The Securities Chart offers extensive customization through the `ChartDetails` enum:

| Category | Options |
|----------|---------|
| Chart Scaling | Linear, Logarithmic |
| Chart Development | Closing, Purchase Price, Purchase Price Moving Average |
| Chart Markers | Investments, Shares Held, Dividends, Events, Extremes, FIFO Purchase, Moving Average Purchase |
| Chart Indicators | Bollinger Bands, MACD |
| Moving Averages | SMA/EMA with various periods (5, 20, 30, 38, 50, 90, 100, 200 days) |
| Settings | Show Marker Lines, Data Labels, Missing Trading Days, etc. |

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java)

## Common Components

### Timeline Chart

The `TimelineChart` class is a core visualization component used across multiple views. It extends the SWT Chart component with financial-specific features.

```mermaid
classDiagram
    class TimelineChart {
        -List~MarkerLine~ markerLines
        -List~NonTradingDayMarker~ nonTradingDayMarkers
        -ChartToolsManager chartTools
        -TimelineChartToolTip toolTip
        -ChartContextMenu contextMenu
        +addMarkerLine(LocalDate, Color, String)
        +addDateSeries(String, LocalDate[], double[], Color, String)
        +addDateBarSeries(String, LocalDate[], double[], String)
        +adjustRange()
    }
    
    class TimelineChartToolTip {
        -Function~Object, String~ xAxisFormat
        -Format defaultValueFormat
        -Map~String, Format~ overrideValueFormat
        +enableCategory(boolean)
        +reverseLabels(boolean)
        +setXAxisFormat(Function)
        +addSeriesExclude(String)
    }
    
    TimelineChart --> TimelineChartToolTip : uses
```

Key features:
- Time axis with proper date formatting
- Support for marker lines (for events like purchases, sales, dividends)
- Non-trading day highlighting
- Customizable tooltips
- Multiple axis support for displaying different scales

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChartToolTip.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChartToolTip.java)

### Show/Hide Column Helper

Many views incorporate tables with customizable columns. The `ShowHideColumnHelper` class provides this functionality across views.

```mermaid
flowchart TD
    ShowHideColumnHelper["ShowHideColumnHelper"] --> PreferenceStore["PreferenceStore"]
    ShowHideColumnHelper --> TableViewer["TableViewer/TreeViewer"]
    ShowHideColumnHelper --> ColumnLayout["ColumnLayout"]
    ShowHideColumnHelper --> Columns["Column Definitions"]
    Columns --> ColumnVisibility["Column Visibility"]
    Columns --> ColumnOrder["Column Order"]
    Columns --> ColumnWidth["Column Width"]
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:480-560](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:480-560)

## Data Flow

The views in Portfolio Performance follow the Model-View-Controller pattern where:
1. The models are snapshot classes (`ClientSnapshot`, `ClientPerformanceSnapshot`, etc.)
2. The controllers are the view classes themselves
3. The views are SWT/JFace components like tables, trees, and charts

```mermaid
flowchart TD
    Client["Client Model"] --> Snapshots["Snapshot Generators"]
    Snapshots --> ClientSnapshot["ClientSnapshot"]
    Snapshots --> PerformanceSnapshot["ClientPerformanceSnapshot"]
    Snapshots --> PortfolioSnapshots["PortfolioSnapshot"]
    
    ClientSnapshot --> StatementOfAssetsView["StatementOfAssetsView"]
    PerformanceSnapshot --> PerformanceView["PerformanceView"]
    PortfolioSnapshots --> SecuritiesChart["SecuritiesChart"]
    
    StatementOfAssetsView --> Tables["SWT Tables/Trees"]
    PerformanceView --> TabFolders["CTabFolders"]
    SecuritiesChart --> Charts["TimelineChart"]
    
    Tables --> UserInterface["User Interface"]
    TabFolders --> UserInterface
    Charts --> UserInterface
```

The flow of data:
1. Raw model data (`Client`, `Account`, `Portfolio`, `Security`, etc.) is processed into snapshots
2. Snapshots represent point-in-time or period calculations
3. Views consume snapshots and display their data using SWT/JFace components
4. User interaction (selection, filtering, etc.) triggers updates to views

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java), [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java), [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java)

## View Interaction

Views in Portfolio Performance can interact with each other through:

1. **Selection Service**: When a user selects an item in one view, other views can react to that selection

```mermaid
sequenceDiagram
    participant User
    participant PerformanceView
    participant SelectionService
    participant SecuritiesChart
    
    User->>PerformanceView: Select security
    PerformanceView->>SelectionService: setSelection(SecuritySelection)
    SelectionService->>SecuritiesChart: notifyListeners()
    SecuritiesChart->>SecuritiesChart: updateChart()
```

2. **Context System**: Views can share data through a context mechanism

```mermaid
sequenceDiagram
    participant PerformanceView
    participant Context
    participant OtherView
    
    PerformanceView->>Context: setToContext(FILTERED_CLIENT, filteredClient)
    OtherView->>Context: getFromContext(FILTERED_CLIENT)
    Context->>OtherView: Return filteredClient
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:405-410](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:405-410), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java:175-205](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java:175-205)

## Formatting and Value Display

Views consistently format monetary values, percentages, dates, and other values using the `Values` class, which provides formatters for different types of financial data.

| Value Type | Formatter | Example Format |
|------------|-----------|----------------|
| Money | Values.Money | "EUR 1,234.56" |
| Quote | Values.Quote | "12.345" |
| Percentage | Values.Percent | "12.34%" |
| Date | Values.Date | "31 Dec 2022" |
| Shares | Values.Share | "123.45678" |

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java)

## Customization and User Preferences

Views in Portfolio Performance are highly customizable. User preferences for views are stored in the Eclipse preference store and include:
- Column visibility, order, and width
- Chart configurations
- Time intervals for historical data
- Currency display options
- Filtering options

These preferences are persisted across application sessions, allowing users to maintain their preferred view configurations.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java:680-700](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java:680-700), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java:140-160](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java:140-160)

---

# Page: Charts and Visualization

# Charts and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/AbstractChartToolTip.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/AbstractChartToolTip.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ChartUtil.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ChartUtil.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/PlainChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/PlainChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChartToolTip.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChartToolTip.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedChartCSVExporter.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedChartCSVExporter.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedTimelineChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedTimelineChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChartToolTip.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChartToolTip.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/ColoredLabel.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/ColoredLabel.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/StyledLabel.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/StyledLabel.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountBalanceChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountBalanceChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/StackedChartViewer.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/StackedChartViewer.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/InvestmentVehicle.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/InvestmentVehicle.java)

</details>



This page documents the charting and visualization system used throughout Portfolio Performance. It covers the architecture of the charting framework, the different types of charts available, and how they're configured and customized. For information about specific views that use charts, see [Views](#4.1).

## 1. Chart Architecture Overview

Portfolio Performance's visualization system is built on top of the SWT Chart library (Eclipse SWTChart), with numerous extensions to support financial data visualization. The chart system consists of several specialized chart types, an interactive tooltip system, and utilities for rendering and exporting.

```mermaid
classDiagram
    direction TB
    Chart <|-- TimelineChart
    Chart <|-- StackedTimelineChart
    Chart <|-- ScatterChart
    Chart <|-- PlainChart
    TimelineChart <-- SecuritiesChart : uses
    AbstractChartToolTip <|-- TimelineChartToolTip
    AbstractChartToolTip <|-- ScatterChartToolTip
    TimelineChart o-- TimelineChartToolTip
    StackedTimelineChart o-- TimelineChartToolTip
    ScatterChart o-- ScatterChartToolTip
    
    class Chart {
        +getAxisSet()
        +getLegend()
        +getPlotArea()
    }
    
    class TimelineChart {
        +addDateSeries()
        +addMarkerLine()
        +getToolTip()
    }
    
    class StackedTimelineChart {
        +addSeries()
        +setDates()
    }
    
    class ScatterChart {
        +addScatterSeries()
    }
    
    class AbstractChartToolTip {
        #getFocusObjectAt()
        #createComposite()
    }
    
    class TimelineChartToolTip {
        +overrideValueFormat()
        +addSeriesExclude()
    }
    
    class SecuritiesChart {
        +IntervalOption
        +ChartDetails
        +updateChart()
    }
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java:35-403](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedTimelineChart.java:28-155](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChart.java:20-133](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/AbstractChartToolTip.java:19-194]()

## 2. Base Chart Classes

### 2.1 TimelineChart

The `TimelineChart` class is the primary chart implementation for time-based data visualization. It extends SWT's Chart class and provides specialized functionality for financial time series data.

Key features:
- Time grid with automatic scaling
- Multiple Y-axes support
- Marker lines for significant dates or values
- Non-trading day indicators
- Integrated tooltip system

```mermaid
flowchart TD
    subgraph "TimelineChart Components"
        TC["TimelineChart"]
        TT["TimelineChartToolTip"]
        PP["PaintListeners"]
        ML["MarkerLines"]
        MM["MarkerManager"]
        Grid["TimeGrid"]
        NT["NonTradingDayMarkers"]
    end
    
    TC --> TT
    TC --> PP
    TC --> ML
    TC --> MM
    TC --> Grid
    TC --> NT
    
    subgraph "Interactive Features"
        ZW["ZoomMouseWheelListener"]
        MK["MovePlotKeyListener"]
        ZA["ZoomInAreaListener"]
        CM["ChartContextMenu"]
    end
    
    TC --> ZW
    TC --> MK
    TC --> ZA
    TC --> CM
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java:35-127](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java:157-183]()

### 2.2 StackedTimelineChart

The `StackedTimelineChart` implements stacked area charts for visualizing portfolio allocation or category breakdown over time. It's primarily used for showing how the composition of a portfolio changes over time.

Key features:
- Stacked series display
- Date-based categorization
- Percentage-based visualization
- Customizable legend

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedTimelineChart.java:28-155](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java:41-349]()

### 2.3 ScatterChart

The `ScatterChart` provides functionality for displaying correlations between two variables. It's used for risk/return analysis and other comparative visualizations.

Key features:
- Scatter plot with customizable point styles
- Highlighting of coordinate axes (0,0)
- Specialized tooltip showing point details

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChart.java:20-133](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChartToolTip.java:17-86]()

## 3. Securities Chart

The `SecuritiesChart` is a specialized implementation focused on security price visualization with numerous financial indicators and customization options.

```mermaid
flowchart TD
    SC["SecuritiesChart"]
    
    subgraph "Chart Components"
        TL["TimelineChart"]
        TT["TimelineChartToolTip"]
        CC["ChartConfig"]
    end
    
    SC --> TL
    SC --> TT
    SC --> CC
    
    subgraph "Chart Details"
        Scaling["Scaling: Linear/Log"]
        Dev["Development: Closing/FIFO/MA"]
        Markers["Markers: Investments/Dividends/Events"]
        Indicators["Indicators: Bollinger Bands/MACD"]
        MA["Moving Averages: SMA/EMA"]
    end
    
    CC --> Scaling
    CC --> Dev
    CC --> Markers
    CC --> Indicators
    CC --> MA
    
    subgraph "Interval Options"
        Intervals["M1/M2/M6/Y1/Y2/Y3/Y5/Y10/YTD/H/ALL"]
    end
    
    SC --> Intervals
```

### 3.1 Chart Intervals

The `SecuritiesChart` supports various predefined time intervals for viewing security performance:

| Interval | Description | Implementation |
|----------|-------------|----------------|
| M1 | 1 month | Current date minus 1 month |
| M2 | 2 months | Current date minus 2 months |
| M6 | 6 months | Current date minus 6 months |
| Y1 | 1 year | Current date minus 1 year |
| Y2 | 2 years | Current date minus 2 years |
| Y3 | 3 years | Current date minus 3 years |
| Y5 | 5 years | Current date minus 5 years |
| Y10 | 10 years | Current date minus 10 years |
| YTD | Year to date | January 1st to current date |
| H | Holding period | First transaction to current date (or last transaction) |
| ALL | All available data | First to last available price point |

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java:155-238]()

### 3.2 Chart Details and Customization

The chart provides extensive customization options organized into categories:

1. **Chart Scaling**
   - Linear scaling
   - Logarithmic scaling

2. **Chart Development Visualization**
   - Closing prices
   - Purchase price (FIFO method)
   - Purchase price moving average

3. **Markers**
   - Investment (buy/sell transactions)
   - Shares held
   - Dividends
   - Events (stock splits, etc.)
   - High/low extremes
   - Purchase prices (FIFO)
   - Purchase prices (moving average)
   - Price limits

4. **Technical Indicators**
   - Bollinger Bands
   - MACD (Moving Average Convergence Divergence)

5. **Moving Averages**
   - Simple Moving Averages (5, 20, 30, 38, 50, 90, 100, 200 days)
   - Exponential Moving Averages (5, 20, 30, 38, 50, 90, 100, 200 days)

6. **Display Settings**
   - Marker lines
   - Data labels for investments/dividends/extremes
   - Missing trading days highlighting
   - Percentage axis
   - Horizontal grid lines

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java:241-295](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java:734-794]()

## 4. Chart Tooltip System

The chart tooltip system provides interactive data exploration capabilities. When users interact with charts, tooltips display relevant information about the data points.

```mermaid
classDiagram
    AbstractChartToolTip <|-- TimelineChartToolTip
    AbstractChartToolTip <|-- ScatterChartToolTip
    TimelineChartToolTip -- TimelineSeriesModel : uses
    
    class AbstractChartToolTip {
        #Shell tip
        #Object focus
        #handleEvent(Event)
        #getFocusObjectAt(Event)
        #createComposite(Composite)
    }
    
    class TimelineChartToolTip {
        -Function xAxisFormat
        -Format defaultValueFormat
        -Map overrideValueFormat
        +overrideValueFormat(String, Format)
        +addSeriesExclude(String)
        +addExtraInfo(BiConsumer)
    }
    
    class ScatterChartToolTip {
        +getFocusObjectAt(Event)
        +createComposite(Composite)
    }
    
    class TimelineSeriesModel {
        -LocalDate[] xDateSeries
        -double[] ySeries
    }
```

### 4.1 AbstractChartToolTip

The base tooltip class that handles tooltip creation, positioning, and lifecycle management. It:
- Detects mouse events on chart
- Creates and positions tooltip shell
- Handles focus calculation
- Manages tooltip lifecycle

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/AbstractChartToolTip.java:19-194]()

### 4.2 TimelineChartToolTip

Specialized tooltip for timeline charts that displays:
- Date information
- Values for all visible series at the selected date
- Customizable value formatting
- Additional information for events like transactions and dividends

The tooltip can be configured to:
- Show only on specific data points
- Exclude certain series from display
- Format values differently for different series
- Show additional context-specific information

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChartToolTip.java:42-305]()

### 4.3 ScatterChartToolTip

Specialized tooltip for scatter charts showing:
- Closest data point to cursor
- X and Y values with appropriate formatting
- Series information

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ScatterChartToolTip.java:17-86]()

## 5. Stacked Chart Implementation

Stacked charts are primarily used for visualizing portfolio composition over time, such as asset allocation or sector breakdown.

```mermaid
flowchart TD
    ASC["AbstractStackedChartViewer"] --> SC["StackedChartViewer"]
    ASC --> Stack["StackedTimelineChart"]
    Stack --> TT["TimelineChartToolTip"]
    
    ASC --> SB["SeriesBuilder"]
    ASC --> VB["VehicleBuilder"]
    
    subgraph "Data Sources"
        TM["TaxonomyModel"]
        CS["ClientSnapshot"]
        IV["InvestmentVehicle"]
    end
    
    ASC --> TM
    ASC --> CS
    VB --> IV
    
    subgraph "Export"
        CSV["StackedChartCSVExporter"]
        IMG["ChartUtil.save()"]
    end
    
    ASC --> CSV
    ASC --> IMG
```

The implementation involves several key classes:

1. **AbstractStackedChartViewer** - Base class for stacked chart implementation
   - Manages chart creation and updating
   - Processes data from taxonomy model
   - Builds series data for visualization

2. **VehicleBuilder & SeriesBuilder** - Helper classes for data aggregation
   - Aggregate investment vehicle data across time periods
   - Build series data for chart rendering

3. **StackedTimelineChart** - Specialized chart for stacked data
   - Renders stacked area chart
   - Manages categorical X-axis for dates
   - Formats tooltips for stacked values

The chart can be configured to:
- Display values as absolute amounts or percentages
- Order categories by taxonomy hierarchy or by value
- Include or exclude the "unassigned" category
- Adjust color schemes for categories

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java:41-349](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/StackedChartViewer.java:13-50](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedTimelineChart.java:28-155]()

## 6. Chart Utilities and Components

### 6.1 Chart Export

Charts can be exported in various formats:
- PNG/JPEG image export
- CSV data export for further analysis
- Context menu options for quick export

The export functionality is implemented in:
- **ChartUtil** - For image export
- **StackedChartCSVExporter** - For CSV data export
- **ChartContextMenu** - For export menu options

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/ChartUtil.java:14-80](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/StackedChartCSVExporter.java:18-94]()

### 6.2 Text and Label Components

The chart system uses specialized label components:

1. **ColoredLabel** - Renders text with customizable foreground and background colors
   - Used for series labels in tooltips and legends
   - Automatically selects readable text color based on background

2. **StyledLabel** - Renders styled text with HTML-like tags
   - Supports color, bold, italic, and link styling
   - Used for rich text display in the application

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/ColoredLabel.java:24-132](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/swt/StyledLabel.java:56-327]()

## 7. Integration with Data Model

Charts integrate closely with the application's core data model, especially with security and transaction data.

```mermaid
flowchart TD
    subgraph "Chart Components"
        SC["SecuritiesChart"]
        AC["AccountBalanceChart"]
        TC["StackedChartViewer"]
    end
    
    subgraph "Data Model"
        IV["InvestmentVehicle"]
        Sec["Security"]
        Acc["Account"]
        Port["Portfolio"]
        TX["Transactions"]
        CS["ClientSnapshot"]
    end
    
    IV --> Sec
    Sec --> SC
    Acc --> AC
    TX --> SC
    TX --> AC
    CS --> TC
    
    subgraph "Data Calculation"
        SP["SecurityPrice"]
        AccSnap["AccountSnapshot"]
        PortSnap["PortfolioSnapshot"]
    end
    
    SP --> SC
    AccSnap --> AC
    PortSnap --> TC
```

### 7.1 Security Data Integration

`SecuritiesChart` integrates with:
- Security price history for chart series
- Transaction data for buy/sell markers
- Dividend data for dividend markers
- Security events for event markers

The chart uses the client's transaction and security data to build a comprehensive view of security performance over time.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/SecuritiesChart.java:85-424]()

### 7.2 Account Data Integration

`AccountBalanceChart` integrates with:
- Account transactions for historical balance calculation
- Account snapshot data for balance at specific dates

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/AccountBalanceChart.java:21-86]()

### 7.3 Portfolio/Taxonomy Data Integration

Stacked charts integrate with:
- Client snapshots for valuation at specific dates
- Taxonomy model for categorization
- Investment vehicles for performance calculation

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java:234-305]()

## 8. Performance Considerations

Several optimizations are implemented to ensure chart performance:

1. **Redraw Optimization**
   - Charts use suspendUpdate/resumeUpdate to batch changes
   - Custom paint listeners manage rendering order
   - Tooltips are optimized to avoid unnecessary redraws

2. **Data Model Approach**
   - TimelineSeriesModel provides efficient data management
   - Lazy calculation of values improves initial load time
   - Binary search for finding data points improves tooltip responsiveness

3. **Background Processing**
   - Heavy data processing is done in background jobs
   - UI updates are performed on the UI thread after calculation

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/chart/TimelineChart.java:357-369](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/taxonomy/AbstractStackedChartViewer.java:219-232]()

---

# Page: Data Import

# Data Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.bootstrap/Application.e4xmi](name.abuchen.portfolio.bootstrap/Application.e4xmi)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_cs.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_it.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_nl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pl.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_pt.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_ru.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_sk.properties)
- [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties](name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_zh.properties)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/EdoCta01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/EdoCta01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/Buy01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/Buy01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/ETradePDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/ETradePDFExtractorTest.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/dialogs/DisplayTextDialog.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/dialogs/DisplayTextDialog.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/log/ErrorLogPart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/log/ErrorLogPart.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ExtractorUtils.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ExtractorUtils.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ETradePDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ETradePDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java)

</details>



The Data Import system in Portfolio Performance enables users to import financial transactions, securities, and other data from external sources into their portfolios. This significantly reduces manual data entry by automatically extracting information from PDF bank statements, CSV files, and XML documents.

For quote data retrieval (security price data), see [Quote Data Retrieval](#7).

## System Overview

The import system is designed with a modular architecture that supports over 100 different financial institutions, with an extensible framework to add new importers as needed.

```mermaid
graph TD
    UI["User Interface"] --> Handlers["Import Handlers"]
    Handlers --> Processors["File Processors"]
    Processors --> Extractors["Extractors"]
    Extractors --> Items["Extracted Items"]
    Items --> Model["Client Model"]
    
    subgraph "User Interface Components"
    Wizard["ImportExtractedItemsWizard"]
    ReviewPage["ReviewExtractedItemsPage"]
    end
    
    subgraph "Import Handlers"
    PDFHandler["ImportPDFHandler"]
    CSVHandler["ImportCSVHandler"]
    IBHandler["ImportIBHandler"]
    end
    
    subgraph "File Processors"
    PDFAssistant["PDFImportAssistant"]
    CSVProcessor["CSVImportDefinition"]
    IBProcessor["IBFlexStatementExtractor"]
    end
    
    subgraph "Extractors"
    PDFExtractors["PDF Extractors (100+ banks)"]
    CSVExtractors["CSV Extractors"]
    XMLExtractors["XML Extractors"]
    end
    
    subgraph "Extracted Items"
    TxItem["TransactionItem"]
    SecItem["SecurityItem"]
    BuySellItem["BuySellEntryItem"]
    TransferItems["Transfer Items"]
    PriceItem["SecurityPriceItem"]
    end
    
    UI --> Wizard
    Wizard --> ReviewPage
    PDFHandler --> PDFAssistant
    CSVHandler --> CSVProcessor
    IBHandler --> IBProcessor
    PDFAssistant --> PDFExtractors
    CSVProcessor --> CSVExtractors
    IBProcessor --> XMLExtractors
    PDFExtractors --> Items
    CSVExtractors --> Items
    XMLExtractors --> Items
    Items --> TxItem
    Items --> SecItem
    Items --> BuySellItem
    Items --> TransferItems
    Items --> PriceItem
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java](), [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java]()

## Import Types

Portfolio Performance supports three main types of data import:

### 1. PDF Import
Extracts transaction data from bank and broker statements in PDF format. This is the most extensive import system, supporting over 100 financial institutions.

### 2. CSV Import
Imports data from CSV (Comma-Separated Values) files, with configurable column mapping to accommodate different formats.

### 3. XML Import
Imports data from structured XML files, particularly Interactive Brokers Flex Queries.

## PDF Import System

The PDF import system is the most sophisticated import mechanism, designed to extract financial data from a wide variety of bank and broker statements.

### Import Process

```mermaid
sequenceDiagram
    participant User
    participant ImportHandler as "ImportPDFHandler"
    participant Assistant as "PDFImportAssistant"
    participant PDFInput as "PDFInputFile"
    participant Extractors
    participant Wizard as "ImportExtractedItemsWizard"
    participant Client
    
    User->>ImportHandler: Select PDF files
    ImportHandler->>Assistant: runImportWithFiles()
    loop For each file
        Assistant->>PDFInput: convertPDFtoText()
        PDFInput-->>Assistant: Return extracted text
        loop For each extractor
            Assistant->>Extractors: extract(securityCache, file, warnings)
            Extractors-->>Assistant: Return extracted items
            alt Items extracted
                Assistant->>Assistant: Store results
                Assistant->>Assistant: Break loop
            end
        end
        alt No items extracted
            Assistant->>PDFInput: convertLegacyPDFtoText()
            PDFInput-->>Assistant: Return text (legacy)
            loop For each extractor
                Assistant->>Extractors: extract(securityCache, file, warnings)
                Extractors-->>Assistant: Return extracted items
                alt Items extracted
                    Assistant->>Assistant: Store results
                    Assistant->>Assistant: Break loop
                end
            end
        end
    end
    Assistant-->>ImportHandler: Return extracted items map
    ImportHandler->>Wizard: Show extracted items
    User->>Wizard: Review and confirm items
    Wizard->>Client: Apply selected items
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java:142-218](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/ImportPDFHandler.java:159-196]()

### Key Components

#### 1. Import Handler

The `ImportPDFHandler` class handles the UI interaction for PDF import, allowing users to select files and initiating the import process.

#### 2. PDFImportAssistant

The `PDFImportAssistant` class manages the PDF extraction process by:
- Maintaining a list of all registered PDF extractors
- Converting PDF files to text
- Trying each extractor until one successfully extracts data
- Returning the extracted items

The system includes extractors for over 100 financial institutions, all registered in `PDFImportAssistant.java`.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java:32-139]()

#### 3. PDF Extractors

Each extractor:
- Extends `AbstractPDFExtractor` 
- Implements bank-specific parsing logic
- Uses regular expressions to identify and extract financial data
- Creates appropriate item objects

Example extractors:
- `ComdirectPDFExtractor`
- `DkbPDFExtractor`
- `TradeRepublicPDFExtractor`

#### 4. Extracted Items

All extracted items extend from `Extractor.Item` and represent different types of financial data:

```mermaid
classDiagram
    Item <|-- TransactionItem
    Item <|-- BuySellEntryItem
    Item <|-- AccountTransferItem
    Item <|-- PortfolioTransferItem
    Item <|-- SecurityItem
    Item <|-- SecurityPriceItem
    
    class Item {
        +getSubject(): Annotated
        +getSecurity(): Security
        +getTypeInformation(): String
        +getDate(): LocalDateTime
        +getAmount(): Money
        +getShares(): long
        +apply(action, context): Status
    }
    
    class TransactionItem {
        -transaction: Transaction
    }
    
    class BuySellEntryItem {
        -entry: BuySellEntry
    }
    
    class AccountTransferItem {
        -entry: AccountTransferEntry
        -isOutbound: boolean
    }
    
    class PortfolioTransferItem {
        -entry: PortfolioTransferEntry
    }
    
    class SecurityItem {
        -security: Security
    }
    
    class SecurityPriceItem {
        -security: Security
        -price: SecurityPrice
    }
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/Extractor.java:54-612]()

#### 5. Import Wizard

The `ImportExtractedItemsWizard` displays the extracted items to the user, allows them to review and select which items to import, and handles the actual import process.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ImportExtractedItemsWizard.java](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/wizards/datatransfer/ReviewExtractedItemsPage.java]()

### PDF Debugging Tools

The system includes two debugging tools for PDF extraction:

1. **Create Text from PDF**: Converts a PDF to plain text for analysis
   - Located in `CreateTextFromPDFHandler.java`
   - Useful for developing new extractors

2. **Create Diffs from PDF**: Shows differences between PDF parsing methods
   - Helps identify parsing issues between PDFBox versions

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java]()

## CSV Import System

The CSV import system allows importing transaction data from CSV files. The process follows these steps:

1. User selects a CSV file
2. User configures column mapping (or selects a predefined template)
3. System extracts data according to the mapping
4. User reviews and selects items to import
5. Selected items are added to the portfolio

The system supports saving and loading import templates for frequently used CSV formats.

## XML Import System

The XML import system primarily supports Interactive Brokers Flex Queries, which contain detailed transaction information in a structured XML format:

1. User selects an XML file
2. System parses the XML structure using `IBFlexStatementExtractor`
3. System extracts transactions, securities, and other data
4. User reviews and selects items to import
5. Selected items are added to the portfolio

## Extending the Import System

To add support for a new financial institution's PDF format:

1. Create a new class extending `AbstractPDFExtractor`
2. Implement extraction logic using regular expressions to identify and parse document formats
3. Register the extractor in `PDFImportAssistant`

Example of a newly added extractor:

```java
public class CetesDirectoPDFExtractor extends AbstractPDFExtractor
{
    public CetesDirectoPDFExtractor(Client client)
    {
        super(client);
        addBankIdentifier("Cetesdirecto");
        // Add document types and parsers
    }
    
    // Implement extraction logic
}
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java](), [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java]()

## Menu Integration

The import functionality is accessible through the main menu:

- **File > Import > PDF Bank Documents**: Launches the PDF import functionality
- **File > Import > CSV files**: Launches the CSV import functionality
- **File > Import > Interactive Brokers: Activity Flex Query**: Launches the IB XML import

Sources: [name.abuchen.portfolio.bootstrap/Application.e4xmi:60-75]()

## Internationalization

All UI elements and messages related to data import are internationalized, with translations available in multiple languages:

- English: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle.properties]()
- German: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_de.properties]() 
- French: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_fr.properties]()
- Spanish: [name.abuchen.portfolio.bootstrap/OSGI-INF/l10n/bundle_es.properties]()
- And more

---

# Page: PDF Import System

# PDF Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchers.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchers.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchersTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchersTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/BaaderBankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/BaaderBankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Dividende24.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Dividende24.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Fusion03.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Fusion03.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/StatementofInterestandCharges01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/StatementofInterestandCharges01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Vorabpauschale03.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Vorabpauschale03.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/CetesDirectoPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/EdoCta01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/cetesdirecto/EdoCta01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/ConsorsbankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/ConsorsbankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Dividende26.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Dividende26.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Kauf29.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Kauf29.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/DeutscheBankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/DeutscheBankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/GiroKontoauszug07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/GiroKontoauszug07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/Sparplan01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/Sparplan01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/Buy01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/Buy01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/ETradePDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/etrade/ETradePDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FinTechGroupBankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FinTechGroupBankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeReinvestGebuehren01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeReinvestGebuehren01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeStorno01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeStorno01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroKontoauszug07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroKontoauszug07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/FreieLieferung01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/FreieLieferung01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Kauf14.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Kauf14.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/OnvistaPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/OnvistaPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Verkauf12.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Verkauf12.txt)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/dialogs/DisplayTextDialog.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/dialogs/DisplayTextDialog.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/log/ErrorLogPart.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/log/ErrorLogPart.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ExtractorUtils.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ExtractorUtils.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/BaaderBankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/BaaderBankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/CetesDirectoPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ConsorsbankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ConsorsbankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DeutscheBankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DeutscheBankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ETradePDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ETradePDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/FinTechGroupBankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/FinTechGroupBankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/OnvistaPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/OnvistaPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java)

</details>



The PDF Import System is a key component of Portfolio Performance that enables users to automatically import financial transactions directly from bank-generated PDF documents. This system extracts structured data from various bank statements, trade confirmations, and account documents, eliminating the need for manual data entry. For information about other import formats, see [Data Import](#5).

## Overview and Architecture

The PDF Import System consists of several interconnected components working together to transform unstructured PDF documents into structured financial data. The system supports over 100 different financial institutions, each with their own specific document formats.

```mermaid
flowchart TD
    PDF["PDF Document"] --> PDFInputFile["PDF Input File"]
    PDFInputFile --> PDFText["Extracted Text"]
    PDFText --> PDFImportAssistant["PDF Import Assistant"]
    PDFImportAssistant --> Extractors["Bank-Specific Extractors"]
    Extractors --> |match document| DocumentType["Document Type"]
    DocumentType --> |define blocks| Block["Text Blocks"]
    Block --> |parse with| Transaction["Transaction Parsers"]
    Transaction --> |extract using| Pattern["Regex Patterns"]
    Pattern --> ExtractedItems["Extracted Items"]
    ExtractedItems --> |create| BuySellEntry["Buy/Sell Entries"]
    ExtractedItems --> |create| SecurityItem["Security Items"]
    ExtractedItems --> |create| AccountTransaction["Account Transactions"]
    BuySellEntry --> ClientModel["Client Model"]
    SecurityItem --> ClientModel
    AccountTransaction --> ClientModel
    
    subgraph "Bank Extractors"
        FinTechGroupExtractor["FinTech Group"]
        BaaderBankExtractor["Baader Bank"]
        ConsorsbankExtractor["Consorsbank"]
        DeutscheBankExtractor["Deutsche Bank"]
        OtherExtractors["100+ Other Banks..."]
    end
    
    Extractors --> FinTechGroupExtractor
    Extractors --> BaaderBankExtractor
    Extractors --> ConsorsbankExtractor
    Extractors --> DeutscheBankExtractor
    Extractors --> OtherExtractors
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java]()

## PDF Processing Pipeline

The PDF Import System processes documents in a multi-step pipeline:

1. **PDF Loading**: The system loads one or more PDF files
2. **Text Extraction**: PDFs are converted to plain text
3. **Bank Identification**: System determines which bank generated the document
4. **Document Type Matching**: The type of document (purchase, sale, dividend, etc.) is identified
5. **Data Extraction**: Financial data is extracted using regex patterns
6. **Model Creation**: Extracted data is converted to model objects
7. **Validation**: Data is validated and enriched

### PDF to Text Conversion

The system uses two versions of PDFBox for text extraction:

1. **PDFBox 3.x**: Primary PDF processing library
2. **PDFBox 1.8.x**: Fallback for PDFs that can't be processed with 3.x

This dual approach ensures maximum compatibility with different PDF formats. The text extraction process handles whitespace normalization and other cleanup operations to prepare the text for pattern matching.

```mermaid
sequenceDiagram
    participant User
    participant PDFImportAssistant
    participant PDFInputFile
    participant Extractor
    participant ClientModel

    User->>PDFImportAssistant: Import PDF files
    PDFImportAssistant->>PDFInputFile: Create input file wrapper
    PDFInputFile->>PDFInputFile: convertPDFtoText()
    Note over PDFInputFile: Uses PDFBox 3.x
    
    alt Extraction success
        PDFImportAssistant->>Extractor: extract(securityCache, inputFile, errors)
        Extractor->>Extractor: Match bank identifier
        Extractor->>Extractor: Parse document types
        Extractor-->>PDFImportAssistant: Return extracted items
    else Extraction failure
        PDFInputFile->>PDFInputFile: convertLegacyPDFtoText()
        Note over PDFInputFile: Uses PDFBox 1.8.x
        PDFImportAssistant->>Extractor: Try extraction again
        Extractor-->>PDFImportAssistant: Return extracted items
    end
    
    PDFImportAssistant->>PDFImportAssistant: Post-processing
    PDFImportAssistant-->>User: Display extracted transactions
    User->>ClientModel: Confirm import
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java:142-217]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFInputFile.java:66-89]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java:49-92]()

## Extraction Framework

The core of the PDF Import System is a declarative pattern-matching framework that uses regular expressions to identify and extract financial data from text.

### Core Components

| Component | Description |
|-----------|-------------|
| `PDFImportAssistant` | Coordinates the extraction process, initializes extractors, and manages results |
| `AbstractPDFExtractor` | Base class for all bank-specific extractors with common functionality |
| `PDFParser` | Contains the pattern-matching engine and transaction parsing logic |
| `DocumentType` | Represents a specific type of financial document (buy order, dividend notice, etc.) |
| `Block` | Defines a section of text within a document, identified by start and end patterns |
| `Transaction` | Represents a financial transaction with sections for different data points |
| `Section` | Defines patterns for extracting specific values from text |

```mermaid
classDiagram
    Extractor <|-- AbstractPDFExtractor
    AbstractPDFExtractor <|-- BankSpecificExtractor
    PDFParser -- DocumentType
    PDFParser -- Block
    PDFParser -- Transaction
    Transaction -- Section
    
    class Extractor {
        <<interface>>
        +extract(SecurityCache, InputFile, List~Exception~): List~Item~
        +getLabel(): String
        +postProcessing(List~Item~): void
    }
    
    class AbstractPDFExtractor {
        -Client client
        -List~String~ bankIdentifier
        -List~DocumentType~ documentTypes
        +addBankIdentifier(String)
        +addDocumentTyp(DocumentType)
        #getOrCreateSecurity(Map~String,String~): Security
        #asDate(String): LocalDateTime
        #asAmount(String): long
    }
    
    class BankSpecificExtractor {
        +BankSpecificExtractor(Client)
        #addBuySellTransaction()
        #addDividendTransaction()
        #addFeesTransaction()
    }
    
    class PDFParser {
        +DocumentType
        +Block
        +Transaction
        +Section
    }
    
    class DocumentType {
        -List~Pattern~ mustInclude
        -List~Pattern~ mustNotInclude
        -List~Block~ blocks
        +addBlock(Block)
        +matches(String): boolean
        +parse(String, List~Item~, String)
    }
    
    class Block {
        -Pattern startsWith
        -Pattern endsWith
        -Transaction transaction
        +set(Transaction)
        +parse(String, DocumentContext, List~Item~, String[])
    }
    
    class Transaction {
        -Supplier subject
        -List~Section~ sections
        -List~Consumer~ concludes
        +section(): Section
        +subject(Supplier): Transaction
        +oneOf(Section...): Transaction
        +conclude(Consumer): Transaction
        +wrap(BiFunction): Transaction
    }
    
    class Section {
        -String[] attributes
        -List~Pattern~ pattern
        -List~BiConsumer~ assignments
        +match(String): Section
        +assign(BiConsumer): Section
    }
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java:34-1257]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java:45-183]()

## Bank-Specific Extractors

Each supported financial institution has a dedicated extractor that handles its specific PDF formats. These extractors extend `AbstractPDFExtractor` and define document types and patterns for parsing that institution's documents.

### Extractor Structure

A typical bank-specific extractor follows this pattern:

1. Register one or more bank identifiers
2. Define document types for different transaction types (buy, sell, dividend, etc.)
3. For each document type, define blocks, sections, and patterns
4. Map extracted data to model objects

For example, here's how the `FinTechGroupBankPDFExtractor` defines a buy/sell transaction:

```java
// Registering bank identifiers
addBankIdentifier("biw AG");
addBankIdentifier("FinTech Group Bank AG");
addBankIdentifier("flatex Bank AG");
addBankIdentifier("flatexDEGIRO Bank AG");

// Defining a buy/sell transaction document type
final var type = new DocumentType("(Kauf|Verkauf|Scheme of Arrangement)");
this.addDocumentTyp(type);

// Creating a transaction parser
var pdfTransaction = new Transaction<BuySellEntry>();

// Defining blocks within the document
var firstRelevantLine = new Block("^.* Auftragsdatum .*$");
type.addBlock(firstRelevantLine);
firstRelevantLine.set(pdfTransaction);

// Setting up the transaction parsing logic
pdfTransaction
    .subject(() -> {
        var portfolioTransaction = new BuySellEntry();
        portfolioTransaction.setType(PortfolioTransaction.Type.BUY);
        return portfolioTransaction;
    })
    // Matching and extracting patterns
    // ...
```

The system currently supports over 100 financial institutions, including:

| Extractor | Financial Institution |
|-----------|----------------------|
| `FinTechGroupBankPDFExtractor` | flatexDEGIRO Bank |
| `BaaderBankPDFExtractor` | Baader Bank |
| `ConsorsbankPDFExtractor` | Consorsbank |
| `DeutscheBankPDFExtractor` | Deutsche Bank |
| `OnvistaPDFExtractor` | OnVista Bank |
| `DkbPDFExtractor` | DKB |
| `TradeRepublicPDFExtractor` | Trade Republic |
| And 100+ more | Various banks worldwide |

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/FinTechGroupBankPDFExtractor.java:27-437]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/BaaderBankPDFExtractor.java:22-408]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java:32-139]()

## Pattern Matching System

The heart of the PDF Import System is its pattern matching engine, which uses regular expressions to identify and extract financial data from text.

```mermaid
flowchart TD
    Text["PDF Text"] --> BankIdentifiers["Bank Identifiers"]
    BankIdentifiers --> |match| DocumentType["Document Type"]
    DocumentType --> |search for| StartBlock["Block Start Pattern"]
    StartBlock --> |to| EndBlock["Block End Pattern"]
    EndBlock --> |extract| Section["Section Patterns"]
    Section --> |assign to| Attributes["Attribute Map"]
    Attributes --> |create| ModelObject["Model Object"]
    
    subgraph "Pattern Examples"
        SecurityPattern["ISIN Pattern: [A-Z]{2}[A-Z0-9]{9}[0-9]"]
        AmountPattern["Amount Pattern: [\\.,\\d]+"]
        DatePattern["Date Pattern: [\\d]{2}\\.[\\d]{2}\\.[\\d]{4}"]
    end
    
    Section --> SecurityPattern
    Section --> AmountPattern
    Section --> DatePattern
```

### Pattern Matching Process

1. **Bank Identification**: The system first checks if the PDF text contains bank-specific identifiers
2. **Document Type Matching**: It then determines the type of document (buy, sell, dividend, etc.)
3. **Block Extraction**: It identifies blocks of text that match specific patterns
4. **Section Parsing**: Within each block, it extracts specific values using regular expressions
5. **Data Assignment**: Extracted values are assigned to attributes
6. **Model Creation**: Attributes are used to create model objects

### Example Pattern Matching

Here's a simplified example of how patterns match different parts of a PDF:

| PDF Text | Pattern | Extracted Value |
|----------|---------|----------------|
| `ISIN: DE000BASF111` | `ISIN: ([A-Z]{2}[A-Z0-9]{9}[0-9])` | `DE000BASF111` |
| `Kurs: 35,00 EUR` | `Kurs: ([\\.,\\d]+) ([A-Z]{3})` | `35,00`, `EUR` |
| `Handelstag 15.08.2019` | `Handelstag ([\\d]{2}\\.[\\d]{2}\\.[\\d]{4})` | `15.08.2019` |
| `ST 19` | `ST ([\\.,\\d]+)` | `19` |

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java:186-293]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/ExtractorUtils.java:47-145]()

## Testing and Debugging

The PDF Import System includes extensive testing facilities and debugging tools to ensure reliability and ease troubleshooting.

### Testing Framework

The system uses a text-based testing approach where PDF content is represented as plain text files. This allows for easy creation and maintenance of test cases without requiring actual PDF files.

```java
// Example test case
@Test
public void testWertpapierKauf01() {
    var extractor = new ConsorsbankPDFExtractor(new Client());
    List<Exception> errors = new ArrayList<>();
    
    var results = extractor.extract(
        PDFInputFile.loadTestCase(getClass(), "Kauf01.txt"), 
        errors
    );
    
    assertThat(errors, empty());
    assertThat(results.size(), is(2));
    
    // Check security
    var security = results.stream()
        .filter(SecurityItem.class::isInstance)
        .findFirst()
        .orElseThrow(IllegalArgumentException::new)
        .getSecurity();
        
    assertThat(security.getIsin(), is("LU0392494562"));
    assertThat(security.getWkn(), is("ETF110"));
    
    // Check buy/sell transaction
    var entry = (BuySellEntry) results.stream()
        .filter(BuySellEntryItem.class::isInstance)
        .findFirst()
        .orElseThrow(IllegalArgumentException::new)
        .getSubject();
        
    assertThat(entry.getPortfolioTransaction().getAmount(), 
               is(Values.Amount.factorize(5000.00)));
}
```

### Debugging Tools

The system includes a dedicated debugging tool that allows users to:

1. Load a PDF file
2. Extract text using both PDFBox versions
3. View the extracted text
4. Copy the text for creating test cases or reporting issues

This tool is accessible via the "Debug PDF Text Extraction" menu option in the application.

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/ConsorsbankPDFExtractorTest.java:74-108]()
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/handlers/CreateTextFromPDFHandler.java:35-97]()

## Adding Support for New Banks

The PDF Import System is designed to be extensible, allowing for the easy addition of support for new financial institutions. The typical process involves:

1. Creating a new extractor class that extends `AbstractPDFExtractor`
2. Identifying unique strings in the bank's PDFs for bank identification
3. Defining document types for different transaction types
4. Creating patterns to match and extract data
5. Mapping extracted data to model objects
6. Writing tests to verify correct extraction

New bank support can be contributed to the project by following the established patterns in existing extractors.

## Integration with Core System

The PDF Import System integrates with the core Portfolio Performance application through the `Client` model, which represents the user's financial data, including securities, accounts, and transactions.

```mermaid
flowchart LR
    PDFImport["PDF Import System"] --> |creates| Transactions["Transaction Objects"]
    Transactions --> |added to| Client["Client Model"]
    Client --> |updates| UI["User Interface"]
    
    subgraph "PDF Import Components"
        PDFImportAssistant["PDFImportAssistant"]
        Extractors["Bank Extractors"]
        PDFParser["PDF Parser"]
    end
    
    subgraph "Client Model Components"
        Securities["Securities"]
        Accounts["Accounts"]
        Portfolios["Portfolios"]
        ClientTransactions["Transactions"]
    end
    
    PDFImport --> PDFImportAssistant
    PDFImportAssistant --> Extractors
    Extractors --> PDFParser
    
    Client --> Securities
    Client --> Accounts
    Client --> Portfolios
    Client --> ClientTransactions
    
    Transactions --> Securities
    Transactions --> Accounts
    Transactions --> Portfolios
    Transactions --> ClientTransactions
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java:57-65]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFImportAssistant.java:27-140]()

## Conclusion

The PDF Import System is a powerful feature of Portfolio Performance that automates the import of financial data from bank-generated PDF documents. Its extensible architecture, pattern-matching capabilities, and wide range of supported financial institutions make it a valuable tool for users who want to keep their portfolio data up-to-date with minimal manual effort.

The system's use of declarative pattern matching and modular design allows for ongoing expansion of supported banks and document types, ensuring that Portfolio Performance can adapt to changes in financial document formats over time.

---

# Page: Bank-Specific Extractors

# Bank-Specific Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchers.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchers.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchersTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchersTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/BaaderBankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/BaaderBankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Dividende24.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Dividende24.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Fusion03.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Fusion03.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/StatementofInterestandCharges01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/StatementofInterestandCharges01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Vorabpauschale03.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/baaderbank/Vorabpauschale03.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/ComdirectPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/ComdirectPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Dividende17.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Dividende17.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport08MitAuslandsueberweisung.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport08MitAuslandsueberweisung.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport09MitSteuerverrechnungNegativ.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport09MitSteuerverrechnungNegativ.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport10MitSteuerverrechnungPositiv.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport10MitSteuerverrechnungPositiv.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport11.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/Finanzreport11.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/ConsorsbankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/ConsorsbankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Dividende26.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Dividende26.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Kauf29.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/consorsbank/Kauf29.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/DeutscheBankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/DeutscheBankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/GiroKontoauszug07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/GiroKontoauszug07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/Sparplan01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/deutschebank/Sparplan01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/DkbPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/DkbPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug14.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug14.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug22.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug22.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug29.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug29.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug30.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug30.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug31.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug31.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug32.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/GiroKontoauszug32.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FinTechGroupBankPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FinTechGroupBankPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeReinvestGebuehren01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeReinvestGebuehren01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeStorno01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroDividendeStorno01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroKontoauszug07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/fintechgroupbank/FlatExDegiroKontoauszug07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/FreieLieferung01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/FreieLieferung01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Kauf14.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Kauf14.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/OnvistaPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/OnvistaPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Verkauf12.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/onvista/Verkauf12.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto03.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto03.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Buy02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Buy02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/CryptoKauf08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/CryptoKauf08.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf15.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf15.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug06.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug06.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug08.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug11.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug11.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug14.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug14.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug27.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug27.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug32.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug32.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Ueberweisungsdetails01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Ueberweisungsdetails01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf10.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf10.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf11.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf11.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale04.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale04.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale05.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale05.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung08.txt)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/BaaderBankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/BaaderBankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ComdirectPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ComdirectPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ConsorsbankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ConsorsbankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DeutscheBankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DeutscheBankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DkbPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DkbPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/FinTechGroupBankPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/FinTechGroupBankPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/OnvistaPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/OnvistaPDFExtractor.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java)

</details>



This page documents the bank-specific PDF extractors in Portfolio Performance. These extractors are responsible for parsing bank statements, trade confirmations, and other financial documents from specific financial institutions to import transaction data into the application. For information about the general PDF import system, see [PDF Import System](#5.1).

## Overview

Portfolio Performance uses a specialized framework for extracting financial data from PDF documents provided by different banks and brokers. Since each financial institution uses its own format for statements and trade confirmations, dedicated extractors are implemented for each supported bank to recognize and parse their specific document layouts.

The bank-specific extractors translate the unstructured text from bank PDFs into structured data that can be integrated into the Portfolio Performance data model, including securities, buy/sell transactions, dividends, taxes, and fees.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java:45-92]()

## Architecture

```mermaid
flowchart TD
    subgraph "PDF Import System"
        PDF[PDF Document] --> PDFInputFile[PDF Input File]
        PDFInputFile --> PDFText[Extracted Text]
        PDFText --> AbstractPDFExtractor[Abstract PDF Extractor]
        AbstractPDFExtractor --> BankExtractors[Bank-Specific Extractors]
        BankExtractors --> |match document type| DocumentType[Document Type]
        DocumentType --> |define blocks| Block[Text Blocks]
        Block --> |parse with| Transaction[Transaction Parsers]
        Transaction --> |extract using| Pattern[Regex Patterns]
        Pattern --> ExtractedItems[Extracted Items]
        ExtractedItems --> |create| BuySellEntry[Buy/Sell Entries]
        ExtractedItems --> |create| SecurityItem[Security Items]
        ExtractedItems --> |create| AccountTransaction[Account Transactions]
        BuySellEntry --> ClientModel[Client Model]
        SecurityItem --> ClientModel
        AccountTransaction --> ClientModel
    end
    
    subgraph "Bank-Specific Extractors"
        AbstractPDFExtractor --> TradeRepublic["TradeRepublicPDFExtractor"]
        AbstractPDFExtractor --> Comdirect["ComdirectPDFExtractor"]
        AbstractPDFExtractor --> DKB["DkbPDFExtractor"]
        AbstractPDFExtractor --> FinTechGroup["FinTechGroupBankPDFExtractor"]
        AbstractPDFExtractor --> BaaderBank["BaaderBankPDFExtractor"]
        AbstractPDFExtractor --> Consorsbank["ConsorsbankPDFExtractor"]
        AbstractPDFExtractor --> Onvista["OnvistaPDFExtractor"]
        AbstractPDFExtractor --> DeutscheBank["DeutscheBankPDFExtractor"]
        AbstractPDFExtractor --> OtherBanks["..."]
    end
```

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java:45-92]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java:34-105]()

### Key Components

1. **AbstractPDFExtractor**: Base class that all bank-specific extractors extend. Provides common functionality for:
   - Identifying bank documents
   - Managing document types
   - Handling extraction of securities and transactions
   - Converting extracted values to appropriate formats

2. **Bank-Specific Extractors**: Specialized classes for each supported bank that implement:
   - Bank identifiers to detect the source institution
   - Document type patterns to match different kinds of statements
   - Transaction parsers to extract specific data points
   - Formatting logic for the bank's specific document layouts

3. **PDFParser**: Contains infrastructure classes:
   - **DocumentType**: Defines a specific type of document (e.g., "Buy", "Sell", "Dividend")
   - **Block**: A section of text in the document that matches specific patterns
   - **Transaction**: A parser that extracts transaction details from matched blocks

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java:45-92]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java:34-407]()

## Extractor Registration and Detection

```mermaid
sequenceDiagram
    participant User as "User"
    participant PP as "Portfolio Performance"
    participant PDFImport as "PDF Import System"
    participant Extractors as "Bank Extractors"
    participant Specific as "Bank-Specific Extractor"
    
    User->>PP: Import PDF Statement
    PP->>PDFImport: Process PDF Document
    PDFImport->>PDFImport: Convert to Text
    PDFImport->>Extractors: Find Matching Extractor
    loop For Each Registered Extractor
        Extractors->>Specific: Check Bank Identifiers
        Specific-->>Extractors: Match Found/Not Found
    end
    Extractors-->>PDFImport: Return Matching Extractor
    PDFImport->>Specific: Extract Transactions
    Specific-->>PDFImport: Return Extracted Items
    PDFImport-->>PP: Return Transaction Data
    PP-->>User: Display Import Results
```

Bank-specific extractors register themselves with the system by providing bank identifiers - distinctive text patterns that uniquely identify a document as being from a particular financial institution. During the import process, these identifiers are matched against the PDF content to determine which extractor should handle the document.

```
// Example of bank identifier registration
addBankIdentifier("TRADE REPUBLIC");
addBankIdentifier("Trade Republic Bank GmbH");
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java:32-33]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ComdirectPDFExtractor.java:78]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DkbPDFExtractor.java:60-62]()

## Document Type Definition

Each bank-specific extractor defines the types of documents it can handle. These document types are matched against the PDF content to determine what kind of financial document is being processed.

```mermaid
classDiagram
    class DocumentType {
        +List~Pattern~ mustInclude
        +List~Pattern~ mustNotInclude
        +List~Block~ blocks
        +DocumentContext context
        +addBlock(Block)
        +matches(String)
    }
    
    class Block {
        +Pattern startPattern
        +Pattern endPattern
        +set(Transaction)
        +matches(String)
    }
    
    class Transaction {
        +Function subject
        +section(String)
        +match(String)
        +assign((t,v) -> {...})
        +oneOf(section1, section2, ...)
        +wrap((t,ctx) -> {...})
    }
    
    DocumentType --> "many" Block
    Block --> "1" Transaction
    Transaction --> "many" Section
```

Each document type is defined with:
1. Patterns that **must** be present in the document
2. Optional patterns that **must not** be present 
3. Blocks that define where to extract data from

Example document type registration:

```
// Example document type for Trade Republic
final var type = new DocumentType("(WERTPAPIERABRECHNUNG" + 
                    "|WERTPAPIERABRECHNUNG SPARPLAN" + 
                    "|PIANO D.INVESTIMENTO" + 
                    "|WERTPAPIERABRECHNUNG ROUND UP" +
                    "|WERTPAPIERABRECHNUNG SAVEBACK" +
                    // ... more types ...
                    ");
this.addDocumentTyp(type);
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java:36-105]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java:59-77]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ComdirectPDFExtractor.java:96-100]()

## Transaction Extraction Process

The transaction extraction process is a fluent API that defines how to extract data from matched blocks in the document. This approach allows for declarative definition of extraction patterns while handling the complexities of different document formats.

```mermaid
flowchart TD
    Start["Start Extraction"] --> MatchDoc["Match Document Type"]
    MatchDoc --> FindBlocks["Find Matching Blocks"]
    FindBlocks --> CreateSubject["Create Transaction Subject"]
    CreateSubject --> TypeCheck["Check Transaction Type<br>(Buy/Sell/Dividend/etc)"]
    TypeCheck --> ExtractSecurity["Extract Security Information<br>(ISIN, WKN, Name, Currency)"]
    ExtractSecurity --> ExtractShares["Extract Number of Shares"]
    ExtractShares --> ExtractDate["Extract Transaction Date"]
    ExtractDate --> ExtractAmount["Extract Amount"]
    ExtractAmount --> ExtractFees["Extract Fees"]
    ExtractFees --> ExtractTaxes["Extract Taxes"]
    ExtractTaxes --> ExtractNotes["Extract Notes"]
    ExtractNotes --> CreateItems["Create Result Items"]
    CreateItems --> End["End Extraction"]
```

The extraction process typically follows this pattern:

1. **Create transaction subject** (BuySellEntry, AccountTransaction, etc.)
2. **Determine transaction type** (Buy, Sell, Dividend, etc.)
3. **Extract security information** (ISIN, WKN, name, currency)
4. **Extract shares quantity**
5. **Extract date and time**
6. **Extract monetary amounts** (gross value, fees, taxes)
7. **Extract notes and references**

This is implemented using a fluent API with methods like:
- `subject()`: Create the transaction subject
- `section()/match()`: Define regex patterns to match text sections
- `assign()`: Assign extracted values to properties
- `oneOf()`: Try multiple alternative patterns
- `optional()`: Define optional sections

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java:86-351]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/PDFParser.java:431-518]()

## Pattern Matching Examples

Bank-specific extractors use regex patterns to extract data from PDF documents. Here are some examples of pattern matching techniques used across different bank extractors:

### Security Information Extraction

This example shows how TradeRepublicPDFExtractor extracts security information:

```
section -> section //
    .attributes("name", "isin", "wkn", "currency") //
    .match("^Nr\\.[\\d]+\\/[\\d]+[\\s]{1,}(Kauf|Verkauf)[\\s]{1,}(?<name>.*) \\((?<isin>[A-Z]{2}[A-Z0-9]{9}[0-9])\\/(?<wkn>[A-Z0-9]{6})\\)$") //
    .match("^Kurs([:\\s]+)? [\\.,\\d]+ (?<currency>[\\w]{3}).*$") //
    .assign((t, v) -> t.setSecurity(getOrCreateSecurity(v)))
```

This matches patterns like:
```
Nr.121625906/1     Kauf        IS C.MSCI EMIMI U.ETF DLA (IE00BKM4GZ66/A111X9)
Kurs          :       25,920000 EUR     Provision     :               5,90 EUR
```

### Shares Quantity Extraction

Example from ComdirectPDFExtractor:

```
section -> section //
    .attributes("shares") //
    .match("^[\\s]*St\\.[\\s]{1,}(?<shares>[\\.,\\d]+)[\\s]{1,}[A-Z]{3}[\\s]{1,}[\\.,\\d]+.*$") //
    .assign((t, v) -> t.setShares(asShares(v.get("shares"))))
```

This matches patterns like:
```
St.  8,544                EUR  117,03
```

### Date Extraction

Example from DkbPDFExtractor:

```
section -> section //
    .attributes("date") //
    .match("^Schlusstag(\\/-Zeit)? (?<date>[\\d]{2}\\.[\\d]{2}\\.[\\d]{4}).*$") //
    .assign((t, v) -> {
        if (type.getCurrentContext().get("time") != null)
            t.setDate(asDate(v.get("date"), type.getCurrentContext().get("time")));
        else
            t.setDate(asDate(v.get("date")));
    })
```

This matches patterns like:
```
Schlusstag 06.03.2017 Auftraggeber Max Mustermann
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java:100-267]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ComdirectPDFExtractor.java:197-219]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DkbPDFExtractor.java:207-227]()

## Supported Banks and Brokers

The Portfolio Performance system currently supports a wide range of banks and brokers through specialized extractors. Each extractor is implemented as a separate class and handles the specific document formats of its associated institution.

| Bank/Broker | Extractor Class | File |
|-------------|-----------------|------|
| Trade Republic | TradeRepublicPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java]() |
| Comdirect | ComdirectPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ComdirectPDFExtractor.java]() |
| DKB (Deutsche Kreditbank) | DkbPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DkbPDFExtractor.java]() |
| FinTech Group Bank / flatex | FinTechGroupBankPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/FinTechGroupBankPDFExtractor.java]() |
| Baader Bank | BaaderBankPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/BaaderBankPDFExtractor.java]() |
| Consorsbank | ConsorsbankPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ConsorsbankPDFExtractor.java]() |
| OnVista | OnvistaPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/OnvistaPDFExtractor.java]() |
| Deutsche Bank | DeutscheBankPDFExtractor | [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DeutscheBankPDFExtractor.java]() |

Sources:
- Directory listing of [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/]()

## Transaction Types Support

Each bank-specific extractor typically supports multiple transaction types. The common transaction types implemented across most extractors include:

1. **Buy/Sell Transactions**: Purchase and sale of securities
2. **Dividend Transactions**: Receipt of dividends from securities
3. **Account Statements**: Parsing of regular account statements
4. **Advance Tax Transactions**: Handling of tax pre-payments
5. **Fee Transactions**: Extraction of various fees charged by the bank
6. **Security Delivery**: Inbound and outbound security transfers

Example of transaction type registration:

```java
// Example from TradeRepublicPDFExtractor
addBuySellTransaction();
addSellWithNegativeAmountTransaction();
addBuySellCryptoTransaction();
addDividendeTransaction();
addAdvanceTaxTransaction();
addExAnteFeeTransaction();
addAccountStatementTransaction_Format01();
addAccountStatementTransaction_Format02();
addTaxAdjustmentTransaction();
addDepositStatementTransaction();
addInterestStatementTransaction_Format01();
addInterestStatementTransaction_Format02();
addFeeStatementTransaction();
addNonImportableTransaction();
```

Each of these methods adds support for a specific document type and defines how to extract relevant data for that transaction type.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java:35-48]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/ComdirectPDFExtractor.java:80-85]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/DkbPDFExtractor.java:64-72]()

## Testing Extractors

Bank-specific extractors are tested extensively to ensure they correctly parse various document formats. The test infrastructure includes:

1. **Test PDF Documents**: Anonymized sample documents from each bank
2. **Assertion Matchers**: Specialized matchers to verify extracted data
3. **Test Cases**: Comprehensive test cases for each transaction type

```mermaid
flowchart TD
    ExtractorTest["Extractor Test Class"] --> LoadTestCase["Load Test Case PDF"]
    LoadTestCase --> ExtractItems["Extract Items"]
    ExtractItems --> AssertNoErrors["Assert No Errors"]
    AssertNoErrors --> AssertItemCount["Assert Correct Item Count"]
    AssertItemCount --> CheckSecurities["Check Securities"]
    CheckSecurities --> CheckTransactions["Check Transactions"]
    CheckTransactions --> VerifyProperties["Verify All Properties"]
    VerifyProperties --> CheckCurrencies["Check Currencies"]
```

Example test structure:

```java
@Test
public void testWertpapierKauf01() {
    var extractor = new TradeRepublicPDFExtractor(new Client());
    List<Exception> errors = new ArrayList<>();
    var results = extractor.extract(PDFInputFile.loadTestCase(getClass(), "Kauf01.txt"), errors);
    
    assertThat(errors, empty());
    assertThat(results.size(), is(2));
    new AssertImportActions().check(results, "EUR");
    
    // check security
    assertThat(results, hasItem(security(
        hasIsin("IE00BKM4GZ66"), hasWkn(null), hasTicker(null),
        hasName("iShs Core MSCI EM IMI U.ETF Registered Shares o.N."),
        hasCurrencyCode("EUR"))));
    
    // check buy sell transaction
    assertThat(results, hasItem(purchase(
        hasDate("2019-05-13T12:14"), hasShares(1.00),
        hasSource("Kauf01.txt"),
        hasNote("Order: dead-beef | Ausführung: ab12-c3de"),
        hasAmount("EUR", 25.05), hasGrossValue("EUR", 24.05),
        hasTaxes("EUR", 0.00), hasFees("EUR", 1.00))));
}
```

The test cases ensure that:
1. The correct number of items is extracted
2. Securities have the correct attributes (ISIN, WKN, name, currency)
3. Transactions have the correct attributes (date, shares, amount, fees, taxes)
4. Error handling works as expected

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:84-126]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/comdirect/ComdirectPDFExtractorTest.java:66-87]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/dkb/DkbPDFExtractorTest.java:66-108]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/ExtractorMatchers.java:32-45]()

## Implementing a New Bank Extractor

To add support for a new bank or broker, you need to implement a new extractor class by extending `AbstractPDFExtractor` and adding specific patterns for the bank's document formats.

Key steps:

1. **Create a new class** extending `AbstractPDFExtractor`
2. **Register bank identifiers** using `addBankIdentifier()`
3. **Implement transaction type methods** for supported document types
4. **Define document types and blocks** for each transaction type
5. **Create test cases** with anonymized sample documents

Example skeleton for a new extractor:

```java
public class NewBankPDFExtractor extends AbstractPDFExtractor
{
    public NewBankPDFExtractor(Client client)
    {
        super(client);
        
        // Add bank identifiers
        addBankIdentifier("New Bank AG");
        addBankIdentifier("unique text from PDF");
        
        // Add transaction type support
        addBuySellTransaction();
        addDividendeTransaction();
        // Add more as needed
    }
    
    @Override
    public String getLabel()
    {
        return "New Bank AG";
    }
    
    private void addBuySellTransaction()
    {
        // Define document type
        var type = new DocumentType("document type pattern");
        this.addDocumentTyp(type);
        
        // Create transaction parser
        var pdfTransaction = new Transaction<BuySellEntry>();
        
        // Define blocks
        var firstRelevantLine = new Block("regex pattern");
        type.addBlock(firstRelevantLine);
        firstRelevantLine.set(pdfTransaction);
        
        // Define extraction patterns
        pdfTransaction // [...]
    }
}
```

The challenge in implementing a new extractor is identifying the correct patterns in the bank's documents and creating appropriate matchers. Study existing extractors for similar banks to understand the common patterns and approaches.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/AbstractPDFExtractor.java:45-92]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java:25-55]()

## Conclusion

Bank-specific extractors are a crucial part of Portfolio Performance's data import system, allowing users to easily import their financial data from a wide range of institutions. Each extractor is carefully designed to handle the specific document formats of its target bank, providing a seamless import experience.

The extensible architecture of the system allows for the addition of new bank support as needed, making Portfolio Performance compatible with a growing number of financial institutions over time.

---

# Page: Performance Calculation

# Performance Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/GroupByTaxonomyTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioMergeTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/snapshot/PortfolioSnapshotTest.java)
- [name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java](name.abuchen.portfolio.tests/src/scenarios/CurrencyTestCase.java)
- [name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml](name.abuchen.portfolio.tests/src/scenarios/currency_sample.xml)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/StatementOfAssetsView.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/AccountTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/PortfolioTransaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java](name.abuchen.portfolio/src/name/abuchen/portfolio/model/Transaction.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Money.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MoneyCollectors.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/MutableMoney.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Quote.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java](name.abuchen.portfolio/src/name/abuchen/portfolio/money/Values.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AccountSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetCategory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/AssetPosition.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupByTaxonomy.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/GroupEarningsByAccount.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/PortfolioSnapshot.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java](name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java)

</details>



This page explains the performance calculation system in Portfolio Performance, including how investment returns are calculated, what metrics are provided, and how different methodologies affect the results. The performance calculation system provides various metrics to evaluate the performance of portfolios and track returns over specified time periods.

For information about data import mechanisms, see [Data Import](#5). For information about quote data retrieval from online sources, see [Quote Data Retrieval](#7).

## 1. Overview of Performance Calculation

The performance calculation system in Portfolio Performance provides detailed analysis of investment performance by tracking changes in valuation over a specified time period. It breaks down performance into various components such as capital gains, income, and costs.

The performance calculation is based on a snapshot approach, where the application compares the state of a portfolio at two points in time, and analyzes all transactions that occurred during that period to determine various performance categories. The system supports both time-weighted and money-weighted (IRR) performance metrics.

```mermaid
flowchart TD
    subgraph "Performance Calculation Flow"
        A["User selects time period"] --> B["Create snapshot at start date"]
        B --> C["Create snapshot at end date"]
        C --> D["Calculate transactions during period"]
        D --> E["Categorize performance components"]
        E --> F["Calculate IRR"]
        F --> G["Display performance metrics"]
    end
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:42-180](). [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java:1-162](). [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:87-207]().

## 2. Core Components

The performance calculation system consists of several key components that work together to analyze portfolio performance:

```mermaid
classDiagram
    class ClientPerformanceSnapshot {
        -Client client
        -CurrencyConverter converter
        -Interval period
        -ClientSnapshot snapshotStart
        -ClientSnapshot snapshotEnd
        -boolean useFifo
        +calculate()
        +getPerformanceIRR()
        +getAbsoluteDelta()
        +getValue(CategoryType)
    }
    
    class Category {
        -String label
        -String sign
        -Money valuation
        -List~Position~ positions
    }
    
    class Position {
        -String label
        -Security security
        -Money value
        -Money forexGain
        +getValue()
        +getForexGain()
    }
    
    class CategoryType {
        <<enumeration>>
        INITIAL_VALUE
        CAPITAL_GAINS
        REALIZED_CAPITAL_GAINS
        EARNINGS
        FEES
        TAXES
        CURRENCY_GAINS
        TRANSFERS
        FINAL_VALUE
    }
    
    ClientPerformanceSnapshot -- Category : contains
    Category -- Position : contains
    ClientPerformanceSnapshot -- CategoryType : uses
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:42-690](). [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientSnapshot.java:21-161]().

## 3. Performance Categories

Performance calculation in Portfolio Performance classifies results into several distinct categories, helping users understand the different components of their returns:

### 3.1 Primary Performance Categories

The performance calculation system breaks down the performance into the following categories:

| Category | Description |
|----------|-------------|
| Initial Value | The value of all assets at the start of the selected period |
| Capital Gains | Unrealized price appreciation/depreciation of held securities |
| Realized Capital Gains | Gains/losses from securities sold during the period |
| Earnings | Dividends, interest, and other income received |
| Fees | Transaction fees, account fees, and other costs |
| Taxes | Taxes paid on transactions and income |
| Currency Gains | Gains/losses from changes in exchange rates |
| Transfers | Net deposits/withdrawals during the period |
| Final Value | The value of all assets at the end of the selected period |

```mermaid
flowchart LR
    subgraph "Performance Components"
        IV["Initial Value"] --> |"+"| RCG["Realized Capital Gains"]
        RCG --> |"+"| CG["Capital Gains"]
        CG --> |"+"| E["Earnings"]
        E --> |"-"| F["Fees"]
        F --> |"-"| T["Taxes"]
        T --> |"+"| Curr["Currency Gains"]
        Curr --> |"+"| Tr["Transfers"]
        Tr --> |"="| FV["Final Value"]
    end
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:161-187](). [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:334-376]().

### 3.2 Calculation of Each Category

#### Initial and Final Values

The system creates snapshots of the client's assets at the start and end dates, calculating the total monetary value of all securities and cash accounts.

```
Initial Value = Value of all assets on start date
Final Value = Value of all assets on end date
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:332-351]().

#### Capital Gains

The system calculates both realized and unrealized capital gains:

- **Unrealized Capital Gains**: Price appreciation of currently held securities
- **Realized Capital Gains**: Profits or losses from securities sold during the period

Capital gains can be calculated using either FIFO (First-In-First-Out) or Moving Average methods, which affects how the cost basis is determined.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:370-414]().

#### Earnings

This includes dividends, interest, and other types of income:

```
Earnings = Dividends + Interest + Other Income
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:422-568]().

#### Fees and Taxes

Fees include transaction fees, account fees, and other costs. Taxes include capital gains taxes, dividend taxes, etc.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:422-596]().

#### Currency Gains

For investments in foreign currencies, the system calculates gains or losses due to exchange rate fluctuations.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:599-689]().

## 4. Performance Metrics

Portfolio Performance provides several metrics to evaluate performance:

### 4.1 Absolute Performance

The absolute performance is the total change in value, adjusted for cash flows:

```
Absolute Delta = Final Value - Initial Value - Transfers
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:263-287]().

### 4.2 Internal Rate of Return (IRR)

The IRR is a money-weighted performance measure that calculates the annualized return, taking into account the timing and amount of cash flows:

```mermaid
flowchart LR
    subgraph "IRR Calculation"
        A["Collect all cash flows\nwith dates"] --> B["Add initial value\nas negative cash flow"]
        B --> C["Add final value\nas positive cash flow"]
        C --> D["Apply IRR algorithm"]
        D --> E["Return annualized IRR"]
    end
```

The IRR is calculated using a numerical algorithm that finds the discount rate at which the net present value of all cash flows equals zero.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientIRRYield.java:1-161](). [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:353]().

### 4.3 Tax and Fee Metrics

Portfolio Performance also calculates metrics related to taxes and fees:

- **Portfolio Tax Rate**: The ratio of taxes paid to gross returns
- **Portfolio Fee Rate**: The ratio of fees paid to gross returns

These metrics help users understand the impact of taxes and fees on their overall performance.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:296-328]().

## 5. Capital Gains Calculation Methods

Portfolio Performance supports two methods for calculating capital gains:

### 5.1 FIFO Method (First-In-First-Out)

In the FIFO method, it's assumed that securities bought first are sold first. This affects the cost basis used for calculating capital gains:

```
Cost Basis = Purchase Price of Oldest Holdings
```

When securities are sold, the cost basis is determined from the oldest shares in the portfolio.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:364-382]().

### 5.2 Moving Average Method

In the Moving Average method, the cost basis is the weighted average cost of all shares held:

```
Cost Basis = Average Purchase Price of All Holdings
```

This method smooths out the cost basis over time as new purchases are made.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:389-402]().

### 5.3 Method Selection

Users can choose which method to use through the performance view's configuration:

```mermaid
flowchart TD
    A["User selects capital gains method"] --> B{"FIFO selected?"}
    B -->|Yes| C["Calculate capital gains\nusing FIFO method"]
    B -->|No| D["Calculate capital gains\nusing Moving Average method"]
    C --> E["Display capital gains\nin performance view"]
    D --> E
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:134-162]().

## 6. Currency Handling

Portfolio Performance handles investments in multiple currencies, calculating both the performance in each currency and the impacts of currency exchange rate fluctuations:

### 6.1 Currency Conversion

The system uses a `CurrencyConverter` to convert monetary amounts from one currency to another using historical exchange rates:

```mermaid
flowchart LR
    A["Transaction in\nforeign currency"] --> B["Currency Converter"]
    B --> C["Exchange Rate Provider"]
    C --> D["Historical\nExchange Rates"]
    D --> E["Converted amount\nin base currency"]
```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverter.java:1-71](). [name.abuchen.portfolio/src/name/abuchen/portfolio/money/CurrencyConverterImpl.java:1-61]().

### 6.2 Currency Gains Calculation

Portfolio Performance calculates currency gains or losses for investments in foreign currencies:

```
Currency Gain = (Current Exchange Rate - Purchase Exchange Rate) * Investment Amount
```

This allows users to separate performance due to security price changes from performance due to currency fluctuations.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:599-689]().

## 7. UI Components for Performance Analysis

The performance view in Portfolio Performance provides several tabs and components for analyzing performance:

### 7.1 Performance View Structure

```mermaid
flowchart TD
    subgraph "Performance View"
        A["Performance Calculation Tab"] --> B["Assets at Start Tab"]
        B --> C["Assets at End Tab"]
        C --> D["Earnings Tab"]
        D --> E["Earnings by Account Tab"]
        E --> F["Taxes Tab"]
        F --> G["Fees Tab"]
    end
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:215-228]().

### 7.2 Performance Calculation UI

The main performance calculation tab displays a hierarchical tree of performance categories and their values:

| Category | Value | Forex Gains |
|----------|-------|-------------|
| Initial Value | X | - |
| Capital Gains | Y | Z |
| ... | ... | ... |
| Final Value | A | - |

This allows users to drill down into each category to see the individual positions contributing to that category.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:264-429]().

### 7.3 Transaction Views

The earnings, taxes, and fees tabs display the individual transactions contributing to each category, allowing users to see the detailed breakdown of their performance.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:463-778]().

## 8. Integration with Other Components

The performance calculation system integrates with other components of Portfolio Performance:

### 8.1 Portfolio and Account Integration

The performance calculation uses data from portfolios and accounts to calculate performance metrics. It analyzes transactions in both portfolios and accounts to determine the different performance categories.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:435-535]().

### 8.2 Price Data Integration

The system uses security price data to calculate security values at the start and end dates, as well as for calculating capital gains.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/SecurityPosition.java:1-144]().

### 8.3 Transaction Analysis

The performance calculation analyzes transactions during the specified period to determine earnings, fees, taxes, and other performance components.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/snapshot/ClientPerformanceSnapshot.java:422-596]().

## 9. Configuration Options

Portfolio Performance provides several configuration options for performance calculation:

### 9.1 Time Period Selection

Users can select the time period for performance analysis, including custom date ranges.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:144-162]().

### 9.2 Pre-Tax or Post-Tax Analysis

Users can choose to view performance with or without considering taxes, allowing for pre-tax or post-tax analysis.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:134-143]().

### 9.3 Capital Gains Method

As mentioned earlier, users can choose between FIFO and Moving Average methods for capital gains calculation.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/views/PerformanceView.java:144-162]().

## 10. Summary

The performance calculation system in Portfolio Performance provides a comprehensive framework for analyzing investment performance. It breaks down performance into various categories, calculates different performance metrics, and supports multiple calculation methods and configurations.

Key features include:
- Detailed categorization of performance components
- Support for both FIFO and Moving Average cost basis methods
- Currency conversion and forex gain calculation
- IRR (money-weighted) performance metric
- Pre-tax and post-tax analysis options

This system allows users to gain deep insights into their investment performance and understand the factors contributing to their returns.

---

# Page: Quote Data Retrieval

# Quote Data Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/response_yahoo_historical.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/response_yahoo_historical.txt)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/ProgressMonitorFactory.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/util/ProgressMonitorFactory.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java](name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java)

</details>



## 1. Overview and Purpose

This document details the Quote Data Retrieval system in Portfolio Performance, which is responsible for obtaining security price data from various online sources and incorporating it into the portfolio model. The system supports retrieving both historical quotes and the latest quotes for securities.

The Quote Data Retrieval system provides a flexible architecture that allows different data sources to be used as quote feeds, including Yahoo Finance, HTML tables on websites, and manual entry. This enables users to track prices for a wide range of financial instruments, including stocks, funds, cryptocurrencies, and more.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java]()

## 2. System Architecture

The Quote Data Retrieval system is built around the `QuoteFeed` interface, with multiple implementations for different data sources. The following diagram illustrates the high-level architecture:

```mermaid
classDiagram
    class QuoteFeed {
        <<interface>>
        +String getId()
        +String getName()
        +Optional~String~ getHelpURL()
        +Optional~LatestSecurityPrice~ getLatestQuote(Security)
        +QuoteFeedData getHistoricalQuotes(Security, boolean)
        +QuoteFeedData previewHistoricalQuotes(Security)
        +List~Exchange~ getExchanges(Security, List~Exception~)
    }
    
    QuoteFeed <|-- YahooFinanceQuoteFeed
    QuoteFeed <|-- HTMLTableQuoteFeed
    QuoteFeed <|-- ManualQuoteFeed
    
    YahooFinanceQuoteFeed <|-- YahooFinanceAdjustedCloseQuoteFeed
    
    class YahooFinanceQuoteFeed {
        +String rpcLatestQuote(Security)
        -String requestData(Security, LocalDate)
        #QuoteFeedData extractQuotes(String)
    }
    
    class HTMLTableQuoteFeed {
        -PageCache cache
        -Column[] COLUMNS
        +Pair~String,List~ parseFromURL(String, boolean, QuoteFeedData)
        +List~LatestSecurityPrice~ parseFromHTML(String, QuoteFeedData)
    }
    
    class ManualQuoteFeed {
        +String getId()
        +String getName()
        +QuoteFeedData getHistoricalQuotes(Security, boolean)
    }
    
    class YahooFinanceAdjustedCloseQuoteFeed {
        #JSONArray extractQuotesArray(JSONObject)
    }
    
    class Security {
        +String name
        +String isin
        +String tickerSymbol
        +String feedURL
        +String latestFeed
        +String latestFeedURL
        +List~SecurityPrice~ prices
    }
    
    class LatestSecurityPrice {
        +LocalDate date
        +long value
        +long high
        +long low
        +long volume
    }
    
    QuoteFeed ..> Security : uses
    QuoteFeed --> LatestSecurityPrice : creates
```

Sources: 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java]() 
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java]()

## 3. Quote Retrieval Process

The following sequence diagram illustrates the process of retrieving quotes from online sources:

```mermaid
sequenceDiagram
    participant Client
    participant Security
    participant QuoteFeed
    participant DataSource
    
    Client->>Security: Get quotes
    Security->>QuoteFeed: getHistoricalQuotes(security, collectRawResponse)
    alt Yahoo Finance Feed
        QuoteFeed->>DataSource: requestData(security, startDate)
        DataSource-->>QuoteFeed: JSON response
        QuoteFeed->>QuoteFeed: extractQuotes(responseBody)
    else HTML Table Feed
        QuoteFeed->>DataSource: getHtml(url)
        DataSource-->>QuoteFeed: HTML response
        QuoteFeed->>QuoteFeed: parse(url, document, data)
    end
    QuoteFeed-->>Security: QuoteFeedData with prices
    Security-->>Client: Updated security
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java:128-168]()
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:374-461]()

## 4. QuoteFeed Interface

The `QuoteFeed` interface defines the contract for all quote feed implementations. It provides methods for retrieving both the latest quote and historical quotes for a security.

### Key Methods

- **getId()**: Returns the technical identifier of the quote feed
- **getName()**: Returns the display name of the quote feed
- **getLatestQuote(Security)**: Retrieves the latest quote for a security
- **getHistoricalQuotes(Security, boolean)**: Retrieves historical quotes for a security
- **previewHistoricalQuotes(Security)**: Retrieves a sample of historical quotes for preview purposes
- **getExchanges(Security, List<Exception>)**: Returns available exchanges for a security

The interface also defines a constant `MANUAL` which is used to identify manually entered quotes.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/QuoteFeed.java:13-84]()

## 5. Quote Feed Implementations

### 5.1 Yahoo Finance Quote Feed

The `YahooFinanceQuoteFeed` implements the `QuoteFeed` interface to retrieve quotes from Yahoo Finance. It uses Yahoo's JSON API to fetch both latest and historical quotes.

#### Key Features

- Retrieves data using Yahoo Finance's v8 API
- Supports both latest quotes and historical quotes
- Handles timezone conversion
- Manages different date ranges based on the requested period
- Converts between GBP and GBX currency formats when needed

#### Data Extraction Process

The Yahoo Finance Quote Feed follows these steps to extract quotes:

1. Determine the appropriate date range based on the requested start date
2. Build the API URL with the security's ticker symbol and date range
3. Make an HTTP request to the Yahoo Finance API
4. Parse the JSON response to extract quote data
5. Convert the extracted data into `LatestSecurityPrice` objects

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeed.java:42-380]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java:27-186]()

### 5.2 Yahoo Finance Adjusted Close Quote Feed

The `YahooFinanceAdjustedCloseQuoteFeed` extends the `YahooFinanceQuoteFeed` to use adjusted close prices instead of regular close prices. It overrides the `extractQuotesArray` method to extract the "adjclose" values from the response instead of the regular "close" values.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/YahooFinanceAdjustedCloseQuoteFeed.java:10-42]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/online/impl/YahooFinanceQuoteFeedTest.java:140-168]()

### 5.3 HTML Table Quote Feed

The `HTMLTableQuoteFeed` implements the `QuoteFeed` interface to extract quotes from HTML tables on websites. It uses JSoup to parse HTML and locate tables containing price data.

#### Key Features

- Generic implementation that can extract data from various HTML table formats
- Uses regular expressions to identify table columns
- Supports different date formats and locales
- Handles different number formats (decimal separators, thousands separators)
- Includes caching to avoid repeated web requests

#### Data Extraction Process

The HTML Table Quote Feed follows these steps:

1. Load the HTML from the provided URL
2. Parse the HTML using JSoup
3. Identify tables that may contain quote data
4. Analyze table headers to determine which columns contain date, price, high, low, etc.
5. Extract data from the table rows
6. Convert the extracted data into `LatestSecurityPrice` objects

The following diagram illustrates the column extraction process:

```mermaid
flowchart TD
    A["HTML Document"] --> B["Locate HTML Tables"]
    B --> C["Identify Table Headers"]
    C --> D["Match Column Patterns"]
    D --> E{Is Valid?}
    E -- Yes --> F["Extract Data from Rows"]
    E -- No --> G["Try Next Table"]
    F --> H["Convert to LatestSecurityPrice"]
    
    subgraph "Column Types"
        I["DateColumn"]
        J["TimeColumn"]
        K["CloseColumn"]
        L["HighColumn"]
        M["LowColumn"]
    end
    
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
```

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:54-771]()

### 5.4 Manual Quote Feed

The `ManualQuoteFeed` is a minimal implementation of the `QuoteFeed` interface for manually entered quotes. It returns empty results for `getHistoricalQuotes` since the prices are manually entered by the user rather than automatically retrieved.

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/ManualQuoteFeed.java:8-28]()

## 6. Data Model

The Quote Data Retrieval system interacts with several key classes in the Portfolio Performance data model:

### 6.1 Security

The `Security` class represents a financial instrument that can have quotes. It includes properties like:

- Name
- ISIN
- Ticker Symbol
- Feed URL (for retrieving quotes)
- Latest Feed (which feed to use for latest quotes)
- Latest Feed URL (specific URL for latest quotes)
- List of prices

### 6.2 LatestSecurityPrice

The `LatestSecurityPrice` class represents a security price at a specific date. It includes:

- Date
- Value (price)
- High (highest price of the day)
- Low (lowest price of the day)
- Volume (trading volume)

The price values are stored as long integers, typically multiplied by a factor (e.g., 10000) to avoid floating point issues.

### 6.3 QuoteFeedData

The `QuoteFeedData` class serves as a container for retrieved quotes and related data:

- List of `LatestSecurityPrice` objects
- List of error messages
- Raw responses from the data sources

## 7. Integration with Client Model

The Quote Data Retrieval system integrates with the client model as illustrated in the following diagram:

```mermaid
flowchart TB
    A["Client"] --> B["Security"]
    B --> C["FeedURL"]
    B --> D["LatestFeed"]
    B --> E["LatestFeedURL"]
    
    C --> F["QuoteFeed Implementation"]
    D --> F
    E --> F
    
    F --> G["getHistoricalQuotes()"]
    F --> H["getLatestQuote()"]
    
    G --> I["QuoteFeedData"]
    H --> J["LatestSecurityPrice"]
    
    I --> K["SecurityPrice List"]
    J --> K
    
    K --> B
    B --> A
```

When a user wants to update the quotes for a security:

1. The application determines which quote feed to use based on the security's feed configuration
2. It calls the appropriate quote feed methods to retrieve the data
3. The quote feed makes web requests to the data source (Yahoo Finance, HTML tables, etc.)
4. The retrieved data is parsed and converted into `LatestSecurityPrice` objects
5. These prices are then added to the security's price list
6. The client model is updated with the new price data

## 8. Error Handling

The Quote Data Retrieval system includes robust error handling mechanisms:

- Each quote feed implementation captures and reports errors during the data retrieval process
- Errors are collected in the `QuoteFeedData` object and can be displayed to the user
- The system attempts to continue processing even if some errors occur
- For HTML table parsing, the system will try multiple tables and column patterns before giving up

## 9. Cache Management

The HTML Table Quote Feed implements caching to improve performance and reduce the number of web requests:

- Successfully retrieved pages are cached using a `PageCache` object
- Subsequent requests for the same URL will use the cached data instead of making a new request
- This reduces load on the source websites and improves application performance

Sources:
- [name.abuchen.portfolio/src/name/abuchen/portfolio/online/impl/HTMLTableQuoteFeed.java:352]()

## 10. Configuration and Extension

The Quote Data Retrieval system is designed to be extensible. New quote feed implementations can be added by implementing the `QuoteFeed` interface. The system also allows for configuration at multiple levels:

- Global configuration for which quote feed to use by default
- Per-security configuration for which feed to use for a specific security
- Separate configuration for historical quotes and latest quotes

This flexibility allows users to configure the system to meet their specific needs and to work with various data sources.

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_cs.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_es.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_fr.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_it.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_nl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pl.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_pt.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_ru.properties)
- [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties](name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_sk.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java](name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_cs.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_cs.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_da.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_da.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_de.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_de.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_es.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_es.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_fr.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_fr.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_it.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_it.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_nl.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_nl.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pl.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pl.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pt.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_pt.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_ru.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_ru.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_sk.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_sk.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_zh.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/messages_zh.properties)

</details>



This page documents the internationalization (i18n) implementation in Portfolio Performance, explaining how the application supports multiple languages, manages locale-specific resources, and allows for seamless localization of user interface elements.

## Overview

Portfolio Performance uses Eclipse's National Language Support (NLS) system to handle internationalization. The application automatically selects the appropriate language based on the user's system locale and includes translations for multiple languages:

- English (default)
- German (de)
- French (fr)
- Spanish (es)
- Italian (it)
- Dutch (nl)
- Portuguese (pt)
- Russian (ru)
- Czech (cs)
- Slovak (sk)
- Polish (pl)

The i18n system is organized into two main modules:
1. UI module translations - for interface elements
2. Core module translations - for business logic and model elements

## Message Bundle Structure

```mermaid
graph TD
    subgraph "User Interface Module"
        UIBundle["messages.properties (English default)"]
        UIBundle_de["messages_de.properties (German)"]
        UIBundle_fr["messages_fr.properties (French)"]
        UIBundle_es["messages_es.properties (Spanish)"]
        UIBundle_other["Other UI language bundles..."]
    end
    
    subgraph "Core Module"
        CoreBundle["messages.properties (English default)"]
        CoreBundle_de["messages_de.properties (German)"]
        CoreBundle_fr["messages_fr.properties (French)"]
        CoreBundle_es["messages_es.properties (Spanish)"]
        CoreBundle_other["Other core language bundles..."]
    end
    
    UIMessages["Messages.java (UI)"] --> UIBundle
    UIMessages --> UIBundle_de
    UIMessages --> UIBundle_fr
    UIMessages --> UIBundle_es
    UIMessages --> UIBundle_other
    
    CoreMessages["Messages.java (Core)"] --> CoreBundle
    CoreMessages --> CoreBundle_de
    CoreMessages --> CoreBundle_fr
    CoreMessages --> CoreBundle_es
    CoreMessages --> CoreBundle_other
    
    UserLocale["User's System Locale"] --> UIMessages
    UserLocale --> CoreMessages
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties](), [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_de.properties](), [name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties](), [name.abuchen.portfolio/src/name/abuchen/portfolio/messages_de.properties]()

Java properties files store the translated strings with key-value pairs where:
- The **key** is a consistent identifier used across all language files
- The **value** is the translated text in the specific language

For example:
```
# English (default)
AccountFilterRetiredAccounts = Hide inactive accounts

# German
AccountFilterRetiredAccounts = Inaktive Konten ausblenden
```

## Implementation Details

### Message Loading Classes

Two primary classes handle loading of message resources:

1. `name.abuchen.portfolio.ui.Messages` - For UI strings
2. `name.abuchen.portfolio.Messages` - For core business logic strings

Both classes extend Eclipse's `NLS` class and use the `NLS.initializeMessages()` method to load the appropriate message bundle based on the user's locale.

```mermaid
classDiagram
    class NLS {
        +initializeMessages(String bundleName, Class clazz)
    }
    
    class UIMessages {
        +static final String BUNDLE_NAME
        +static String AccountFilterRetiredAccounts
        +static String AccountMenuActivate
        +static String AccountMenuAdd
        +... (many more string fields)
    }
    
    class CoreMessages {
        +static final String BUNDLE_NAME
        +static String AttributesAUMColumn
        +static String AttributesAUMName
        +static String CSVColumn_AccountName
        +... (many more string fields)
    }
    
    UIMessages --|> NLS : extends
    CoreMessages --|> NLS : extends
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java:1-7](), [name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java:1-7]()

### Using Translated Strings in Code

To use translated strings in code, developers reference the static fields from the appropriate `Messages` class:

```java
// Example of using a translated string in a UI component
label.setText(Messages.AccountFilterRetiredAccounts);

// Example from core code
String columnName = Messages.CSVColumn_AccountName;
```

### Parameterized Strings

Many translations contain placeholders (such as `{0}`, `{1}`, etc.) for dynamic content, which are replaced at runtime:

```
// In messages.properties
AccountMenuDeleteConfirm = Do you really want to delete account ''{0}''?

// In Java code
String message = MessageFormat.format(Messages.AccountMenuDeleteConfirm, accountName);
```

This allows for proper sentence structure in all languages while accommodating dynamic content.

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages.properties:19]()

### Date and Number Formatting

The application supports locale-specific formatting for dates and numbers:

```
// Date format patterns in message bundles
CSVFormatDDMMMYYYY = dd-MMM-yyyy (current language)
CSVFormatDDMMYY = DD.MM.YY
CSVFormatYYYYMMDD = YYYY-MM-DD
```

These patterns are used with Java's `SimpleDateFormat` to ensure dates are presented in culturally appropriate formats.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/messages.properties:99-135]()

## Adding a New Language

To add support for a new language:

1. Create new message bundle files for the language:
   - `name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/messages_<language-code>.properties`
   - `name.abuchen.portfolio/src/name/abuchen/portfolio/messages_<language-code>.properties`

2. Translate all keys from the default (English) message bundles, preserving placeholders and formatting.

3. The NLS system will automatically detect the new language files and use them when a user's locale matches.

## Locale Detection and Fallback

The NLS system uses Java's standard locale detection to identify the user's preferred language:

1. First, it looks for an exact match (e.g., `fr_CA` for Canadian French)
2. If not found, it falls back to the language-only match (e.g., `fr`)
3. If no match is found, it defaults to the base properties file (English)

## Best Practices

When developing features that require i18n:

1. **Never hardcode user-visible strings** - Always use the Messages system
2. **Add new strings** to at least the default (English) message file
3. **Use placeholders** for dynamic content rather than string concatenation
4. **Provide context** for translators through clear key names
5. **Allow for text expansion** in UI design, as translations may be longer than English
6. **Test with different locales** to ensure proper display

## Internationalization Flow

```mermaid
graph TD
    A["User Interface Code"] -->|"Messages.stringKey"| B["Messages.java (UI)"]
    C["Core Business Logic"] -->|"Messages.stringKey"| D["Messages.java (Core)"]
    
    B -->|"NLS.initializeMessages()"| E["Eclipse NLS System"]
    D -->|"NLS.initializeMessages()"| E
    
    E -->|"Loads appropriate bundle"| F["User's Locale"]
    
    F -->|"de"| G["German Properties Files"]
    F -->|"fr"| H["French Properties Files"]
    F -->|"es"| I["Spanish Properties Files"]
    F -->|"default/en"| J["English Properties Files"]
    F -->|"other locales"| K["Other Language Files..."]
    
    G --> L["Localized UI"]
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [name.abuchen.portfolio.ui/src/name/abuchen/portfolio/ui/Messages.java](), [name.abuchen.portfolio/src/name/abuchen/portfolio/Messages.java]()

## Conclusion

Portfolio Performance's internationalization architecture follows industry best practices by separating content from code, allowing for the addition of new languages without modifying application logic. The use of Eclipse's NLS system provides a robust foundation for multi-language support that handles locale detection, fallback mechanisms, and dynamic string formatting.

---

# Page: Calendar and Holiday Management

# Calendar and Holiday Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_cs.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_cs.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_de.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_de.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_es.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_es.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_fr.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_fr.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_nl.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_nl.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_pt.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_pt.properties)

</details>



## Purpose and Scope

The Calendar and Holiday Management system in Portfolio Performance provides a framework for tracking exchange holidays and trading days for financial markets worldwide. This enables accurate scheduling and calculation of trading activities, ensuring that operations like performance calculations and trade date handling properly account for non-trading days.

This document covers the trade calendar architecture, how holidays are defined, and the predefined calendars available in the system. For information about how trading dates affect performance calculations, see the Performance Calculation page [6](#6).

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:87-413]()

## System Architecture

The Calendar system is built around a centralized manager that maintains a registry of available calendars. Each calendar encapsulates trading day rules for a specific exchange or market and includes definitions for weekends and holidays.

```mermaid
classDiagram
    TradeCalendarManager --> "n" TradeCalendar : manages
    TradeCalendar --> "n" Holiday : contains
    Holiday --> "1" HolidayName : has
    Holiday --> "1" HolidayType : calculatedBy
    Security --> "0..1" TradeCalendar : references
    
    class TradeCalendarManager {
        -Map~String, TradeCalendar~ CACHE
        -String defaultCalendarCode
        +getDefaultInstance()
        +getInstance(String code)
        +getInstance(Security security)
        +setDefaultCalendarCode(String code)
        +getAvailableCalendar()
    }
    
    class TradeCalendar {
        -String code
        -String description
        -Set~DayOfWeek~ weekendDays
        -List~Holiday~ holidays
        +isHoliday(LocalDate date)
        +getHolidays(int year)
        +add(HolidayType type)
    }
    
    class Holiday {
        -HolidayName name
        -int validFromYear
        -int validToYear
        +LocalDate getDate(int year)
        +boolean isValid(int year)
    }
    
    class HolidayType {
        +fixed(HolidayName name, Month month, int day)
        +easter(HolidayName name, int daysFromEaster)
        +weekday(HolidayName name, int week, DayOfWeek day, Month month)
    }
```

*System Architecture of the Calendar and Holiday Management*

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:87-98](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java:6-88]()

## Trade Calendar Model

### Core Components

The calendar system consists of these main components:

1. **TradeCalendarManager** - Central registry that maintains all available calendars
2. **TradeCalendar** - Represents a specific exchange calendar with its unique trading day rules
3. **Holiday** - Defines a specific non-trading day with a name and calculation method
4. **HolidayName** - Enumeration of all possible holiday names with internationalization support
5. **HolidayType** - Defines different calculation methods for holidays

### Calendar Initialization

All trade calendars are initialized statically when the `TradeCalendarManager` class is loaded. The system includes predefined calendars for major exchanges worldwide, each with their specific holidays and trading rules.

```mermaid
flowchart TD
    A["TradeCalendarManager.static{}"] --> B["Create Default Calendar"]
    A --> C["Create Germany Calendar"]
    A --> D["Create NYSE Calendar"]
    A --> E["Create LSE Calendar"]
    A --> F["Create Euronext Calendar"]
    A --> G["Create Other Calendars..."]
    
    B --> H["Add Standard Holidays"]
    C --> I["Add Germany-specific Holidays"]
    D --> J["Add US-specific Holidays"]
    E --> K["Add UK-specific Holidays"]
    
    H --> L["New Year"]
    H --> M["Good Friday"]
    H --> N["Easter Monday"]
    H --> O["Labor Day"]
    H --> P["Christmas"]
    
    I --> Q["German Unity Day"]
    I --> R["Reformation Day"]
    
    J --> S["Martin Luther King Day"]
    J --> T["Presidents' Day"]
    J --> U["Memorial Day"]
    J --> V["Independence Day"]
    J --> W["Thanksgiving"]
    
    K --> X["Bank Holidays"]
    K --> Y["Royal Events"]
```

*Initialization Flow of Predefined Calendars*

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:98-364]()

## Holiday Calculation Types

The system supports three primary methods for calculating holidays:

### 1. Fixed Date Holidays

These holidays occur on the same date each year (e.g., Christmas on December 25th). Some fixed holidays can include rules to adjust the date if it falls on a weekend.

Example from code:
```
tc.add(fixed(NEW_YEAR, Month.JANUARY, 1));
tc.add(fixed(CHRISTMAS, Month.DECEMBER, 25).moveIf(DayOfWeek.SATURDAY, -1).moveIf(DayOfWeek.SUNDAY, 1));
```

### 2. Easter-based Holidays

These holidays are calculated relative to Easter Sunday, which itself varies each year. Examples include Good Friday (2 days before Easter) and Easter Monday (1 day after Easter).

Example from code:
```
tc.add(easter(GOOD_FRIDAY, -2));
tc.add(easter(EASTER_MONDAY, 1));
```

### 3. Weekday-based Holidays

These holidays are defined as a specific weekday in a specific week of a month (e.g., "third Monday in January" for Martin Luther King Jr. Day in the US).

Example from code:
```
tc.add(weekday(MARTIN_LUTHER_KING, 3, DayOfWeek.MONDAY, Month.JANUARY));
```

### Special Holiday Rules

Holidays can also have additional rules:

- **Validity periods**: Holidays can be valid only from a certain year or until a certain year
  ```
  tc.add(fixed(UNIFICATION_GERMANY, Month.OCTOBER, 3).validFrom(1990).validTo(2000));
  ```

- **One-time holidays**: Special events like state funerals or royal celebrations
  ```
  tc.add(fixed(STATE_FUNERAL, Month.DECEMBER, 5).onlyIn(2018));
  ```

- **Exception years**: Years when a normally occurring holiday doesn't happen
  ```
  tc.add(weekday(EARLY_MAY_BANK_HOLIDAY, 1, DayOfWeek.MONDAY, Month.MAY).exceptIn(1995).exceptIn(2020));
  ```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:100-108](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:132-152]()

## Predefined Calendars

The system includes predefined calendars for major financial markets. Below is a table of the most important ones:

| Calendar Code | Description | Notable Holidays | Weekend Days |
|---------------|-------------|------------------|--------------|
| default | Default Calendar | New Year, Good Friday, Easter Monday, Labor Day, Christmas | Saturday, Sunday |
| nyse | New York Stock Exchange | MLK Day, Presidents' Day, Memorial Day, Independence Day, Thanksgiving | Saturday, Sunday |
| lse | London Stock Exchange | Bank Holidays, Royal Events | Saturday, Sunday |
| euronext | Euronext | New Year, Good Friday, Easter Monday, Labor Day, Christmas | Saturday, Sunday |
| asx | Australian Stock Exchange | Australia Day, ANZAC Day, King's Birthday | Saturday, Sunday |
| TARGET2 | Banking Day in Euro Zone | New Year, Good Friday, Easter Monday, Labor Day, Christmas | Saturday, Sunday |
| six | Swiss Exchange | New Year, Berchtoldstag, Good Friday, Easter Monday, Ascension Day | Saturday, Sunday |

Some specialized calendars also exist:

- **first-of-the-month**: A special calendar that only considers the first day of each month as a trading day
- **empty**: A calendar with no holidays (every weekday is a trading day)

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:100-363]()

## Calendar Usage and Integration

### Calendar Selection for Securities

Securities can be associated with specific trade calendars. When no specific calendar is assigned, the default calendar is used.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Manager as "TradeCalendarManager"
    participant Security as "Security"
    participant Calendar as "TradeCalendar"
    
    Client->>Manager: getInstance(security)
    Manager->>Security: getCalendar()
    Security-->>Manager: calendarCode
    
    alt Security has calendar code
        Manager->>Manager: CACHE.get(calendarCode)
        Manager-->>Client: security's calendar
    else No calendar code or not found
        Manager->>Manager: getDefaultInstance()
        Manager-->>Client: default calendar
    end
    
    Client->>Calendar: isHoliday(date)
    Calendar-->>Client: true/false
```

*Calendar Lookup Process for Securities*

To assign a calendar to a security:

1. Set the calendar code on the security object
2. When checking if a date is a trading day, the system will use that calendar's rules

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:404-412]()

### Default Calendar Configuration

The system supports setting a default calendar that is used when no specific calendar is assigned:

```java
TradeCalendarManager.setDefaultCalendarCode("nyse");
```

Initially, the default calendar code is set to "default".

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:375-385](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:89-89]()

## Internationalization

The calendar system supports multiple languages for holiday names through resource bundles.

### Holiday Name Localization

Each `HolidayName` enum constant is mapped to a localized string retrieved from resource bundles. The system includes translations for:

- English (default)
- German
- French
- Spanish
- Dutch
- Portuguese
- Czech

Example of how the same holiday appears in different languages:

| Holiday | English | German | French | Spanish |
|---------|---------|--------|--------|---------|
| CHRISTMAS | Christmas | Weihnachten | Noël | Navidad |
| GOOD_FRIDAY | Good Friday | Karfreitag | Vendredi saint | Viernes Santo |
| LABOUR_DAY | Labour day | Tag der Arbeit | Fête du travail | Día Internacional de los Trabajadores |

The system automatically selects the appropriate translation based on the user's locale settings.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java:73-87](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names.properties:1-129](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_de.properties:1-129](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_fr.properties:1-129]()

## Special Calendar Types

### TARGET2 Calendar

The TARGET2 (Trans-European Automated Real-time Gross Settlement Express Transfer System) calendar represents banking days in the Euro zone. It's used for settlement dates of financial transactions within the European Union.

Key holidays in the TARGET2 calendar:
- New Year's Day (January 1)
- Good Friday
- Easter Monday
- Labour Day (May 1)
- Christmas Day (December 25)
- Boxing Day (December 26)

### First-of-the-Month Calendar

This special calendar is designed to only consider the first day of each month as a trading day. It's a custom implementation that overrides the standard holiday calculation methods:

```java
@Override
public boolean isHoliday(LocalDate date) {
    return date.getDayOfMonth() != 1;
}
```

This calendar is useful for recurring monthly operations or for securities that only trade on the first of each month.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:329-337](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:339-360]()

## Extending the Calendar System

While the core system doesn't provide direct methods for adding new calendars at runtime, you can:

1. Add new calendar definitions to the `TradeCalendarManager` static initializer
2. Create custom calendars by subclassing `TradeCalendar` and implementing custom holiday rules

When adding new holidays to existing calendars, follow these patterns:

- For fixed date holidays: `fixed(HOLIDAY_NAME, Month.MONTH, dayOfMonth)`
- For Easter-relative holidays: `easter(HOLIDAY_NAME, daysFromEaster)`  
- For weekday-based holidays: `weekday(HOLIDAY_NAME, weekOfMonth, DayOfWeek.DAY, Month.MONTH)`

You can add validity periods with `.validFrom(year)`, `.validTo(year)`, or `.onlyIn(year)` for one-time events.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:143-152]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto03.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Acquisto03.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Buy02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Buy02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/CryptoKauf08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/CryptoKauf08.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/ExAnte02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf15.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf15.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug06.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug06.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug08.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug11.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug11.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug14.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug14.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug27.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug27.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug32.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug32.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Ueberweisungsdetails01.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Ueberweisungsdetails01.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf02.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf02.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf10.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf10.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf11.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Verkauf11.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale04.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale04.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale05.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Vorabpauschale05.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt)
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung08.txt](name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung08.txt)
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF](name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF)
- [name.abuchen.portfolio.ui.tests/pom.xml](name.abuchen.portfolio.ui.tests/pom.xml)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java](name.abuchen.portfolio/src/name/abuchen/portfolio/datatransfer/pdf/TradeRepublicPDFExtractor.java)

</details>



This page provides an overview of the testing framework and methodology used in Portfolio Performance. It covers the organization of test modules, testing approaches, and key tools used for ensuring the quality of the application.

## Testing Architecture

Portfolio Performance employs a multi-layered testing strategy with dedicated test modules for different components of the application.

```mermaid
flowchart TD
    A["Test Architecture"] --> B["Core Model Testing"]
    A --> C["UI Testing"]
    A --> D["PDF Extraction Testing"]
    
    B --> B1["name.abuchen.portfolio.tests"]
    B --> B2["name.abuchen.portfolio.junit"]
    
    C --> C1["name.abuchen.portfolio.ui.tests"]
    
    D --> D1["PDF Extractor Tests"]
    D --> D2["Sample PDF Documents"]
    
    B1 --> E["JUnit Tests"]
    C1 --> E
    
    E --> F["Assertions/Matchers"]
    F --> F1["Hamcrest Matchers"]
    F --> F2["Custom Matchers"]
    
    D2 --> G["Test Utility Classes"]
    G --> G1["MockProviders"]
    G --> G2["TestHelpers"]
```

Sources: 
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:1-57]()

## Test Modules

Portfolio Performance's tests are organized in dedicated modules:

| Module | Purpose | Dependencies |
|--------|---------|-------------|
| `name.abuchen.portfolio.junit` | Contains testing utilities and base test classes | JUnit, Hamcrest |
| `name.abuchen.portfolio.tests` | Tests for the core business logic and data model | Core module, JUnit module |
| `name.abuchen.portfolio.ui.tests` | Tests for the UI components | UI module, JUnit, Mockito |

The test modules are structured as Eclipse test plugins, which allows them to be integrated into the Eclipse-based build system.

Sources:
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:1-57]()

## Testing Tools and Libraries

Portfolio Performance uses several testing frameworks and libraries:

1. **JUnit**: The primary testing framework
2. **Hamcrest**: For enhanced test assertions and matchers
3. **Mockito**: For creating mock objects in tests
4. **JaCoCo**: For test coverage reporting
5. **PDFBox**: For testing PDF document processing

```mermaid
graph TD
    A["Testing Infrastructure"] --> B["Test Frameworks"]
    A --> C["Test Utilities"]
    A --> D["Coverage Tools"]
    
    B --> B1["JUnit"]
    B --> B2["Hamcrest Core/Library"]
    B --> B3["Mockito"]
    
    C --> C1["Custom Matchers"]
    C --> C2["Test Providers"]
    
    D --> D1["JaCoCo"]
    
    C2 --> E["TestCoinSearchProvider"]
```

Sources:
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:1-57]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java:1-34]()

## PDF Extraction Testing

A significant part of the testing effort is devoted to PDF document extraction, which is crucial for importing financial statements from various financial institutions.

### PDF Extractor Test Pattern

PDF extractor tests follow a consistent pattern:

```mermaid
sequenceDiagram
    participant Test as "PDFExtractorTest"
    participant Extractor as "PDFExtractor"
    participant PDFParser as "PDFParser"
    participant File as "TestCase PDF"
    participant Matcher as "ExtractorMatchers"
    
    Test->>File: loadTestCase()
    File-->>Test: PDF content as text
    Test->>Extractor: extract(PDFFile, errors)
    Extractor->>PDFParser: parse document
    PDFParser->>PDFParser: identify document type
    PDFParser->>PDFParser: extract transactions
    PDFParser-->>Extractor: extracted items
    Extractor-->>Test: results (transactions, securities)
    Test->>Matcher: assert results
    Matcher-->>Test: verification result
```

The above flow illustrates how PDF extractor tests work:
1. Load a test PDF file
2. Pass it to the appropriate extractor
3. Verify the extracted results using custom matchers

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:1-766]()

### PDF Test Data

The test data for PDF extraction includes:
- Sample bank statements
- Purchase confirmations
- Sale confirmations
- Dividend statements
- Interest statements
- Account statements

These samples cover various institutions and document formats, ensuring the robustness of the PDF extraction system.

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kauf16.txt:1-31]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Kontoauszug28.txt:1-35]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/Zinsabrechnung07.txt:1-20]()

### Custom Test Matchers

Portfolio Performance uses a comprehensive set of custom matchers to simplify test assertions. These are implemented in the `ExtractorMatchers` class and provide a fluent API for verifying extracted financial data.

Example matchers include:
- `hasIsin()`, `hasWkn()`, `hasTicker()` for security identification
- `hasAmount()`, `hasShares()`, `hasDate()` for transaction details
- `hasTaxes()`, `hasFees()` for cost components
- `hasGrossValue()` for value verification

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:1-33]()

## Test Implementation

### PDF Extractor Tests

Tests for the PDF extractors verify the correct extraction of various financial documents. The test classes typically follow this structure:

1. Initialize the extractor with a test client
2. Load a test PDF file
3. Extract data using the extractor
4. Verify that no errors occurred during extraction
5. Assert that the expected securities and transactions were correctly extracted

Each test method focuses on a specific document type or scenario, such as security purchases, sales, or dividend payments.

```mermaid
classDiagram
    class PDFExtractorTest {
        +extractor
        +testDocument1()
        +testDocument2()
        +testDocument3()
    }
    
    class AbstractPDFExtractor {
        +extract(PDFInputFile, List~Exception~)
        #addDocumentType()
    }
    
    class PDFInputFile {
        +loadTestCase(Class, String)
    }
    
    class ExtractorMatchers {
        +security()
        +purchase()
        +sale()
        +dividend()
        +hasIsin()
        +hasAmount()
    }
    
    PDFExtractorTest --> AbstractPDFExtractor: uses
    PDFExtractorTest --> PDFInputFile: loads test cases
    PDFExtractorTest --> ExtractorMatchers: verifies with
```

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:72-170]()
- [name.abuchen.portfolio.datatransfer.pdf.TradeRepublicPDFExtractor:26-56]()

### Test Utilities

Portfolio Performance includes various test utilities to simplify test implementation:

1. **Mock Providers**: Classes like `TestCoinSearchProvider` provide predefined mock implementations for use in tests.
2. **Test Helpers**: Utility classes that provide common test operations.
3. **Assertion Helpers**: Classes like `AssertImportActions` that provide specialized assertions for common verification patterns.

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/TestCoinSearchProvider.java:1-34]()
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:53-54]()

## Test Coverage

Test coverage is an important aspect of the testing strategy. The project uses JaCoCo for measuring and reporting test coverage. This is configured in the Maven build system through the `jacoco-maven-plugin`.

The JaCoCo configuration includes:
- Preparing the agent for coverage data collection
- Generating aggregate reports during the verification phase

Sources:
- [name.abuchen.portfolio.ui.tests/pom.xml:32-50]()

## UI Testing

The UI tests are implemented as Eclipse fragment tests that validate the user interface components. These tests use:

1. JUnit as the test framework
2. The Eclipse testing infrastructure
3. Mockito for mocking dependencies

The UI tests are built using the `eclipse-test-plugin` packaging type, which integrates with the Eclipse Tycho build system.

Sources:
- [name.abuchen.portfolio.ui.tests/META-INF/MANIFEST.MF:1-21]()
- [name.abuchen.portfolio.ui.tests/pom.xml:14-15]()

## Best Practices for Testing

Based on the code review, several testing best practices are apparent in the Portfolio Performance project:

1. **Comprehensive Test Data**: Maintaining a wide variety of test documents to cover different scenarios
2. **Readable Assertions**: Using fluent assertion APIs (via Hamcrest matchers) to make test assertions clear and maintainable
3. **Modular Test Structure**: Organizing tests by component and functionality
4. **Isolated Test Environment**: Creating isolated test environments with mock dependencies
5. **Consistent Testing Patterns**: Following consistent patterns across test classes

These practices contribute to a robust testing framework that ensures the quality and correctness of the Portfolio Performance application.

Sources:
- [name.abuchen.portfolio.tests/src/name/abuchen/portfolio/datatransfer/pdf/traderepublic/TradeRepublicPDFExtractorTest.java:72-766]()