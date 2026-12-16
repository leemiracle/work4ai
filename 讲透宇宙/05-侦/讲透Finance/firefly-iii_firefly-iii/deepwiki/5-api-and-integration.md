<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 5 API and Integration · fetched 2026-11-12 -->

# API and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Api/V1/Controllers/Autocomplete/AccountController.php](app/Api/V1/Controllers/Autocomplete/AccountController.php)
- [app/Api/V1/Controllers/Autocomplete/BillController.php](app/Api/V1/Controllers/Autocomplete/BillController.php)
- [app/Api/V1/Controllers/Autocomplete/BudgetController.php](app/Api/V1/Controllers/Autocomplete/BudgetController.php)
- [app/Api/V1/Controllers/Autocomplete/CategoryController.php](app/Api/V1/Controllers/Autocomplete/CategoryController.php)
- [app/Api/V1/Controllers/Autocomplete/CurrencyController.php](app/Api/V1/Controllers/Autocomplete/CurrencyController.php)
- [app/Api/V1/Controllers/Autocomplete/ObjectGroupController.php](app/Api/V1/Controllers/Autocomplete/ObjectGroupController.php)
- [app/Api/V1/Controllers/Autocomplete/PiggyBankController.php](app/Api/V1/Controllers/Autocomplete/PiggyBankController.php)
- [app/Api/V1/Controllers/Autocomplete/RecurrenceController.php](app/Api/V1/Controllers/Autocomplete/RecurrenceController.php)
- [app/Api/V1/Controllers/Autocomplete/RuleController.php](app/Api/V1/Controllers/Autocomplete/RuleController.php)
- [app/Api/V1/Controllers/Autocomplete/RuleGroupController.php](app/Api/V1/Controllers/Autocomplete/RuleGroupController.php)
- [app/Api/V1/Controllers/Autocomplete/TagController.php](app/Api/V1/Controllers/Autocomplete/TagController.php)
- [app/Api/V1/Controllers/Autocomplete/TransactionController.php](app/Api/V1/Controllers/Autocomplete/TransactionController.php)
- [app/Api/V1/Controllers/Autocomplete/TransactionTypeController.php](app/Api/V1/Controllers/Autocomplete/TransactionTypeController.php)
- [app/Api/V1/Controllers/Controller.php](app/Api/V1/Controllers/Controller.php)
- [app/Support/ExpandedForm.php](app/Support/ExpandedForm.php)
- [app/Support/JsonApi/Enrichments/AccountEnrichment.php](app/Support/JsonApi/Enrichments/AccountEnrichment.php)
- [app/Support/JsonApi/Enrichments/BudgetEnrichment.php](app/Support/JsonApi/Enrichments/BudgetEnrichment.php)
- [app/Support/Navigation.php](app/Support/Navigation.php)
- [app/Support/Request/ConvertsDataTypes.php](app/Support/Request/ConvertsDataTypes.php)
- [app/Transformers/AccountTransformer.php](app/Transformers/AccountTransformer.php)
- [app/Transformers/AttachmentTransformer.php](app/Transformers/AttachmentTransformer.php)
- [app/Transformers/AvailableBudgetTransformer.php](app/Transformers/AvailableBudgetTransformer.php)
- [app/Transformers/BillTransformer.php](app/Transformers/BillTransformer.php)
- [app/Transformers/BudgetLimitTransformer.php](app/Transformers/BudgetLimitTransformer.php)
- [app/Transformers/BudgetTransformer.php](app/Transformers/BudgetTransformer.php)
- [app/Transformers/CategoryTransformer.php](app/Transformers/CategoryTransformer.php)
- [app/Transformers/PiggyBankEventTransformer.php](app/Transformers/PiggyBankEventTransformer.php)
- [app/Transformers/PiggyBankTransformer.php](app/Transformers/PiggyBankTransformer.php)
- [app/Transformers/RecurrenceTransformer.php](app/Transformers/RecurrenceTransformer.php)
- [app/Transformers/TagTransformer.php](app/Transformers/TagTransformer.php)
- [app/Transformers/UserTransformer.php](app/Transformers/UserTransformer.php)

</details>



This page provides an overview of Firefly III's REST API (V1) and its integration capabilities. The API enables programmatic interaction with financial data through structured controllers, request validation, Fractal-based transformers, and data enrichment pipelines.

For deep technical details, see the child pages:
- [REST API Endpoints](#5.1) (including [Transformers and Enrichments](#5.1.1))
- [API Authentication and OAuth](#5.2)
- [Data Export and Import](#5.3)

---

## API Architecture and Base Controller

The V1 REST API is built on top of Laravel and relies on a common base controller class (`FireflyIII\Api\V1\Controllers\Controller`) which extends Laravel's base controller [app/Api/V1/Controllers/Controller.php:43-59](). The base controller handles global middleware, checks incoming `Accept` headers (supporting `application/json` and `application/vnd.api+json`), manages language and locale settings, and sets up League Fractal managers configured with a `JsonApiSerializer` [app/Api/V1/Controllers/Controller.php:83-175]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer/Integrator"]
        Action["'Fetch Accounts API List'"]
    end

    subgraph "Code Entity Space"
        Route["routes/api.php"]
        BaseCtrl["FireflyIII\Api\V1\Controllers\Controller"]
        Manager["League\Fractal\Manager"]
        Serializer["League\Fractal\Serializer\JsonApiSerializer"]
        Transformer["FireflyIII\Transformers\AccountTransformer"]
    end

    User -- "HTTP GET /api/v1/accounts" --> Route
    Route --> BaseCtrl
    BaseCtrl -- "getManager()" --> Manager
    Manager -- "setSerializer()" --> Serializer
    BaseCtrl -- "jsonApiList()" --> Transformer
    Transformer -- "JSON API Response" --> User
```
Sources: [app/Api/V1/Controllers/Controller.php:59-175]()

---

## Request Validation and Data Conversion

API endpoints validate incoming payloads and query parameters using specialized request validation classes. These requests leverage traits such as `ConvertsDataTypes` to sanitize string inputs, strip control characters, clean IBANs, and parse sort/filter parameters [app/Support/Request/ConvertsDataTypes.php:40-44](). 

Parameters like pagination boundaries (`page`), date ranges (`start`, `end`), and filtering parameters are automatically cast and bound before reaching the underlying repository methods.

Sources: [app/Support/Request/ConvertsDataTypes.php:40-212]()

---

## Transformers and Enrichments

All API responses are formatted using Fractal-based transformers that map Eloquent models to standardized JSON API structures. 

- **AccountTransformer & AccountEnrichment:** Transforms account records, embedding balance metrics, currency configurations, and opening balances [app/Transformers/AccountTransformer.php:37-142](), while `AccountEnrichment` batch-hydrates locations, notes, and object groups [app/Support/JsonApi/Enrichments/AccountEnrichment.php:50-112]().
- **Domain Transformers:** Specialized transformers exist for other entities such as bills (`BillTransformer`), budgets (`BudgetTransformer`), categories (`CategoryTransformer`), piggy banks (`PiggyBankTransformer`), and recurring transactions (`RecurrenceTransformer`) [app/Transformers/BillTransformer.php:34-102](), [app/Transformers/BudgetTransformer.php:37-112](), [app/Transformers/CategoryTransformer.php:35-76](), [app/Transformers/PiggyBankTransformer.php:34-100](), [app/Transformers/RecurrenceTransformer.php:33-65]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Query["'Batch Hydrate & Transform Account'"]
    end

    subgraph "Code Entity Space"
        Enricher["FireflyIII\Support\JsonApi\Enrichments\AccountEnrichment"]
        Transformer["FireflyIII\Transformers\AccountTransformer"]
        Model["FireflyIII\Models\Account"]
    end

    Query --> Enricher
    Enricher -- "enrich()" --> Model
    Model --> Transformer
    Transformer -- "Transformed Array" --> Query
```
Sources: [app/Support/JsonApi/Enrichments/AccountEnrichment.php:50-112](), [app/Transformers/AccountTransformer.php:37-142]()

For a comprehensive list of endpoints, request validation rules, and transformer definitions, see [REST API Endpoints](#5.1).

---

## API Authentication and OAuth

Firefly III secures its API endpoints using **Laravel Passport**, supporting OAuth2 authorization code grants, personal access tokens (PATs), and CLI tokens. For detailed setup guides, token management controllers, and remote user authentication strategies, see [API Authentication and OAuth](#5.2).

Sources: [app/Api/V1/Controllers/Controller.php:83-104]()

---

## Data Export and Import

Bulk data operations, format generators (such as CSV/JSON export handlers), and data purge endpoints are managed via specialized export services. For complete details on supported formats, `ExportDataGenerator`, and batch actions, see [Data Export and Import](#5.3).

Sources: [app/Api/V1/Controllers/Controller.php:138-175]()

---

