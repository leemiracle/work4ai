<!-- source: DeepWiki mcp.deepwiki.com · repo ananthakumaran/paisa · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/init.go](cmd/init.go)
- [cmd/root.go](cmd/root.go)
- [cmd/serve.go](cmd/serve.go)
- [cmd/update.go](cmd/update.go)
- [docs/reference/config.md](docs/reference/config.md)
- [docs/reference/credit-cards.md](docs/reference/credit-cards.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/accounting/accounting.go](internal/accounting/accounting.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/schema.json](internal/config/schema.json)
- [internal/ledger/ledger.go](internal/ledger/ledger.go)
- [internal/ledger/ledger_test.go](internal/ledger/ledger_test.go)
- [internal/model/commodity/commodity.go](internal/model/commodity/commodity.go)
- [internal/model/model.go](internal/model/model.go)
- [internal/model/posting/posting.go](internal/model/posting/posting.go)
- [internal/model/price/price.go](internal/model/price/price.go)
- [internal/prediction/tf_idf.go](internal/prediction/tf_idf.go)
- [internal/query/posting.go](internal/query/posting.go)
- [internal/scraper/india/cii.go](internal/scraper/india/cii.go)
- [internal/scraper/metal/provider.go](internal/scraper/metal/provider.go)
- [internal/scraper/mutualfund/nav.go](internal/scraper/mutualfund/nav.go)
- [internal/scraper/mutualfund/portfolio.go](internal/scraper/mutualfund/portfolio.go)
- [internal/scraper/nps/nav.go](internal/scraper/nps/nav.go)
- [internal/scraper/nps/scheme.go](internal/scraper/nps/scheme.go)
- [internal/server/capital_gain.go](internal/server/capital_gain.go)
- [internal/server/harvest.go](internal/server/harvest.go)
- [internal/server/liabilities/balance.go](internal/server/liabilities/balance.go)
- [internal/server/liabilities/interest.go](internal/server/liabilities/interest.go)
- [internal/server/schedule_al.go](internal/server/schedule_al.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/taxation/tax.go](internal/taxation/tax.go)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/app.d.ts](src/app.d.ts)
- [src/app.scss](src/app.scss)
- [src/lib/components/CapitalGainCard.svelte](src/lib/components/CapitalGainCard.svelte)
- [src/lib/components/CapitalGainDetailCard.svelte](src/lib/components/CapitalGainDetailCard.svelte)
- [src/lib/components/Navbar.svelte](src/lib/components/Navbar.svelte)
- [src/lib/harvest.ts](src/lib/harvest.ts)
- [src/lib/utils.ts](src/lib/utils.ts)
- [src/routes/+layout.svelte](src/routes/+layout.svelte)
- [src/routes/+layout.ts](src/routes/+layout.ts)
- [src/store.ts](src/store.ts)
- [tests/fixture/inr-beancount/main.beancount](tests/fixture/inr-beancount/main.beancount)
- [tests/fixture/inr-hledger/main.ledger](tests/fixture/inr-hledger/main.ledger)
- [tests/fixture/inr/files.json](tests/fixture/inr/files.json)
- [tests/fixture/inr/income.json](tests/fixture/inr/income.json)
- [tests/fixture/inr/main.ledger](tests/fixture/inr/main.ledger)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used in Paisa. It provides a bridge between financial concepts and their technical implementation within the Go backend and Svelte frontend.

## Core Accounting Concepts

### Journal
The plain-text file (typically `.ledger`, `.hledger`, or `.beancount`) that serves as the single source of truth for all financial transactions.
*   **Implementation**: Paisa supports multiple CLI backends to parse these files. The `Ledger` interface defines the contract for validation and parsing [internal/ledger/ledger.go:36-40]().
*   **Data Flow**: The backend monitors the journal path defined in the configuration [internal/config/config.go:129](), parses it into `Posting` objects, and stores them in a local SQLite database [internal/model/model.go:61-65]().

### Posting
A single entry within a transaction that affects a specific account. A transaction must have at least two postings to remain balanced.
*   **Go Entity**: `posting.Posting` struct [internal/model/posting/posting.go]().
*   **Frontend Entity**: `Posting` interface [src/lib/utils.ts:33-51]().
*   **Key Fields**: `account`, `commodity`, `quantity`, and `amount` [src/lib/utils.ts:37-40]().

### Commodity
Any tradable asset, including currencies (USD, INR), stocks, mutual funds, or metals.
*   **Types**: Defined in the backend as `MutualFund`, `NPS`, `Stock`, `Metal`, or `Unknown` [internal/config/config.go:34-40]().
*   **Price Fetching**: Paisa uses "Scrapers" or "Providers" to fetch historical prices for commodities [internal/model/model.go:70-93]().

---

## Technical Jargon & Abbreviations

### CII (Cost Inflation Index)
A tool used to calculate the inflation-adjusted cost of assets, primarily for long-term capital gains tax calculations in India.
*   **Implementation**: Fetched via `SyncCII` [internal/model/model.go:105-115]() and stored in the `cii.CII` model [internal/model/model.go:32]().

### XIRR (Extended Internal Rate of Return)
A method used to calculate the returns on investments where there are multiple transactions happening at different points in time.
*   **Frontend Reference**: Included in the `Gain` and `AccountGain` interfaces [src/lib/utils.ts:136,143]().

### TF-IDF (Term Frequency-Inverse Document Frequency)
A numerical statistic used in Paisa's prediction engine to suggest account names during manual entry or import.
*   **Implementation**: Handled in `internal/prediction/tf_idf.go` and represented in the frontend by the `AccountTfIdf` interface [src/lib/utils.ts:160-166]().

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Transaction Flow
This diagram illustrates how a transaction described in "Natural Language" (the Journal file) is transformed into internal code structures.

```mermaid
graph TD
    subgraph "Natural Language Space (Journal File)"
        A["'2023-10-01 * Grocery Store'"]
        B["'Expenses:Groceries  50 USD'"]
        C["'Assets:Checking'"]
    end

    subgraph "Code Entity Space (Backend/Database)"
        D["ledger.LedgerCLI.Parse()"]
        E["posting.Posting (Struct)"]
        F["internal/model/posting.UpsertAll()"]
        G[("SQLite: postings table")]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
```
**Sources:** [internal/ledger/ledger.go:88-107](), [internal/model/model.go:61-65](), [internal/model/posting/posting.go]()

### Data Flow: Price Synchronization
Mapping the process of updating market values from external providers to the internal data model.

```mermaid
graph LR
    subgraph "External Providers"
        P1["Mutual Fund API"]
        P2["NPS Scraper"]
    end

    subgraph "Code Entity Space"
        S["internal/model.SyncCommodities()"]
        PR["scraper.PriceProvider"]
        M["price.Price (Model)"]
        DB[("SQLite: prices table")]
    end

    P1 --> PR
    P2 --> PR
    PR --> S
    S --> M
    M --> DB
```
**Sources:** [internal/model/model.go:70-93](), [internal/config/config.go:54-57](), [internal/model/price/price.go]()

---

## Glossary Table

| Term | Context | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **Balanced Posting** | Frontend | A pair of postings (from/to) representing a complete movement of funds. | [src/lib/utils.ts:109-112]() |
| **Harvesting** | Taxation | The practice of selling an asset that has an unrealized loss/gain to offset taxes. | [src/lib/utils.ts:293-303]() |
| **SWR** | Goals | Safe Withdrawal Rate; used in retirement planning. | [internal/config/config.go:85]() |
| **Strict Mode** | Configuration | If enabled, the ledger CLI performs additional pedantic checks. | [internal/ledger/ledger.go:68-70]() |
| **Portfolio Allocation** | Assets | The distribution of investments across different security types, industries, or ratings. | [src/lib/utils.ts:206-212]() |
| **Income Statement** | Cash Flow | A summary of income, expenses, and profits over a specific period. | [src/lib/utils.ts:53-64]() |

**Sources:** [src/lib/utils.ts:1-318](), [internal/config/config.go:1-186](), [internal/ledger/ledger.go:1-246]()