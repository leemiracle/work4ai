<!-- source: DeepWiki mcp.deepwiki.com · repo NoFxAiOS/nofx · extra page Exchange Configuration & Wallet Connect · fetched 2026-11-19 -->

# Exchange Configuration & Wallet Connect

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/exchange_account_state.go](api/exchange_account_state.go)
- [api/handler_exchange.go](api/handler_exchange.go)
- [api/handler_hyperliquid_wallet.go](api/handler_hyperliquid_wallet.go)
- [api/handler_hyperliquid_wallet_test.go](api/handler_hyperliquid_wallet_test.go)
- [cmd/e2e_builder_fee/main.go](cmd/e2e_builder_fee/main.go)
- [store/exchange.go](store/exchange.go)
- [trader/auto_trader_orders.go](trader/auto_trader_orders.go)
- [trader/auto_trader_signal_policy.go](trader/auto_trader_signal_policy.go)
- [trader/auto_trader_signal_policy_test.go](trader/auto_trader_signal_policy_test.go)
- [trader/gate/trader_account.go](trader/gate/trader_account.go)
- [trader/hyperliquid/trader_orders.go](trader/hyperliquid/trader_orders.go)
- [web/src/components/common/HyperliquidFundsPanel.tsx](web/src/components/common/HyperliquidFundsPanel.tsx)
- [web/src/components/common/HyperliquidWalletConnect.test.tsx](web/src/components/common/HyperliquidWalletConnect.test.tsx)
- [web/src/components/common/HyperliquidWalletConnect.tsx](web/src/components/common/HyperliquidWalletConnect.tsx)
- [web/src/components/trader/ExchangeConfigModal.tsx](web/src/components/trader/ExchangeConfigModal.tsx)
- [web/src/lib/api/wallet.ts](web/src/lib/api/wallet.ts)
- [web/src/lib/hyperliquidWallet.test.ts](web/src/lib/hyperliquidWallet.test.ts)
- [web/src/lib/hyperliquidWallet.ts](web/src/lib/hyperliquidWallet.ts)

</details>



## Purpose and Scope

This page documents the exchange configuration architecture, focusing on the `ExchangeConfigModal` component [web/src/components/trader/ExchangeConfigModal.tsx:39-63](), browser-side encryption mechanisms for sensitive credentials, and the specialized Web3 integration layers for decentralized exchanges—specifically `HyperliquidWalletConnect` [web/src/components/common/HyperliquidWalletConnect.tsx:119-188]() and `HyperliquidFundsPanel` [web/src/components/common/HyperliquidFundsPanel.tsx:165-176](). 

---

## Exchange Configuration & Multi-Account Management

The system supports multiple accounts per exchange type across both centralized exchanges (CEX) and decentralized exchanges (DEX). The `ExchangeConfigModal` component manages creation, editing, and credential validation.

### Key Components & Data Model
- **`ExchangeConfigModal`**: Multi-step wizard guiding users through exchange template selection, credential entry, and environment checks [web/src/components/trader/ExchangeConfigModal.tsx:149-187]().
- **`store.Exchange`**: Database entity storing exchange configurations, mapping sensitive fields to encrypted strings and storing venue-specific options like `HyperliquidWalletAddr`, `HyperliquidUnifiedAcct`, and `HyperliquidBuilderApproved` [store/exchange.go:20-44]().

```mermaid
graph TD
    subgraph "Code Entity Space: Exchange Config & Persistence"
        EC["ExchangeConfigModal.tsx"]
        API["api.CreateExchangeRequest"]
        ES["store.Exchange"]
        DB["PostgreSQL/SQLite DB"]
    end

    EC -->|Submits JSON payload| API
    API -->|Maps fields & encrypts keys| ES
    ES -->|Persists row| DB
```

Sources: [web/src/components/trader/ExchangeConfigModal.tsx:39-63](), [store/exchange.go:20-44](), [api/handler_exchange.go:116-135]()

---

## Browser-Side API Key Encryption

To prevent plaintext secrets from traversing the transport layer unencrypted when `TRANSPORT_ENCRYPTION` is enabled, sensitive strings (API keys, secret keys, passphrases, and private keys) undergo hybrid encryption in the browser before reaching the Go API server.

### Encryption Pipeline
1. **Public Key Retrieval**: The client fetches the server's RSA public key (`GET /api/crypto/public-key`) [api/crypto_handler.go:47-52]().
2. **AES-GCM Payload Encryption**: A random 256-bit AES key encrypts the sensitive credential payload.
3. **RSA-OAEP Key Wrapping**: The AES key is wrapped using the server's RSA public key.
4. **Database Storage**: The backend stores sensitive fields as `crypto.EncryptedString` types [store/exchange.go:28-30](), which automatically handle decryption upon retrieval within authenticated server contexts.

Sources: [store/exchange.go:28-30](), [api/crypto_handler.go:37-64]()

---

## Hyperliquid Wallet Connect & Agent Approval Model

Hyperliquid integration departs from traditional API keys by using an **Agent Wallet** model. The main user wallet signs an EIP-712 typed-data approval authorizing a derived trade-only agent key (`NOFX Agent`) to execute trades on behalf of the main account without possessing withdrawal privileges.

### Core Architecture
- **`HyperliquidWalletConnect`**: React component coordinating injected EIP-6963 wallet discovery, agent key generation, and multi-step wallet signatures [web/src/components/common/HyperliquidWalletConnect.tsx:1-188]().
- **`api.handleHyperliquidAccount` & `submitHyperliquidApproval`**: Backend endpoints handling clearinghouse state queries and forwarding signed actions to the Hyperliquid exchange API [api/handler_hyperliquid_wallet.go:130-189](), [web/src/lib/api/wallet.ts:47-88]().

```mermaid
graph TD
    subgraph "Natural Language to Code Space: Hyperliquid Authorization"
        HWC["HyperliquidWalletConnect.tsx"]
        WAPI["wallet.ts: walletApi"]
        HND["api.handleHyperliquidConnectConfig"]
        SUB["api.submitHyperliquidApproval"]
    end

    HWC -->|Requests Config| WAPI
    WAPI -->|GET /api/hyperliquid/connect-config| HND
    HWC -->|Signs Typed Data v4| WAPI
    WAPI -->|POST /api/hyperliquid/submit-exchange| SUB
```

### Validity & Builder Fee Caps
- **Agent Expiry**: Agent validity is capped by Hyperliquid at 180 days and encoded into the agent name slot via a ` valid_until <ms>` suffix [web/src/components/common/HyperliquidWalletConnect.tsx:58-67]().
- **Builder Fee**: The user signs a builder fee approval for `HYPERLIQUID_BUILDER_ADDRESS` (`0x891dc6f05ad47a3c1a05da55e7a7517971faaf0d`) with a maximum fee cap of `0.05%` (`defaultHyperliquidBuilderMaxFee`), matching server-side order placement rules [web/src/components/common/HyperliquidWalletConnect.tsx:68-72](), [api/handler_hyperliquid_wallet.go:17-22](), [trader/hyperliquid/trader_orders.go:26-32]().

Sources: [web/src/components/common/HyperliquidWalletConnect.tsx:1-188](), [api/handler_hyperliquid_wallet.go:17-82](), [web/src/lib/api/wallet.ts:47-88](), [trader/hyperliquid/trader_orders.go:26-46]()

---

## Hyperliquid Funds & Bridge Panel

The `HyperliquidFundsPanel` component manages deposits, withdrawals, and internal account transfers [web/src/components/common/HyperliquidFundsPanel.tsx:1-176]().

### Features & Implementation
- **Arbitrum One Bridge**: Deposits rely on native USDC on Arbitrum One (`0xaf88d065e77c8cC2239327C5EDb3A432268e5831`) sent to the validator bridge contract (`0x2Df1c51E09aECF9cacB7bc98cB1742757f163dF7`) [web/src/components/common/HyperliquidFundsPanel.tsx:17-24]().
- **Unified Account Mode**: By default, Hyperliquid operates in unified account mode where a single USDC balance collateralizes spot, validator perps, and HIP-3 perps without requiring explicit class transfers [web/src/components/common/HyperliquidFundsPanel.tsx:68-70]().
- **Clearinghouse Monitoring**: Queries live margin summaries, account values, withdrawable balances, and open positions through `api.getHyperliquidAccount()` [api/handler_hyperliquid_wallet.go:130-189](), [web/src/lib/api/wallet.ts:58-65]().

Sources: [web/src/components/common/HyperliquidFundsPanel.tsx:1-176](), [api/handler_hyperliquid_wallet.go:130-189](), [web/src/lib/api/wallet.ts:58-65]()

---

