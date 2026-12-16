<!-- source: DeepWiki mcp.deepwiki.com · repo maybe-finance/maybe · page 7 External Services and Integrations · fetched 2026-11-12 -->

# External Services and Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/controllers/concerns/auto_sync.rb](app/controllers/concerns/auto_sync.rb)
- [app/controllers/plaid_items_controller.rb](app/controllers/plaid_items_controller.rb)
- [app/controllers/webhooks_controller.rb](app/controllers/webhooks_controller.rb)
- [app/javascript/controllers/plaid_controller.js](app/javascript/controllers/plaid_controller.js)
- [app/models/family/plaid_connectable.rb](app/models/family/plaid_connectable.rb)
- [app/models/plaid_item/webhook_processor.rb](app/models/plaid_item/webhook_processor.rb)
- [app/models/provider/plaid.rb](app/models/provider/plaid.rb)
- [app/models/provider/plaid_sandbox.rb](app/models/provider/plaid_sandbox.rb)
- [app/models/provider/security_concept.rb](app/models/provider/security_concept.rb)
- [app/models/provider/synth.rb](app/models/provider/synth.rb)
- [app/models/security.rb](app/models/security.rb)
- [app/models/security/provided.rb](app/models/security/provided.rb)
- [app/models/security/synth_combobox_option.rb](app/models/security/synth_combobox_option.rb)
- [app/views/plaid_items/_plaid_item.html.erb](app/views/plaid_items/_plaid_item.html.erb)
- [app/views/securities/_combobox_security.turbo_stream.erb](app/views/securities/_combobox_security.turbo_stream.erb)
- [db/migrate/20250518181619_add_auto_sync_preference_to_family.rb](db/migrate/20250518181619_add_auto_sync_preference_to_family.rb)
- [test/controllers/concerns/auto_sync_test.rb](test/controllers/concerns/auto_sync_test.rb)
- [test/controllers/plaid_items_controller_test.rb](test/controllers/plaid_items_controller_test.rb)
- [test/test_helper.rb](test/test_helper.rb)

</details>



This document covers the external service integrations and provider architecture in the Maybe Finance application. It details how the application connects to third-party services for financial data, including bank account connectivity through Plaid, security pricing data through Synth Finance, and payment processing through Stripe.

For information about the synchronization mechanisms that coordinate data from these external services, see [Synchronization System](#3.2). For details about how external data is processed and stored, see [Financial Data Management](#6).

## Provider Architecture Overview

The application uses a provider abstraction layer to integrate with multiple external services. Each provider implements specific concepts (securities, exchange rates, payments) through a standardized interface.

### Provider System Structure

```mermaid
graph TB
    subgraph "Provider Registry"
        REGISTRY[Provider::Registry]
        CONCEPT_REGISTRY[ConceptRegistry]
    end
    
    subgraph "Provider Concepts"
        SECURITY_CONCEPT[SecurityConcept]
        EXCHANGE_CONCEPT[ExchangeRateConcept] 
        PAYMENT_CONCEPT[PaymentConcept]
    end
    
    subgraph "Provider Implementations"
        PLAID[Provider::Plaid]
        PLAID_SANDBOX[Provider::PlaidSandbox]
        SYNTH[Provider::Synth]
        STRIPE[Provider::Stripe]
    end
    
    subgraph "Domain Models"
        SECURITY[Security]
        PLAID_ITEM[PlaidItem]
        EXCHANGE_RATE[ExchangeRate]
    end
    
    REGISTRY --> CONCEPT_REGISTRY
    CONCEPT_REGISTRY --> SECURITY_CONCEPT
    CONCEPT_REGISTRY --> EXCHANGE_CONCEPT
    CONCEPT_REGISTRY --> PAYMENT_CONCEPT
    
    SYNTH --> SECURITY_CONCEPT
    SYNTH --> EXCHANGE_CONCEPT
    PLAID --> PAYMENT_CONCEPT
    PLAID_SANDBOX --> PAYMENT_CONCEPT
    STRIPE --> PAYMENT_CONCEPT
    
    SECURITY --> SECURITY_CONCEPT
    PLAID_ITEM --> PLAID
    EXCHANGE_RATE --> EXCHANGE_CONCEPT
```

Sources: [app/models/provider/synth.rb:1-10](), [app/models/provider/security_concept.rb:1-24](), [app/models/security/provided.rb:7-10]()

### Provider Concepts

The provider system uses concept modules to define standard interfaces that providers must implement:

| Concept | Purpose | Key Methods |
|---------|---------|-------------|
| `SecurityConcept` | Security data and pricing | `search_securities`, `fetch_security_info`, `fetch_security_price` |
| `ExchangeRateConcept` | Currency exchange rates | `fetch_exchange_rate`, `fetch_exchange_rates` |
| `PaymentConcept` | Payment processing | Stripe integration methods |

Sources: [app/models/provider/security_concept.rb:8-22](), [app/models/provider/synth.rb:2]()

## Plaid Integration

Plaid provides bank account connectivity, enabling users to link their financial institutions and automatically import transaction data.

### Plaid Provider Architecture

```mermaid
graph TB
    subgraph "Plaid Infrastructure"
        PLAID_API[Plaid API]
        PLAID_WEBHOOKS[Plaid Webhooks]
    end
    
    subgraph "Provider Layer"
        PLAID_PROVIDER[Provider::Plaid]
        PLAID_SANDBOX[Provider::PlaidSandbox]
        PROVIDER_REGISTRY[Provider::Registry]
    end
    
    subgraph "Application Layer"
        FAMILY[Family]
        PLAID_ITEM[PlaidItem]
        WEBHOOK_PROCESSOR[PlaidItem::WebhookProcessor]
        PLAID_CONTROLLER[PlaidItemsController]
    end
    
    subgraph "Frontend"
        PLAID_JS[plaid_controller.js]
        LINK_UI[Plaid Link UI]
    end
    
    subgraph "Background Processing"
        SYNC_JOBS[Sync Jobs]
        WEBHOOK_JOBS[Webhook Jobs]
    end
    
    PLAID_API --> PLAID_PROVIDER
    PLAID_API --> PLAID_SANDBOX
    PROVIDER_REGISTRY --> PLAID_PROVIDER
    
    FAMILY --> PLAID_ITEM
    PLAID_ITEM --> PLAID_PROVIDER
    PLAID_CONTROLLER --> PLAID_ITEM
    
    PLAID_JS --> LINK_UI
    LINK_UI --> PLAID_API
    PLAID_CONTROLLER --> PLAID_JS
    
    PLAID_WEBHOOKS --> WEBHOOK_PROCESSOR
    WEBHOOK_PROCESSOR --> PLAID_ITEM
    WEBHOOK_PROCESSOR --> SYNC_JOBS
    
    PLAID_ITEM --> SYNC_JOBS
```

Sources: [app/models/provider/plaid.rb:1-212](), [app/models/family/plaid_connectable.rb:1-48](), [app/models/plaid_item/webhook_processor.rb:1-56]()

### Plaid Connection Flow

The Plaid integration supports both US and EU regions with different product configurations:

1. **Link Token Generation**: Creates secure tokens for Plaid Link UI
2. **Public Token Exchange**: Converts public tokens to access tokens
3. **Account Discovery**: Retrieves linked accounts and metadata
4. **Data Synchronization**: Pulls transactions, investments, and liabilities
5. **Webhook Processing**: Handles real-time updates from Plaid

```mermaid
sequenceDiagram
    participant U as User
    participant C as PlaidItemsController
    participant F as Family
    participant P as Provider::Plaid
    participant API as Plaid API
    participant W as WebhookProcessor
    
    U->>C: Request new connection
    C->>F: get_link_token()
    F->>P: get_link_token()
    P->>API: LinkTokenCreateRequest
    API-->>P: link_token
    P-->>F: link_token
    F-->>C: link_token
    C-->>U: Plaid Link UI
    
    U->>API: Complete Link flow
    API->>U: public_token
    U->>C: Submit public_token
    C->>F: create_plaid_item!()
    F->>P: exchange_public_token()
    P->>API: ItemPublicTokenExchangeRequest
    API-->>P: access_token + item_id
    P-->>F: access_token + item_id
    F->>F: Create PlaidItem
    F->>F: sync_later()
    
    API->>W: Webhook notification
    W->>W: process()
    W->>F: sync_later()
```

Sources: [app/controllers/plaid_items_controller.rb:1-75](), [app/models/family/plaid_connectable.rb:17-30](), [app/javascript/controllers/plaid_controller.js:1-80]()

### Plaid Product Support

The application supports different Plaid products based on account types:

| Account Type | Primary Product | Additional Products |
|--------------|----------------|-------------------|
| `Depository` | `transactions` | `investments`, `liabilities` |
| `Investment` | `investments` | `transactions`, `liabilities` |
| `CreditCard`, `Loan` | `liabilities` | `transactions`, `investments` |

Sources: [app/models/provider/plaid.rb:182-199]()

### Webhook Processing

Plaid webhooks provide real-time notifications for account updates:

```mermaid
graph LR
    subgraph "Webhook Types"
        TRANSACTIONS["TRANSACTIONS:SYNC_UPDATES_AVAILABLE"]
        INVESTMENTS["INVESTMENTS_TRANSACTIONS:DEFAULT_UPDATE"]
        HOLDINGS["HOLDINGS:DEFAULT_UPDATE"]
        ITEM_ERROR["ITEM:ERROR"]
    end
    
    subgraph "Processing"
        WEBHOOK_CONTROLLER[WebhooksController]
        PROCESSOR[PlaidItem::WebhookProcessor]
        VALIDATION[JWT Validation]
    end
    
    subgraph "Actions"
        SYNC_LATER[sync_later()]
        UPDATE_STATUS[Update PlaidItem status]
        ERROR_HANDLING[Error handling]
    end
    
    TRANSACTIONS --> PROCESSOR
    INVESTMENTS --> PROCESSOR
    HOLDINGS --> PROCESSOR
    ITEM_ERROR --> PROCESSOR
    
    WEBHOOK_CONTROLLER --> VALIDATION
    VALIDATION --> PROCESSOR
    
    PROCESSOR --> SYNC_LATER
    PROCESSOR --> UPDATE_STATUS
    PROCESSOR --> ERROR_HANDLING
```

Sources: [app/controllers/webhooks_controller.rb:5-19](), [app/models/plaid_item/webhook_processor.rb:18-31]()

## Synth Finance Integration

Synth Finance provides security pricing data and exchange rates for investment tracking and multi-currency support.

### Synth Provider Implementation

```mermaid
graph TB
    subgraph "Synth API"
        SEARCH_API["/tickers/search"]
        INFO_API["/tickers/{symbol}"]
        PRICE_API["/tickers/{symbol}/open-close"]
        RATES_API["/rates/historical"]
        USER_API["/user"]
    end
    
    subgraph "Provider::Synth"
        SEARCH_METHOD[search_securities()]
        INFO_METHOD[fetch_security_info()]
        PRICE_METHOD[fetch_security_prices()]
        RATE_METHOD[fetch_exchange_rates()]
        HEALTH_METHOD[healthy()]
    end
    
    subgraph "Domain Integration"
        SECURITY_PROVIDED[Security::Provided]
        PRICE_IMPORTER[Security::Price::Importer]
        EXCHANGE_RATE[ExchangeRate]
    end
    
    subgraph "UI Components"
        COMBOBOX[Security Combobox]
        PRICE_DISPLAY[Price Display]
    end
    
    SEARCH_API --> SEARCH_METHOD
    INFO_API --> INFO_METHOD
    PRICE_API --> PRICE_METHOD
    RATES_API --> RATE_METHOD
    USER_API --> HEALTH_METHOD
    
    SEARCH_METHOD --> SECURITY_PROVIDED
    INFO_METHOD --> SECURITY_PROVIDED
    PRICE_METHOD --> PRICE_IMPORTER
    RATE_METHOD --> EXCHANGE_RATE
    
    SECURITY_PROVIDED --> COMBOBOX
    PRICE_IMPORTER --> PRICE_DISPLAY
```

Sources: [app/models/provider/synth.rb:91-186](), [app/models/security/provided.rb:12-36]()

### Security Data Flow

The security data integration provides search, metadata, and pricing:

1. **Security Search**: Real-time search for securities by symbol
2. **Metadata Import**: Company names, logos, and descriptions
3. **Price Import**: Historical and current pricing data
4. **Caching**: Local storage of frequently accessed data

```mermaid
sequenceDiagram
    participant UI as Security Combobox
    participant S as Security
    participant P as Provider::Synth
    participant API as Synth API
    participant DB as Database
    
    UI->>S: search_provider("AAPL")
    S->>P: search_securities("AAPL")
    P->>API: GET /tickers/search
    API-->>P: Search results
    P-->>S: Security objects
    S-->>UI: Combobox options
    
    UI->>S: Select security
    S->>S: find_or_fetch_price()
    S->>DB: Check cached price
    alt Price not cached
        S->>P: fetch_security_price()
        P->>API: GET /tickers/AAPL/open-close
        API-->>P: Price data
        P-->>S: Price object
        S->>DB: Cache price
    end
    S-->>UI: Display price
```

Sources: [app/models/security/provided.rb:39-62](), [app/models/provider/synth.rb:136-144]()

### Synth API Features

| Feature | Method | API Endpoint | Purpose |
|---------|--------|--------------|---------|
| Security Search | `search_securities` | `/tickers/search` | Find securities by symbol/name |
| Security Info | `fetch_security_info` | `/tickers/{symbol}` | Get company metadata |
| Price Data | `fetch_security_prices` | `/tickers/{symbol}/open-close` | Historical pricing |
| Exchange Rates | `fetch_exchange_rates` | `/rates/historical-range` | Currency conversion |
| Usage Monitoring | `usage` | `/user` | API quota tracking |

Sources: [app/models/provider/synth.rb:20-37](), [app/models/provider/synth.rb:91-186]()

## Configuration and Environment

### Provider Registry Configuration

The provider registry manages provider instances and concept mappings:

```mermaid
graph TB
    subgraph "Configuration"
        ENV_VARS[Environment Variables]
        RAILS_CONFIG[Rails Configuration]
        PROVIDER_CONFIG[Provider Config]
    end
    
    subgraph "Registry"
        REGISTRY[Provider::Registry]
        CONCEPT_MAP[Concept Mapping]
        PROVIDER_CACHE[Provider Cache]
    end
    
    subgraph "Providers"
        PLAID_US[Plaid US]
        PLAID_EU[Plaid EU]
        SYNTH[Synth Finance]
        STRIPE[Stripe]
    end
    
    ENV_VARS --> RAILS_CONFIG
    RAILS_CONFIG --> PROVIDER_CONFIG
    PROVIDER_CONFIG --> REGISTRY
    
    REGISTRY --> CONCEPT_MAP
    REGISTRY --> PROVIDER_CACHE
    
    CONCEPT_MAP --> PLAID_US
    CONCEPT_MAP --> PLAID_EU
    CONCEPT_MAP --> SYNTH
    CONCEPT_MAP --> STRIPE
```

Sources: [app/models/security/provided.rb:7-10](), [app/models/family/plaid_connectable.rb:45-47]()

### Environment Variables

Key environment variables for external service configuration:

| Service | Variables | Purpose |
|---------|-----------|---------|
| Plaid | `PLAID_CLIENT_ID`, `PLAID_SECRET`, `PLAID_ENV` | API authentication and environment |
| Synth | `SYNTH_API_KEY`, `SYNTH_URL` | API access and endpoint |
| Stripe | `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` | Payment processing |
| Webhooks | `DEV_WEBHOOKS_URL` | Development webhook endpoints |

Sources: [test/test_helper.rb:12-15](), [app/models/provider/synth.rb:191-192](), [app/controllers/plaid_items_controller.rb:64-74]()

### Error Handling and Monitoring

All providers implement comprehensive error handling with Sentry integration:

- **Provider-specific errors**: Each provider defines custom error classes
- **Rate limiting**: Automatic retry with exponential backoff
- **Webhook validation**: JWT signature verification for security
- **Missing data handling**: Graceful degradation when services are unavailable

Sources: [app/models/provider/synth.rb:5-7](), [app/models/provider/synth.rb:74-90](), [app/controllers/webhooks_controller.rb:16-18]()

---

