<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · extra page Transformers and Enrichments · fetched 2026-11-12 -->

# Transformers and Enrichments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Models/TransactionCurrency/ShowController.php](app/Api/V1/Controllers/Models/TransactionCurrency/ShowController.php)
- [app/Api/V1/Controllers/Models/TransactionCurrency/StoreController.php](app/Api/V1/Controllers/Models/TransactionCurrency/StoreController.php)
- [app/Api/V1/Controllers/Models/TransactionCurrency/UpdateController.php](app/Api/V1/Controllers/Models/TransactionCurrency/UpdateController.php)
- [app/Api/V1/Requests/Models/Rule/StoreRequest.php](app/Api/V1/Requests/Models/Rule/StoreRequest.php)
- [app/Api/V1/Requests/Models/Rule/UpdateRequest.php](app/Api/V1/Requests/Models/Rule/UpdateRequest.php)
- [app/Api/V1/Requests/Models/TransactionCurrency/StoreRequest.php](app/Api/V1/Requests/Models/TransactionCurrency/StoreRequest.php)
- [app/Api/V1/Requests/Models/TransactionCurrency/UpdateRequest.php](app/Api/V1/Requests/Models/TransactionCurrency/UpdateRequest.php)
- [app/Api/V1/Requests/Models/TransactionLink/StoreRequest.php](app/Api/V1/Requests/Models/TransactionLink/StoreRequest.php)
- [app/Api/V1/Requests/Models/TransactionLink/UpdateRequest.php](app/Api/V1/Requests/Models/TransactionLink/UpdateRequest.php)
- [app/Api/V1/Requests/System/UserUpdateRequest.php](app/Api/V1/Requests/System/UserUpdateRequest.php)
- [app/Support/Calendar/Calculator.php](app/Support/Calendar/Calculator.php)
- [app/Support/ExpandedForm.php](app/Support/ExpandedForm.php)
- [app/Support/Export/ExportDataGenerator.php](app/Support/Export/ExportDataGenerator.php)
- [app/Support/JsonApi/Enrichments/AccountEnrichment.php](app/Support/JsonApi/Enrichments/AccountEnrichment.php)
- [app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php](app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetEnrichment.php](app/Support/JsonApi/Enrichments/BudgetEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php](app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php)
- [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php](app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php)
- [app/Support/JsonApi/Enrichments/PiggyBankEventEnrichment.php](app/Support/JsonApi/Enrichments/PiggyBankEventEnrichment.php)
- [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php](app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php)
- [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php](app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php)
- [app/Support/JsonApi/Enrichments/WebhookEnrichment.php](app/Support/JsonApi/Enrichments/WebhookEnrichment.php)
- [app/Support/Navigation.php](app/Support/Navigation.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
- [app/Transformers/AttachmentTransformer.php](app/Transformers/AttachmentTransformer.php)
- [app/Transformers/AvailableBudgetTransformer.php](app/Transformers/AvailableBudgetTransformer.php)
- [app/Transformers/BillTransformer.php](app/Transformers/BillTransformer.php)
- [app/Transformers/BudgetLimitTransformer.php](app/Transformers/BudgetLimitTransformer.php)
- [app/Transformers/BudgetTransformer.php](app/Transformers/BudgetTransformer.php)
- [app/Transformers/CategoryTransformer.php](app/Transformers/CategoryTransformer.php)
- [app/Transformers/CurrencyTransformer.php](app/Transformers/CurrencyTransformer.php)
- [app/Transformers/LinkTypeTransformer.php](app/Transformers/LinkTypeTransformer.php)
- [app/Transformers/PiggyBankEventTransformer.php](app/Transformers/PiggyBankEventTransformer.php)
- [app/Transformers/PiggyBankTransformer.php](app/Transformers/PiggyBankTransformer.php)
- [app/Transformers/PreferenceTransformer.php](app/Transformers/PreferenceTransformer.php)
- [app/Transformers/RecurrenceTransformer.php](app/Transformers/RecurrenceTransformer.php)
- [app/Transformers/RuleGroupTransformer.php](app/Transformers/RuleGroupTransformer.php)
- [app/Transformers/RuleTransformer.php](app/Transformers/RuleTransformer.php)
- [app/Transformers/TagTransformer.php](app/Transformers/TagTransformer.php)
- [app/Transformers/TransactionLinkTransformer.php](app/Transformers/TransactionLinkTransformer.php)
- [app/Transformers/UserTransformer.php](app/Transformers/UserTransformer.php)

</details>



## Purpose and Scope

The Firefly III V1 REST API relies on a decoupled presentation and data hydration pipeline to translate internal Eloquent models into standardized JSON:API responses. This pipeline consists of two primary phases: **Fractal Transformers**, which structure individual model attributes into consistent schemas (including multi-currency and primary currency fields), and the **JSON:API Enrichment Pipeline**, which batch-hydrates related relations—such as notes, object groups, balances, and currency conversions—to prevent N+1 query performance degradation across collections.

---

## Fractal Transformers Architecture

Firefly III uses transformers extending an abstract base class (`AbstractTransformer`) to format domain models for external API consumers. Each transformer maps model attributes, embedded metadata, currency settings, and primary currency equivalents (`pc_` prefixed fields) into a clean array structure.

### Key Transformer Implementations

- **`AccountTransformer`**: Formats `Account` models, including asset, expense, revenue, and liability account details, calculating balance variations and native primary currency conversions [app/Transformers/AccountTransformer.php:37-142]().
- **`BillTransformer`**: Formats `Bill` models with frequency, skip rules, and metadata structures containing expected match dates and amount ranges [app/Transformers/BillTransformer.php:34-102]().
- **`RecurrenceTransformer`**: Transforms `Recurrence` (recurring transaction) templates, mapping repetitions, transaction definitions, and active triggers [app/Transformers/RecurrenceTransformer.php:33-66]().

```mermaid
graph TD
    APIController["API Controller"] -->|Fetches Model Collection| Repository["Eloquent Repository"]
    Repository -->|Raw Models| EnrichmentPipeline["JsonApi Enrichment Pipeline"]
    EnrichmentPipeline -->|Hydrated Models| FractalTransformer["Fractal Transformers\nAccountTransformer\nBillTransformer\nRecurrenceTransformer"]
    FractalTransformer -->|Structured Array| JSONResponse["JSON:API Response"]

    subgraph "Code Entity Space"
        APIController
        Repository
        EnrichmentPipeline
        FractalTransformer
        AccountTransformer[AccountTransformer.php]
        BillTransformer[BillTransformer.php]
        RecurrenceTransformer[RecurrenceTransformer.php]
    end
```
*Sources: [app/Transformers/AccountTransformer.php:37-142](), [app/Transformers/BillTransformer.php:34-102](), [app/Transformers/RecurrenceTransformer.php:33-66]()*

---

## The JSON:API Enrichment Pipeline

When querying collections through the API, models lack certain aggregated statistics, notes, object groups, and multi-currency values that do not exist as direct database columns on the primary table. Executing lazy loads for these properties inside a collection loop would result in severe performance penalties. 

The enrichment subsystem solves this by implementing `EnrichmentInterface`, which processes an entire `Collection` in a single pass using batch SQL queries, memory maps, and specialized calculators.

### Core Enrichment Workflow

```mermaid
graph TD
    InputCol["Collection<Model>"] -->|enrichCollection| CollectIDs["Extract Model IDs"]
    CollectIDs -->|Batch Queries| FetchRelations["Fetch Notes, Meta, Balances, ObjectGroups"]
    FetchRelations -->|Build Hash Maps| MapData["Map Data by Model ID"]
    MapData -->|Collection Map| AttachMeta["Attach Meta and Converted Amounts"]
    AttachMeta -->|Return Enriched Collection| OutputCol["Enriched Collection"]

    subgraph "Code Entity Space"
        EnrichmentInterface["EnrichmentInterface.php"]
        AccountEnrichment[AccountEnrichment.php]
        SubscriptionEnrichment[SubscriptionEnrichment.php]
        BudgetLimitEnrichment[BudgetLimitEnrichment.php]
    end
```
*Sources: [app/Support/JsonApi/Enrichments/AccountEnrichment.php:89-112](), [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:68-144](), [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:61-72]()*

---

## Specialized Enrichers

Various models utilize dedicated enrichers to inject domain-specific aggregates:

- **`AccountEnrichment`**: Collects account types, metadata, locations, opening balances, last activity timestamps, and current balances across currencies [app/Support/JsonApi/Enrichments/AccountEnrichment.php:93-111]().
- **`SubscriptionEnrichment`**: Enriching `Bill` models (subscriptions), this class calculates paid dates, pay dates, expected matches (`nem`), and converts minimum/maximum amounts into primary currency equivalents (`pc_amount_min`, `pc_amount_max`) [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:68-144]().
- **`BudgetLimitEnrichment`**: Collects budget limit bounds, retrieves expenses via `OperationsRepository`, and aggregates spent totals in both object and primary currencies [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:61-72]().
- **`PiggyBankEnrichment`**: Gathers piggy bank account allocations, current amounts, left-to-save metrics, and object groups [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php:65-75]().
- **`TransactionGroupEnrichment`**: Batch-loads journal notes, tags, attachment counts, location metadata, and date-parsed custom fields for transaction group sub-journals [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php:65-81]().
- **`AvailableBudgetEnrichment`**: Computes spent sums inside and outside budgets for flexible budget tracking periods using `OperationsRepositoryInterface` and `NoBudgetRepositoryInterface` [app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php:66-77]().

Sources: 
- `app/Support/JsonApi/Enrichments/AccountEnrichment.php` [app/Support/JsonApi/Enrichments/AccountEnrichment.php:54-122]()
- `app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php` [app/Support/JsonApi/Enrichments/SubscriptionEnrichment.php:46-144]()
- `app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php` [app/Support/JsonApi/Enrichments/BudgetLimitEnrichment.php:40-108]()
- `app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php` [app/Support/JsonApi/Enrichments/PiggyBankEnrichment.php:43-84]()
- `app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php` [app/Support/JsonApi/Enrichments/TransactionGroupEnrichment.php:46-95]()
- `app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php` [app/Support/JsonApi/Enrichments/AvailableBudgetEnrichment.php:41-87]()

---

