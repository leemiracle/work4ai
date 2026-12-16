<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 3 Core Data Model · fetched 2026-11-12 -->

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

