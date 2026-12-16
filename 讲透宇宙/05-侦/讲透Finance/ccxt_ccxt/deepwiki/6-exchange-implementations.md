<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 6 Exchange Implementations · fetched 2026-11-12 -->

# Exchange Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/php/cli.php](examples/php/cli.php)
- [ts/src/binance.ts](ts/src/binance.ts)
- [ts/src/bybit.ts](ts/src/bybit.ts)
- [ts/src/gate.ts](ts/src/gate.ts)
- [ts/src/hyperliquid.ts](ts/src/hyperliquid.ts)
- [ts/src/okx.ts](ts/src/okx.ts)
- [ts/src/pro/apex.ts](ts/src/pro/apex.ts)
- [ts/src/pro/binance.ts](ts/src/pro/binance.ts)
- [ts/src/pro/bingx.ts](ts/src/pro/bingx.ts)
- [ts/src/pro/bitmex.ts](ts/src/pro/bitmex.ts)
- [ts/src/pro/bybit.ts](ts/src/pro/bybit.ts)
- [ts/src/pro/cryptocom.ts](ts/src/pro/cryptocom.ts)
- [ts/src/pro/gate.ts](ts/src/pro/gate.ts)
- [ts/src/pro/hyperliquid.ts](ts/src/pro/hyperliquid.ts)
- [ts/src/pro/okx.ts](ts/src/pro/okx.ts)
- [ts/src/pro/p2b.ts](ts/src/pro/p2b.ts)
- [ts/src/pro/test/base/test.singleFlightWiring.ts](ts/src/pro/test/base/test.singleFlightWiring.ts)
- [ts/src/pro/toobit.ts](ts/src/pro/toobit.ts)
- [ts/src/test/static/currencies/binance.json](ts/src/test/static/currencies/binance.json)
- [ts/src/test/static/currencies/bybit.json](ts/src/test/static/currencies/bybit.json)
- [ts/src/test/static/currencies/gate.json](ts/src/test/static/currencies/gate.json)
- [ts/src/test/static/currencies/hyperliquid.json](ts/src/test/static/currencies/hyperliquid.json)
- [ts/src/test/static/currencies/okx.json](ts/src/test/static/currencies/okx.json)
- [ts/src/test/static/markets/binance.json](ts/src/test/static/markets/binance.json)
- [ts/src/test/static/markets/bybit.json](ts/src/test/static/markets/bybit.json)
- [ts/src/test/static/markets/gate.json](ts/src/test/static/markets/gate.json)
- [ts/src/test/static/markets/hyperliquid.json](ts/src/test/static/markets/hyperliquid.json)
- [ts/src/test/static/markets/okx.json](ts/src/test/static/markets/okx.json)
- [ts/src/test/static/request/binance.json](ts/src/test/static/request/binance.json)
- [ts/src/test/static/request/bybit.json](ts/src/test/static/request/bybit.json)
- [ts/src/test/static/request/gate.json](ts/src/test/static/request/gate.json)
- [ts/src/test/static/request/hyperliquid.json](ts/src/test/static/request/hyperliquid.json)
- [ts/src/test/static/request/okx.json](ts/src/test/static/request/okx.json)
- [ts/src/test/static/response/binance.json](ts/src/test/static/response/binance.json)
- [ts/src/test/static/response/bybit.json](ts/src/test/static/response/bybit.json)
- [ts/src/test/static/response/gate.json](ts/src/test/static/response/gate.json)
- [ts/src/test/static/response/hyperliquid.json](ts/src/test/static/response/hyperliquid.json)
- [ts/src/test/static/response/okx.json](ts/src/test/static/response/okx.json)
- [ts/src/test/static/ws/bingx.json](ts/src/test/static/ws/bingx.json)
- [ts/src/test/static/ws/okx.json](ts/src/test/static/ws/okx.json)

</details>



This page documents how individual cryptocurrency exchanges are implemented in CCXT. It covers the architectural patterns, configuration structures, and implementation conventions used across all 100+ exchange integrations. For details on the base Exchange class architecture, see [Exchange Base Class](#5).

## Purpose and Scope

This document explains:
- How exchange classes extend the base Exchange class.
- The `describe()` method pattern and its configuration structure.
- API endpoint definitions and implicit method generation.
- Implementation conventions for unified API methods.
- Exchange-specific error mapping and rate limiting.
- Multi-market support (spot, margin, swap, future, option).

For details on which features are supported by each exchange, see [Exchange Features Matrix](#6.1). For a guide on implementing support for new exchanges, see [Adding New Exchanges](#6.2).

## Exchange Class Structure

Each exchange implementation is a TypeScript class that extends an abstract base (generated via the build system) and defines its configuration, API endpoints, and method implementations.

Title: Exchange Class Hierarchy
```mermaid
graph TB
    BaseExchange["Exchange Base Class<br/>(ts/src/base/Exchange.ts)"]
    AbstractBinance["abstract/binance.ts<br/>Generated API Methods"]
    Binance["binance.ts<br/>Implementation"]
    AbstractBybit["abstract/bybit.ts<br/>Generated API Methods"]
    Bybit["bybit.ts<br/>Implementation"]
    AbstractHyperliquid["abstract/hyperliquid.ts<br/>Generated API Methods"]
    Hyperliquid["hyperliquid.ts<br/>Implementation"]
    
    User["User Code"]
    UnifiedMethod["Unified Method Call<br/>exchange.fetchBalance()"]
    CustomMethod["Custom Method Call<br/>exchange.publicGetTicker()"]
    
    BaseExchange --> AbstractBinance
    AbstractBinance --> Binance
    BaseExchange --> AbstractBybit
    AbstractBybit --> Bybit
    BaseExchange --> AbstractHyperliquid
    AbstractHyperliquid --> Hyperliquid
    
    User --> UnifiedMethod
    User --> CustomMethod
    UnifiedMethod --> Binance
    CustomMethod --> AbstractBinance
    
    style BaseExchange stroke-dasharray: 5 5
```
Sources: [ts/src/binance.ts:6-20](), [ts/src/bybit.ts:5-18](), [ts/src/hyperliquid.ts:5-18]()

### Basic Structure
Each exchange implementation file follows a standard pattern where it overrides the `describe()` method to provide metadata and then implements unified API methods.

```typescript
// ts/src/binance.ts
import Exchange from './abstract/binance.js';

export default class binance extends Exchange {
    override describe (): any {
        return this.deepExtend (super.describe (), {
            'id': 'binance',
            'name': 'Binance',
            // ... configuration
        });
    }
    // Unified API implementations
    async fetchMarkets (params = {}) { ... }
}
```
Sources: [ts/src/binance.ts:20-23](), [ts/src/bybit.ts:18-21]()

## The describe() Method

The `describe()` method returns a configuration object that defines the exchange's identity, capabilities (`has`), API structure, and operational parameters.

Title: describe() Configuration Structure
```mermaid
graph TB
    describe["describe() Method"]
    
    subgraph "Exchange Identity"
        id["id: 'binance'"]
        name["name: 'Binance'"]
        certified["certified: true"]
        rateLimit["rateLimit: 50"]
    end
    
    subgraph "Capability Flags"
        has["has Object"]
        spot["spot: true"]
        swap["swap: true"]
        fetchBalance["fetchBalance: true"]
    end
    
    subgraph "API Structure"
        api["api Object"]
        public["public: { post: { info: ... } }"]
        private["private: { post: { exchange: ... } }"]
    end
    
    subgraph "URLs & Endpoints"
        urls["urls Object"]
        apiUrls["api: { public: '...' }"]
        doc["doc: '...'"]
    end
    
    describe --> id
    describe --> name
    describe --> certified
    describe --> rateLimit
    describe --> has
    describe --> api
    describe --> urls
    
    has --> spot
    has --> swap
    has --> fetchBalance
    
    api --> public
    api --> private
    
    urls --> apiUrls
    urls --> doc
```
Sources: [ts/src/binance.ts:21-175](), [ts/src/bybit.ts:19-144](), [ts/src/hyperliquid.ts:19-124]()

### Capability Flags (has Object)
The `has` object is a dictionary of boolean flags or strings (e.g., `'emulated'`) that tells the CCXT engine which features are available for a specific exchange implementation.

- `true`: The method is implemented and supported.
- `false`: The method is explicitly not supported by the exchange.
- `'emulated'`: The method is implemented by combining other API calls (e.g., `fetchTicker` emulated via `fetchTickers`).

Sources: [ts/src/binance.ts:30-144](), [ts/src/bybit.ts:30-144](), [ts/src/hyperliquid.ts:29-124]()

## API Endpoint Definitions

The `api` property defines all HTTP endpoints. CCXT's transpiler uses these definitions to generate implicit methods in the `abstract/` classes.

Title: API Definition to Implicit Methods
```mermaid
graph TB
    apiDefinition["api Object in describe()"]
    
    subgraph "API Structure (Hyperliquid Example)"
        public["public: { post: { info: 20 } }"]
        private["private: { post: { exchange: 20 } }"]
    end
    
    subgraph "Generated Code Entities"
        publicPostInfo["publicPostInfo()"]
        privatePostExchange["privatePostExchange()"]
    end
    
    apiDefinition --> public
    apiDefinition --> private
    
    public --> publicPostInfo
    private --> privatePostExchange
    
    style publicPostInfo fill:none
    style privatePostExchange fill:none
```
Sources: [ts/src/hyperliquid.ts:157-160](), [ts/src/binance.ts:21-22]()

### Implicit Method Naming
The pattern is `{type}{Method}{Path}`:
- **Type**: The key in the `api` object (e.g., `public`, `private`, `v5`).
- **Method**: The HTTP verb capitalized (e.g., `Get`, `Post`, `Put`, `Delete`).
- **Path**: The endpoint string converted to CamelCase.

For example, a `private` `post` to `order/create` on Bybit becomes `privatePostOrderCreate()`.
Sources: [ts/src/bybit.ts:19-20](), [ts/src/test/static/request/bybit.json:75]()

## Unified API Method Implementation

Unified methods provide standardized interfaces across all exchanges. Each exchange implements these methods by calling implicit API methods and normalizing the responses using `parse*` helper functions.

### Common Implementation Patterns
Exchanges like **Binance** and **Bybit** often need to route calls to different sub-APIs based on the `marketType` (spot, swap, future).

```typescript
// Example logic found in many implementations
const [ marketType, params ] = this.handleMarketTypeAndParams ('watchTicker', market, params);
// Route to correct URL or implicit method
```
Sources: [ts/src/pro/bingx.ts:108-114](), [ts/src/pro/binance.ts:83-127]()

## Exchange-Specific Error Mapping

Exchanges map their specific error codes or messages to CCXT's standardized exception hierarchy (e.g., `InsufficientFunds`, `OrderNotFound`).

| Exchange | Example Error Code | CCXT Standard Exception |
|----------|-------------------|-------------------------|
| OKX | `AccountSuspended` | `AccountSuspended` |
| Binance | `RateLimitExceeded` | `RateLimitExceeded` |
| Bybit | `OrderNotFound` | `OrderNotFound` |

Sources: [ts/src/okx.ts:6-7](), [ts/src/binance.ts:7-9](), [ts/src/bybit.ts:7-8]()

## Testing and Validation

CCXT uses a "static test" system where request and response formats are validated against JSON snapshots to ensure implementations don't regress.

- **Request Tests**: Validate that `createOrder` or `fetchTicker` generates the correct URL and body.
- **Response Tests**: Validate that the `parseOrder` or `parseBalance` methods correctly normalize raw exchange JSON.

Sources: [ts/src/test/static/request/bybit.json:1-10](), [ts/src/test/static/response/bybit.json:1-10](), [ts/src/test/static/request/hyperliquid.json:1-18]()

---

### Child Pages
- [Exchange Features Matrix](#6.1) — Matrix showing which features are supported by each exchange.
- [Adding New Exchanges](#6.2) — Guide for implementing support for new cryptocurrency exchanges.

---

