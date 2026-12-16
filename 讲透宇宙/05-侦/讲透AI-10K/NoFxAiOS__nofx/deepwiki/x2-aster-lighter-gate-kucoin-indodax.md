<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Aster, Lighter, Gate, KuCoin & Indodax · fetched 2026-11-19 -->

# Aster, Lighter, Gate, KuCoin & Indodax

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [market/timeframe.go](market/timeframe.go)
- [trader/bitget/trader_orders.go](trader/bitget/trader_orders.go)
- [trader/gate/trader_orders.go](trader/gate/trader_orders.go)
- [trader/indodax/trader.go](trader/indodax/trader.go)
- [trader/indodax/trader_test.go](trader/indodax/trader_test.go)
- [trader/kucoin/trader_orders.go](trader/kucoin/trader_orders.go)
- [trader/lighter/orders.go](trader/lighter/orders.go)
- [trader/lighter/orders_test.go](trader/lighter/orders_test.go)
- [web/public/exchange-icons/indodax.png](web/public/exchange-icons/indodax.png)
- [web/public/exchange-icons/indodax.svg](web/public/exchange-icons/indodax.svg)

</details>



## Purpose and Scope

This document details the implementation requirements, credential configurations, and exchange-specific quirks for the remaining venue integrations supported by the NOFX trading operating system: **Lighter**, **Gate.io**, **KuCoin**, **Indodax**, and **Aster**. All listed venues implement the unified `types.Trader` interface, allowing high-level modules to execute trading strategies across centralized (CEX) and decentralized (DEX) environments without modification [trader/indodax/trader_test.go:30-32]().

---

## Venue Credential & Architectural Summary

Each venue enforces distinct authentication protocols, signing mechanisms, and position/margin models.

| Venue | Exchange Type | Credential Requirements | Margin / Position Model | Key Implementation File |
|-------|--------------|-------------------------|-------------------------|--------------------------|
| **Lighter** | DEX | `l1_address`, Private Key | Perps (Sub-accounts via index) | `trader/lighter/orders.go` |
| **Gate.io** | CEX | API Key, Secret Key | Dual/One-way (Contract units) | `trader/gate/trader_orders.go` |
| **KuCoin** | CEX | API Key, Secret Key, Passphrase | Cross/Isolated (Lot conversion) | `trader/kucoin/trader_orders.go` |
| **Indodax** | CEX | API Key, Secret Key | Spot-only (IDR/Crypto pairs) | `trader/indodax/trader.go` |
| **Aster** | DEX | Wallet / Agent Key | Non-crypto perps / Synthetic | Internal proxy |

**Sources:** [trader/lighter/orders.go:1-36](), [trader/gate/trader_orders.go:15-40](), [trader/kucoin/trader_orders.go:34-43](), [trader/indodax/trader.go:30-50]()

---

## Lighter DEX Integration

`LighterTraderV2` handles high-performance decentralized perpetual trading. Unlike traditional CEX integrations that rely on HMAC signatures, Lighter executes state transitions via transaction signing clients (`txClient`) linked to Ethereum L1 wallet addresses [trader/lighter/orders.go:18-22]().

### Order Types and Trigger Mechanisms
Stop-loss and take-profit orders require explicit trigger prices and order type mapping:
* **Stop-Loss (`type=2`)**: Created via `CreateStopOrder` with `isAsk` evaluated based on position side (`LONG` positions use `isAsk = true` sell orders) [trader/lighter/orders.go:25-32]().
* **Take-Profit (`type=4`)**: Utilizes dedicated take-profit structures matching `isLighterTakeProfitOrder` criteria [trader/lighter/orders_test.go:192-196]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Intent["AI Strategy: Set Stop-Loss @ 3000"]
    end

    subgraph "CodeEntitySpace"
        LighterTrader["LighterTraderV2.SetStopLoss()<br/>trader/lighter/orders.go"]
        TxClient["txClient.CreateStopOrder()<br/>github.com/elliottech/lighter-go"]
    end

    Intent --> LighterTrader
    LighterTrader --> TxClient
```

**Diagram: Lighter Order Execution Bridge**

**Sources:** [trader/lighter/orders.go:18-36](), [trader/lighter/orders_test.go:150-229]()

---

## Gate.io Integration

`GateTrader` integrates with Gate.io futures using the official `gateapi-go/v6` SDK [trader/gate/trader_orders.go:10-13]().

### Contract Size & Multiplier Conversion
Gate.io measures position sizes in contract units rather than direct token quantities. The system queries contract metadata via `getContract()` and divides the target base quantity by `QuantoMultiplier` [trader/gate/trader_orders.go:56-65]().

```go
quantoMultiplier, _ := strconv.ParseFloat(contract.QuantoMultiplier, 64)
size := int64(quantity / quantoMultiplier)
```
[trader/gate/trader_orders.go:64-65]()

### Leverage & Margin Mode Adjustments
Leverage is set per symbol via `UpdatePositionLeverage` [trader/gate/trader_orders.go:16-19](). Cross margin mode is handled implicitly through leverage configurations (`0` indicating cross margin) [trader/gate/trader_orders.go:33-40]().

**Sources:** [trader/gate/trader_orders.go:15-84]()

---

## KuCoin Integration

`KuCoinTrader` implements futures execution with lot-based size constraints and explicit margin modes [trader/kucoin/trader_orders.go:1-43]().

### Order Placement Flow
When opening positions (`OpenLong` or `OpenShort`), the engine automatically clears pending orders, updates leverage, converts raw token quantities into lot units via `quantityToLots`, and posts market orders configured to `CROSS` margin mode [trader/kucoin/trader_orders.go:16-43]().

```mermaid
sequenceDiagram
    participant AT as AutoTrader
    participant KC as KuCoinTrader
    participant API as KuCoin Futures API

    AT->>KC: OpenLong(symbol, quantity, leverage)
    KC->>KC: CancelAllOrders(symbol)
    KC->>KC: SetLeverage(symbol, leverage)
    KC->>KC: quantityToLots(symbol, quantity)
    KC->>API: POST /api/v1/orders {side: buy, size: lots, marginMode: CROSS}
    API-->>KC: Return orderId
    KC->>API: GET /api/v1/orders/{orderId}
    API-->>KC: DealAvgPrice (fill price)
    KC-->>AT: Execution Result Map
```

**Diagram: KuCoin Order Flow and Fill Price Query**

**Sources:** [trader/kucoin/trader_orders.go:14-69]()

---

## Indodax Integration

`IndodaxTrader` connects NOFX to Indonesia's largest spot exchange [trader/indodax/trader.go:26-30]().

### Spot-Only Restrictions
Because Indodax operates strictly as a spot exchange, all futures-specific methods—including `OpenShort`, `CloseShort`, `SetStopLoss`, and `SetTakeProfit`—are intentionally stubbed to return explicit errors when invoked [trader/indodax/trader_test.go:173-199](). `SetLeverage` and `SetMarginMode` act as safe no-ops [trader/indodax/trader_test.go:200-210]().

### Cryptographic Signing
Private API endpoints require an HMAC-SHA512 signature computed against the URL-encoded POST body using the user's secret key, accompanied by an incrementing `nonce` header [trader/indodax/trader.go:104-164]().

**Sources:** [trader/indodax/trader.go:1-191](), [trader/indodax/trader_test.go:130-211]()

---

## Venue Abstraction Architecture

To map high-level strategy decisions to venue-specific API payloads, the architecture abstracts all underlying exchange implementations behind the `Trader` interface.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Strategy["Autopilot Strategy Decision"]
    end

    subgraph "CodeEntitySpace"
        Interface["types.Trader Interface"]
        LighterImpl["LighterTraderV2<br/>trader/lighter/orders.go"]
        GateImpl["GateTrader<br/>trader/gate/trader_orders.go"]
        KuCoinImpl["KuCoinTrader<br/>trader/kucoin/trader_orders.go"]
        IndodaxImpl["IndodaxTrader<br/>trader/indodax/trader.go"]
    end

    Strategy --> Interface
    Interface --> LighterImpl
    Interface --> GateImpl
    Interface --> KuCoinImpl
    Interface --> IndodaxImpl
```

**Diagram: Venue Interface Mapping**

**Sources:** [trader/lighter/orders.go:18-22](), [trader/gate/trader_orders.go:42-45](), [trader/kucoin/trader_orders.go:14-16](), [trader/indodax/trader.go:26-30]()

---

