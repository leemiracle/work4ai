<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 11 Wallet, Web3 & Payments · fetched 2026-11-16 -->

# Wallet, Web3 & Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openhuman-core/src/channels/controllers/README.md](crates/openhuman-core/src/channels/controllers/README.md)
- [crates/openhuman-core/src/channels/controllers/ops/connect/disconnect.rs](crates/openhuman-core/src/channels/controllers/ops/connect/disconnect.rs)
- [crates/openhuman-core/src/channels/tests/mod.rs](crates/openhuman-core/src/channels/tests/mod.rs)
- [crates/openhuman-core/src/config/ops/README.md](crates/openhuman-core/src/config/ops/README.md)
- [crates/openhuman-core/src/config/schema/modules.rs](crates/openhuman-core/src/config/schema/modules.rs)
- [crates/openhuman-core/src/cron/README.md](crates/openhuman-core/src/cron/README.md)
- [crates/openhuman-core/src/desktop/accessibility/helper/swift_ax_actions.rs](crates/openhuman-core/src/desktop/accessibility/helper/swift_ax_actions.rs)
- [crates/openhuman-core/src/desktop/accessibility/helper/swift_focus.rs](crates/openhuman-core/src/desktop/accessibility/helper/swift_focus.rs)
- [crates/openhuman-core/src/desktop/accessibility/helper/swift_overlay.rs](crates/openhuman-core/src/desktop/accessibility/helper/swift_overlay.rs)
- [crates/openhuman-core/src/desktop/accessibility/helper/swift_paste.rs](crates/openhuman-core/src/desktop/accessibility/helper/swift_paste.rs)
- [crates/openhuman-core/src/inference/local/mod.rs](crates/openhuman-core/src/inference/local/mod.rs)
- [crates/openhuman-core/src/integrations/client.rs](crates/openhuman-core/src/integrations/client.rs)
- [crates/openhuman-core/src/integrations/composio/catalog.rs](crates/openhuman-core/src/integrations/composio/catalog.rs)
- [crates/openhuman-core/src/integrations/composio/tools/direct/execution.rs](crates/openhuman-core/src/integrations/composio/tools/direct/execution.rs)
- [crates/openhuman-core/src/integrations/task_sources/README.md](crates/openhuman-core/src/integrations/task_sources/README.md)
- [crates/openhuman-core/src/mcp/audit/README.md](crates/openhuman-core/src/mcp/audit/README.md)
- [crates/openhuman-core/src/mcp/server/README.md](crates/openhuman-core/src/mcp/server/README.md)
- [crates/openhuman-core/src/memory/agent/README.md](crates/openhuman-core/src/memory/agent/README.md)
- [crates/openhuman-core/src/memory/conversations/README.md](crates/openhuman-core/src/memory/conversations/README.md)
- [crates/openhuman-core/src/memory/read_rpc/README.md](crates/openhuman-core/src/memory/read_rpc/README.md)
- [crates/openhuman-core/src/memory/read_rpc/mod.rs](crates/openhuman-core/src/memory/read_rpc/mod.rs)
- [crates/openhuman-core/src/modules/README.md](crates/openhuman-core/src/modules/README.md)
- [crates/openhuman-core/src/platform/service/README.md](crates/openhuman-core/src/platform/service/README.md)
- [crates/openhuman-core/src/runtime/client/mod.rs](crates/openhuman-core/src/runtime/client/mod.rs)
- [crates/openhuman-core/src/runtime/javascript/README.md](crates/openhuman-core/src/runtime/javascript/README.md)
- [crates/openhuman-core/src/runtime/node/README.md](crates/openhuman-core/src/runtime/node/README.md)
- [crates/openhuman-core/src/security/policy/README.md](crates/openhuman-core/src/security/policy/README.md)
- [crates/openhuman-core/src/security/policy/mod.rs](crates/openhuman-core/src/security/policy/mod.rs)
- [crates/openhuman-core/src/util/params_tests.rs](crates/openhuman-core/src/util/params_tests.rs)
- [crates/openhuman-core/src/web3/README.md](crates/openhuman-core/src/web3/README.md)
- [crates/openhuman-core/src/web3/wallet/README.md](crates/openhuman-core/src/web3/wallet/README.md)
- [crates/openhuman-core/src/web3/wallet/execution.rs](crates/openhuman-core/src/web3/wallet/execution.rs)
- [crates/openhuman-core/src/web_chat/schemas.rs](crates/openhuman-core/src/web_chat/schemas.rs)
- [crates/openhuman-core/src/web_chat/session.rs](crates/openhuman-core/src/web_chat/session.rs)
- [tests/README.md](tests/README.md)

</details>



OpenHuman includes a secure, multi-chain crypto wallet and a comprehensive Web3 & DeFi ecosystem enabling agents to manage keys, execute on-chain operations, and participate in machine-to-machine micropayments. This layer is built on the `tinywallet` native module hosting framework and encompasses wallet onboarding, transaction preparation and execution flows, DeFi swaps and bridges, specialized trading tools, and the x402 HTTP micropayment protocol.

The wallet and Web3 capabilities are primarily implemented in `crates/openhuman-core/src/web3/wallet` and its related modules. They are gated by the default-on Cargo feature `web3` which, if disabled, replaces the functionality with no-op stubs to maintain compile-ability without full crypto support [crates/openhuman-core/src/web3/wallet/README.md:1-55]().

## System Overview

At a high level, the wallet module manages user onboarding state (mnemonic phrase consent, per-chain accounts), securely handles encrypted secret material through the OS keychain or workspace JSON, and exposes an agent-facing API for read operations (balances, network info), and a prepare-then-confirm-then-execute transaction flow supporting native coin sends and token transfers for multiple chains (Ethereum and L2s, Bitcoin, Solana, Tron). The secret material is only decrypted in core and passed securely to the native `tinywallet` module for key derivations and signing, preserving security boundaries.

Above the wallet primitives, the Web3 layer extends swap and bridge operations plus generic contract calls (outside the wallet RPC scope) and interfaces with DeFi and prediction market tooling, while the x402 module implements an HTTP 402 micropayment protocol to pay for API access in an automated manner.

```mermaid
graph TD
    subgraph "Natural Language Intent"
        NL_Transfer["'Send 5 USDC to Alice'"]
        NL_Swap["'Swap ETH for SOL'"]
        NL_Trade["'Place bet on election outcome'"]
        NL_Pay["'Pay for API access'"]
    end

    subgraph "Code Entity Space"
        WalletTools["wallet::tools::WalletPrepareTransferTool"]
        WalletExec["wallet::execution::prepare_transfer / execute_prepared"]
        ChainExecutors["wallet::chains::*"]
        Web3Tools["web3::tools::SwapTool / BridgeTool / ContractCall"]
        PolymarketTool["tools::impl::network::PolymarketTool"]
        X402Handler["x402::ops::handle_402"]
    end

    NL_Transfer --> WalletTools
    WalletTools --> WalletExec
    WalletExec --> ChainExecutors

    NL_Swap --> Web3Tools
    Web3Tools --> WalletExec

    NL_Trade --> PolymarketTool
    PolymarketTool --> WalletExec

    NL_Pay --> X402Handler
```

Sources:  
[crates/openhuman-core/src/web3/wallet/README.md:1-55]()  
[crates/openhuman-core/src/web3/wallet/execution.rs:1-67]()  
[crates/openhuman-core/src/tools/impl/network/polymarket.rs:48-150]()  
[crates/openhuman-core/src/x402/mod.rs:1-47]()

---

## Multi-chain Wallet

The core wallet is a local multi-chain wallet managing keys and accounts derived from a secret mnemonic phrase. It supports the following blockchains with native and token transfers:

- **EVM chains:** Ethereum mainnet, Base, Arbitrum, Optimism, Polygon, BNB Chain L2s.  
- **Bitcoin:** Native P2WPKH.  
- **Solana:** Native SOL and SPL tokens.  
- **Tron:** Native TRX and TRC20 tokens.

### Onboarding & Secret Management

Wallet onboarding involves user consent, mnemonic generation or import, and deterministic derivation of exactly one primary account per supported chain stored as part of the wallet state. Secret material (mnemonic phrase) is encrypted and persisted using the OS's secure keychain when available, falling back to encrypted JSON storage otherwise. The system transparently migrates secrets out of JSON storage to the keychain when possible [crates/openhuman-core/src/web3/wallet/ops.rs:30-76]().

### Prepare-Confirm-Execute Model

All wallet transactions use a two-step process:

1. **Prepare:** Operations like native coin sends or token transfers produce a `PreparedTransaction` quote object, encapsulating fee estimation, validation, and TTL settings. Quotes are bound to a chat thread's context to prevent reuse across agents.  
2. **Confirm & Execute:** Once the user or agent approves the prepared quote, it is signed and broadcast on-chain using per-chain signing logic inside the loaded `tinywallet` module. Failed broadcasts trigger quote TTL refresh to allow retrials.

This process strictly separates transaction proposal from execution and keeps secret keys confined to native module boundaries [crates/openhuman-core/src/web3/wallet/execution.rs:1-67]().

### Chain Execution Primitives

Executing prepared transactions delegates to embedded chain-specific executors:

- `sign_and_broadcast_evm` supports all EVM chains, signing with a derived Ethereum key and broadcasting via JSON-RPC endpoints.  
- `sign_and_broadcast_solana` handles native Solana and SPL tokens.  
- Additional signing logic exists for Bitcoin and Tron chains.

These primitives interface with OpenHuman's internal RPC transport layer and monitoring facilities [crates/openhuman-core/src/web3/wallet/execution.rs:27-40]().

### Agent Tools & RPC Surface

The wallet exposes six core agent tools (wallet status, chain status, prepare transfer, and transaction querying tools) and thirteen RPC controllers organized under the `wallet.*` namespace. These allow agents to interact reliably with wallet state and transaction lifecycles.

For deep details on onboarding, account derivation, and UI/interactions see the child page [Multi-chain Wallet](#11.1).

Sources:  
[crates/openhuman-core/src/web3/wallet/mod.rs:1-51]()  
[crates/openhuman-core/src/web3/wallet/ops.rs:10-90]()  
[crates/openhuman-core/src/web3/wallet/execution.rs:1-67]()  
[crates/openhuman-core/src/modules/wallet.rs:10-38]()

---

## Web3, DeFi & x402 Micropayments

Beyond basic wallet functions, OpenHuman includes DeFi tooling and an automated HTTP micropayment protocol implementation.

### DeFi Swaps, Bridges & Dapp Calls

The `web3` layer builds on the wallet's signing and execution primitives to provide higher-level functionalities such as:

- Cross-chain bridges for transferring assets between supported blockchains.  
- Token swaps within chains via popular DEX protocols.  
- Generic contract calls enabling decentralized application interactions.

These features are implemented in the `web3` module, which internally uses the wallet's `sign_and_broadcast` methods for secure transaction handling, but are not exposed through the wallet's agent RPC surface—they live in a separate `web3` interface [crates/openhuman-core/src/web3/wallet/README.md:5-20]().

### Polymarket Trading Integration

The system includes a dedicated `PolymarketTool`, a set of stateful network tools that interact with Prediction Market APIs (Gamma orderbook and Central Limit Order Book). Agents can list markets, fetch prices, and place orders programmatically through these tools, integrating pricing data with wallet execution flows to settle trades on-chain [crates/openhuman-core/src/tools/impl/network/polymarket.rs:48-150]().

### x402 HTTP Micropayment Protocol

OpenHuman implements the x402 protocol, which enables seamless payments for HTTP API access using the 402 Payment Required status code:

- When the core `HttpRequestTool` receives a 402 response, it invokes `handle_402` from the `x402` module, which attempts an on-demand payment settlement via the user's wallet and then retries the API call transparently [crates/openhuman-core/src/tools/impl/network/http_request.rs:170-184]().  
- A global payment ledger tracks settled challenges (`init_ledger`) and spending budget controls limit how much an agent can pay automatically [crates/openhuman-core/src/x402/mod.rs:45-46]().

This architecture facilitates machine-to-machine micropayments and paywalls without manual intervention.

For full technical specifications and agent integration details see the child page [Web3, DeFi & x402 Micropayments](#11.2).

Sources:  
[crates/openhuman-core/src/x402/mod.rs:1-50]()  
[crates/openhuman-core/src/tools/impl/network/http_request.rs:150-184]()  
[crates/openhuman-core/src/tools/impl/network/polymarket.rs:48-150]()  

---

## Summary of Crypto Wallet and Payments Layer Components

| Component | Responsibility | Location / Reference |
| --------- | -------------- | -------------------- |
| Wallet Onboarding & Secret Storage | Consent, mnemonic phrase encrypted in OS keychain or workspace JSON | `web3/wallet/ops.rs` |
| Prepare-Then-Confirm Execution Flow | Quote generation, validation, fee estimation, signing | `web3/wallet/execution.rs` |
| Chain Executors | Sign and broadcast transactions for EVM, Solana, Bitcoin, Tron | `web3/wallet/chains/` |
| Agent Tools | Wallet status, chain status, prepare transfer, tx queries | `web3/wallet/tools/` |
| DeFi Layer | Swaps, bridges, generic contract calls (non-wallet RPC) | `web3/` crate |
| Polymarket Trading Tools | Prediction market orderbook and CLOB trading tooling | `tools/impl/network/polymarket.rs` |
| x402 Micropayments | HTTP 402 payment interception, wallet-powered paywalls | `x402/` crate |
| RPC Namespaces | `wallet.*`, `web3.*`, `x402.*` | See `schemas.rs` under each domain |

---

For comprehensive implementation details and developer guides, see the related child pages:

- [Multi-chain Wallet](#11.1) — onboarding, keychain, per-chain execution types, quote management, and wallet UI components like `SendCryptoModal`.  
- [Web3, DeFi & x402 Micropayments](#11.2) — swap/bridge operations, HTTP micropayment protocol, Polymarket trading integration, and observability best practices.

---

# Summary Diagram: Wallet & Web3 Code Flow and Key Entities

```mermaid
graph TD
    subgraph WalletSubsystem["wallet module (crates/openhuman-core/src/web3/wallet)"]
        WalletOps["ops.rs: onboarding, secrets, status"]
        WalletExec["execution.rs: prepare_transfer, execute_prepared"]
        WalletChains["chains/: per-chain executor functions"]
        WalletTools["tools/: wallet agent tools"]
    end

    subgraph Web3Subsystem["web3 module (crates/openhuman-core/src/web3)"]
        Web3Tools["tools/: swaps, bridges, contract calls"]
        Web3Exec["uses wallet::execution sign_and_broadcast"]
    end

    subgraph X402Subsystem["x402 module"]
        X402Ops["ops.rs: handle_402 payment flow"]
        X402Ledger["ledger management, budget enforcement"]
    end

    WalletOps --> WalletExec
    WalletExec --> WalletChains
    WalletTools --> WalletOps
    Web3Tools --> Web3Exec
    Web3Exec --> WalletExec
    X402Ops --> WalletExec

    UIAgent["Agent / UI Intents"]
    UIAgent --> WalletTools
    UIAgent --> Web3Tools
    UIAgent --> X402Ops
```

Sources:  
[crates/openhuman-core/src/web3/wallet/mod.rs](), [crates/openhuman-core/src/web3/wallet/execution.rs](), [crates/openhuman-core/src/tools/impl/network/polymarket.rs](), [crates/openhuman-core/src/x402/mod.rs](), [crates/openhuman-core/src/tools/impl/network/http_request.rs]()

---

This page is a high-level overview of the Wallet, Web3 & Payments ecosystem within OpenHuman. For detailed implementation, usage, and developer guidance, please visit the child pages:

- [Multi-chain Wallet](#11.1)  
- [Web3, DeFi & x402 Micropayments](#11.2)

---

# References

- `crates/openhuman-core/src/web3/wallet/README.md`  
- `crates/openhuman-core/src/web3/wallet/execution.rs`  
- `crates/openhuman-core/src/web3/wallet/ops.rs`  
- `crates/openhuman-core/src/tools/impl/network/polymarket.rs`  
- `crates/openhuman-core/src/x402/mod.rs`  
- `crates/openhuman-core/src/tools/impl/network/http_request.rs`  
- `crates/openhuman-core/src/modules/wallet.rs`

---

