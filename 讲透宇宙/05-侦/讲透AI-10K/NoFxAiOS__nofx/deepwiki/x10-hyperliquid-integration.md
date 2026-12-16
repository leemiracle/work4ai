<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Hyperliquid Integration · fetched 2026-11-19 -->

# Hyperliquid Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/handler_competition.go](api/handler_competition.go)
- [api/handler_hyperliquid_wallet.go](api/handler_hyperliquid_wallet.go)
- [api/handler_hyperliquid_wallet_test.go](api/handler_hyperliquid_wallet_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [store/equity.go](store/equity.go)
- [trader/auto_trader_balance_test.go](trader/auto_trader_balance_test.go)
- [trader/hyperliquid/builder_fee_test.go](trader/hyperliquid/builder_fee_test.go)
- [trader/hyperliquid/client_init.go](trader/hyperliquid/client_init.go)
- [trader/hyperliquid/client_init_test.go](trader/hyperliquid/client_init_test.go)
- [trader/hyperliquid/trader.go](trader/hyperliquid/trader.go)
- [trader/hyperliquid/trader_account.go](trader/hyperliquid/trader_account.go)
- [trader/hyperliquid/trader_account_test.go](trader/hyperliquid/trader_account_test.go)
- [trader/hyperliquid/trader_sync.go](trader/hyperliquid/trader_sync.go)
- [web/src/components/common/HyperliquidFundsPanel.tsx](web/src/components/common/HyperliquidFundsPanel.tsx)
- [web/src/components/common/HyperliquidWalletConnect.tsx](web/src/components/common/HyperliquidWalletConnect.tsx)
- [web/src/components/trader/ConfigStatusGrid.tsx](web/src/components/trader/ConfigStatusGrid.tsx)
- [web/src/components/trader/ExchangeConfigModal.tsx](web/src/components/trader/ExchangeConfigModal.tsx)
- [web/src/lib/api/wallet.ts](web/src/lib/api/wallet.ts)
- [web/src/lib/hyperliquidWallet.ts](web/src/lib/hyperliquidWallet.ts)

</details>



## Purpose and Scope

This document specifies the technical architecture, initialization flows, security models, multi-asset handling, precision rules, builder fee specifications, and order synchronization mechanisms for NOFX's integration with the Hyperliquid decentralized exchange (DEX). The integration is implemented primarily within the `trader/hyperliquid/` package and supported by backend handlers in `api/handler_hyperliquid_wallet.go` and frontend wallet widgets in `web/src/components/common/HyperliquidWalletConnect.tsx`.

Sources: `[trader/hyperliquid/trader.go:1-31]()`, `[api/handler_hyperliquid_wallet.go:1-28]()`, `[web/src/components/common/HyperliquidWalletConnect.tsx:1-38]()`

---

## Hyperliquid Client Initialization

The `HyperliquidTrader` struct manages connection state, API clients, metadata caching, margin modes, and unified account settings `[trader/hyperliquid/trader.go:17-31]()`. Initialization is performed via `NewHyperliquidTrader`, which parses private keys using `crypto.HexToECDSA`, configures mainnet or testnet endpoints, and initializes the underlying `hyperliquid.Exchange` client `[trader/hyperliquid/trader.go:95-162]()`.

```mermaid
graph TB
    subgraph "Initialization Space"
        Init["NewHyperliquidTrader<br/>(trader/hyperliquid/trader.go:95)"]
        Parse["crypto.HexToECDSA<br/>(trader/hyperliquid/trader.go:102)"]
        ClientInit["initExchangeClient<br/>(trader/hyperliquid/trader.go:148)"]
        SDK["hyperliquid.NewExchange<br/>(github.com/sonirico/go-hyperliquid)"]
    end

    Init --> Parse
    Parse --> ClientInit
    ClientInit --> SDK
```

Sources: `[trader/hyperliquid/trader.go:17-31]()`, `[trader/hyperliquid/trader.go:95-164]()`

---

## Agent Wallet Model & Security Architecture

NOFX enforces the Hyperliquid Agent Wallet security model to separate fund custody from trading execution keys `[trader/hyperliquid/trader.go:113-136]`. The **Main Wallet** holds USDC capital and never exposes its private key to the trading bot. The **Agent Wallet** (derived from `hyperliquid_private_key`) is authorized via EIP-712 typed-data signatures to execute trades on behalf of the main wallet without withdrawal permissions `[web/src/components/common/HyperliquidWalletConnect.tsx:56-72]()`.

```mermaid
sequenceDiagram
    participant UI as "HyperliquidWalletConnect.tsx"
    participant Wallet as "WalletProvider (MetaMask/Rabby)"
    participant API as "handler_hyperliquid_wallet.go"
    participant HL as "Hyperliquid Exchange API"

    UI->>API: "GET /hyperliquid/connect-config"
    API-->>UI: "Builder Address & Max Fee (0.05%)"
    UI->>Wallet: "Sign EIP-712 (Approve Agent & Builder)"
    Wallet-->>UI: "Signature (r, s, v)"
    UI->>API: "POST /hyperliquid/submit-exchange"
    API->>HL: "Submit Authorized Action"
    HL-->>API: "Success"
    API-->>UI: "Saved & Ready"
```

Sources: `[trader/hyperliquid/trader.go:113-136]()`, `[web/src/components/common/HyperliquidWalletConnect.tsx:223-280]`, `[api/handler_hyperliquid_wallet.go:17-46]()`

---

## XYZ DEX Non-Crypto Perps

Hyperliquid supports synthetic non-crypto perpetuals (stocks, forex, commodities, and indices) via its "xyz dex" architecture `[trader/hyperliquid/trader.go:33-60]()`. The `HyperliquidTrader` coordinates these assets separately from standard crypto perpetuals `[trader/hyperliquid/trader.go:26-30]()`.

*   **Asset Detection:** `isXyzDexAsset` (delegated to `hlprovider.IsXYZAsset`) checks if a symbol belongs to the xyz dex universe (`TSLA`, `NVDA`, `GOLD`, `EUR`, `XYZ100`, etc.) `[trader/hyperliquid/trader.go:47-79]()`.
*   **Symbol Formatting:** `convertSymbolToHyperliquid` transforms standard symbols (e.g., `TSLA` -> `xyz:TSLA`) using `hlprovider.FormatCoinForAPI` `[trader/hyperliquid/trader.go:81-85]()`.

```mermaid
graph TB
    subgraph "Routing Space"
        Route["convertSymbolToHyperliquid<br/>(trader/hyperliquid/trader.go:81)"]
        Check["isXyzDexAsset<br/>(trader/hyperliquid/trader.go:77)"]
        CryptoPath["Standard Crypto Perp<br/>(go-hyperliquid SDK)"]
        XYZPath["xyz dex Perp<br/>(xyzMeta / placeXyzOrder)"]
    end

    Route --> Check
    Check -- "false" --> CryptoPath
    Check -- "true" --> XYZPath
```

Sources: `[trader/hyperliquid/trader.go:33-85]()`

---

## Precision & Significant Figure Rules

Hyperliquid requires strict numerical normalization before order transmission:
*   **Price:** Rounded to 5 significant figures using `roundPriceToSigfigs` `[trader/hyperliquid/trader_orders.go:78-79]()`.
*   **Size:** Rounded to `szDecimals` specified in the exchange metadata for each asset `[trader/hyperliquid/trader_orders.go:89-90]()`.

Sources: `[trader/hyperliquid/trader_orders.go:78-90]()`

---

## Builder Fee Configuration & Enforcement

NOFX routes Hyperliquid orders through an official builder address with a hardcoded fee structure `[trader/hyperliquid/trader.go:69-72]()`.
*   **Builder Address:** `0x891dc6f05ad47a3c1a05da55e7a7517971faaf0d` `[api/handler_hyperliquid_wallet.go:18]()`.
*   **Fee Rate:** 50 tenths of a basis point (`50 = 5 bps = 0.05%`), matching `defaultBuilder.Fee` and `defaultHyperliquidBuilderMaxFee` `[trader/hyperliquid/trader.go:69-72]()`, `[api/handler_hyperliquid_wallet.go:17-22]()`. Users approve this builder during the frontend wallet connection flow `[web/src/components/common/HyperliquidWalletConnect.tsx:68-72]()`.

Sources: `[trader/hyperliquid/trader.go:69-72]`, `[api/handler_hyperliquid_wallet.go:17-28]`, `[web/src/components/common/HyperliquidWalletConnect.tsx:68-72]()`

---

## Order Synchronization & Position Reconciliation

The background synchronization loop pulls the latest fills from Hyperliquid to reconcile local database state with live exchange data `[trader/hyperliquid/order_sync.go:18-150]()`.

```mermaid
graph TB
    subgraph "Sync Space"
        SyncLoop["SyncOrdersFromHyperliquid<br/>(trader/hyperliquid/order_sync.go:18)"]
        GetFills["GetTrades / Fills"]
        PB["PositionBuilder<br/>(store/position_builder.go)"]
        Reconcile["ReconcileOpenPositionsWithLive<br/>(store/position_reconcile.go:37)"]
        DB[("PostgreSQL / SQLite")]
    end

    SyncLoop --> GetFills
    GetFills --> PB
    PB --> Reconcile
    Reconcile --> DB
```

Sources: `[trader/hyperliquid/order_sync.go:18-174]`, `[store/position_reconcile.go:19-111]()`

---

