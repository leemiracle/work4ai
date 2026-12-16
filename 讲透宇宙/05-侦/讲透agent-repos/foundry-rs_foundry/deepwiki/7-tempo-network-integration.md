<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 7 Tempo Network Integration · fetched 2026-11-19 -->

# 7. Tempo Network Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.config/nextest.toml](.config/nextest.toml)
- [.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md](.github/TEMPO_NIGHTLY_FAILURE_TEMPLATE.md)
- [.github/scripts/bump-tempo.sh](.github/scripts/bump-tempo.sh)
- [.github/workflows/bump-tempo.yml](.github/workflows/bump-tempo.yml)
- [.github/workflows/ci-mpp.yml](.github/workflows/ci-mpp.yml)
- [.github/workflows/ci-tempo.yml](.github/workflows/ci-tempo.yml)
- [crates/anvil/src/eth/backend/tempo.rs](crates/anvil/src/eth/backend/tempo.rs)
- [crates/anvil/tests/it/tempo.rs](crates/anvil/tests/it/tempo.rs)
- [crates/cast/src/cmd/batch_mktx.rs](crates/cast/src/cmd/batch_mktx.rs)
- [crates/cast/src/cmd/batch_send.rs](crates/cast/src/cmd/batch_send.rs)
- [crates/cast/src/cmd/erc20.rs](crates/cast/src/cmd/erc20.rs)
- [crates/cast/src/cmd/keychain.rs](crates/cast/src/cmd/keychain.rs)
- [crates/cast/src/cmd/mktx.rs](crates/cast/src/cmd/mktx.rs)
- [crates/cast/src/cmd/send.rs](crates/cast/src/cmd/send.rs)
- [crates/cast/src/cmd/tempo.rs](crates/cast/src/cmd/tempo.rs)
- [crates/cast/src/cmd/tempo_policy_args.rs](crates/cast/src/cmd/tempo_policy_args.rs)
- [crates/cast/src/cmd/tip20/mine.rs](crates/cast/src/cmd/tip20/mine.rs)
- [crates/cast/src/cmd/tip20/mod.rs](crates/cast/src/cmd/tip20/mod.rs)
- [crates/cast/src/cmd/vaddr/create.rs](crates/cast/src/cmd/vaddr/create.rs)
- [crates/cast/src/cmd/wallet/mod.rs](crates/cast/src/cmd/wallet/mod.rs)
- [crates/cast/src/cmd/wallet/session.rs](crates/cast/src/cmd/wallet/session.rs)
- [crates/cast/src/tx.rs](crates/cast/src/tx.rs)
- [crates/cast/tests/cli/keychain.rs](crates/cast/tests/cli/keychain.rs)
- [crates/cheatcodes/src/tempo.rs](crates/cheatcodes/src/tempo.rs)
- [crates/cli/src/opts/tempo.rs](crates/cli/src/opts/tempo.rs)
- [crates/cli/src/utils/tempo.rs](crates/cli/src/utils/tempo.rs)
- [crates/common/src/provider/mpp/keys.rs](crates/common/src/provider/mpp/keys.rs)
- [crates/common/src/provider/mpp/ws.rs](crates/common/src/provider/mpp/ws.rs)
- [crates/common/src/tempo/auth.rs](crates/common/src/tempo/auth.rs)
- [crates/common/src/tempo/keystore.rs](crates/common/src/tempo/keystore.rs)
- [crates/common/src/tempo/mod.rs](crates/common/src/tempo/mod.rs)
- [crates/common/src/tempo/registry.rs](crates/common/src/tempo/registry.rs)
- [crates/common/src/tempo/session.rs](crates/common/src/tempo/session.rs)
- [crates/common/src/tempo/session_policy.rs](crates/common/src/tempo/session_policy.rs)
- [crates/common/src/tempo/test_utils.rs](crates/common/src/tempo/test_utils.rs)
- [crates/common/src/tempo/tests.rs](crates/common/src/tempo/tests.rs)
- [crates/evm/core/src/bytecode.rs](crates/evm/core/src/bytecode.rs)
- [crates/evm/core/src/evm/eth.rs](crates/evm/core/src/evm/eth.rs)
- [crates/evm/core/src/evm/mod.rs](crates/evm/core/src/evm/mod.rs)
- [crates/evm/core/src/evm/op.rs](crates/evm/core/src/evm/op.rs)
- [crates/evm/core/src/evm/tempo.rs](crates/evm/core/src/evm/tempo.rs)
- [crates/evm/core/src/tempo.rs](crates/evm/core/src/tempo.rs)
- [crates/evm/hardforks/Cargo.toml](crates/evm/hardforks/Cargo.toml)
- [crates/evm/hardforks/src/lib.rs](crates/evm/hardforks/src/lib.rs)
- [crates/forge/src/cmd/create.rs](crates/forge/src/cmd/create.rs)
- [crates/forge/tests/cli/create.rs](crates/forge/tests/cli/create.rs)
- [crates/forge/tests/cli/test_cmd/spec.rs](crates/forge/tests/cli/test_cmd/spec.rs)
- [crates/forge/tests/fixtures/TempoImplicitApproval.t.sol](crates/forge/tests/fixtures/TempoImplicitApproval.t.sol)
- [crates/script/src/wallet_session.rs](crates/script/src/wallet_session.rs)

</details>



Foundry provides first-class support for the **Tempo Layer-2 network**, a payment-native protocol that introduces significant architectural shifts from standard Ethereum. This integration extends across the entire Foundry suite, enabling developers to build, test, and interact with Tempo-specific primitives like Account Abstraction (AA), sponsored transactions, and TIP-20 fee tokens.

## Overview of Tempo Support

Tempo differs from Ethereum by treating accounts as smart contracts by default and introducing a multi-dimensional transaction model. Foundry integrates these features by extending the core transaction builders and providing specialized CLI subcommands.

### Key Architectural Differences
*   **Account Abstraction (AA):** Transactions can be authorized by various key types (secp256k1, P256, WebAuthn) and managed via an on-chain `AccountKeychain` [crates/cast/src/cmd/keychain.rs:35-46]().
*   **TIP-20 Fee Tokens:** Gas fees can be paid in native stablecoins (e.g., PathUSD, AlphaUSD) rather than just a single native gas asset [crates/common/src/tempo/mod.rs:64-71]().
*   **2D Nonces:** Tempo uses parallelizable nonces (nonce keys), allowing a single account to send multiple independent transaction streams [crates/cli/src/opts/tempo.rs:56-62]().
*   **Sponsored Transactions:** Transactions support a separate `fee_payer` signature, allowing third parties to cover gas costs [crates/cli/src/opts/tempo.rs:88-103]().

### System Architecture Diagram
The following diagram illustrates how Tempo-specific logic is injected into the standard Foundry transaction flow.

**Tempo Transaction Flow**
```mermaid
graph TD
    subgraph "CLI Layer (cast/forge)"
        A["SendTxArgs"] -- "detects --tempo" --> B["run_generic<TempoNetwork>"]
        B --> C["CastTxBuilder"]
    end

    subgraph "Common Logic (foundry-common)"
        C --> D["FoundryTransactionBuilder"]
        D --> E["resolve_and_set_fee_token"]
        D --> F["resolve_tempo_sponsor_signer"]
    end

    subgraph "Network Layer (tempo-alloy)"
        E --> G["TempoNetwork (Type 0x76)"]
        F --> G
        G --> H["RelayConnector"]
    end

    subgraph "Execution Layer (anvil/revm)"
        H --> I["Anvil Tempo Mode"]
        I --> J["TempoHardfork"]
        J --> K["Tempo Precompiles"]
    end
```
**Sources:** [crates/cast/src/cmd/send.rs:106-119](), [crates/common/src/tempo/mod.rs:77-86](), [crates/cli/src/opts/tempo.rs:1-9](), [crates/evm/hardforks/src/lib.rs:24-31]()

---

## Tempo Core Concepts

The integration relies on several core primitives defined in `foundry-common` and `foundry-evm`.

### TIP-20 Fee Tokens
Unlike standard chains, Tempo transactions (Type `0x76`) explicitly define a `fee_token` address. Foundry includes logic to automatically infer the correct fee token by inspecting the transaction's target or the user's on-chain settings in the `FeeManager` precompile [crates/common/src/tempo/mod.rs:99-115]().

### 2D Nonces and Lanes
Tempo allows transactions to be executed in parallel by using a `nonce_key`. Foundry supports this via the `--tempo.nonce-key` flag or a more user-friendly `--tempo.lane` system, which maps friendly names (like `deploy` or `swap`) to specific keys using a `tempo.lanes.toml` file [crates/cli/src/opts/tempo.rs:56-86]().

### Account Keychain & Session Keys
Tempo's security model uses an `AccountKeychain` precompile for managing access keys. Foundry implements "Session Keys"—temporary keys with restricted permissions (scopes and spending limits) stored locally in `~/.tempo/wallet/sessions.toml` [crates/cast/src/cmd/keychain.rs:63-67](), [crates/common/src/tempo/session.rs:1-10]().

For details on these primitives, see **[Tempo Core Concepts](#7.1)**.

---

## Tempo Tooling (cast & forge)

Foundry tools are augmented with subcommands and flags to handle Tempo's unique transaction lifecycle.

### Cast Extensions
`cast` includes several Tempo-specific subcommand groups:
*   `cast wallet session`: Manages the lifecycle of temporary access keys, including creation, authorization on-chain, and cleanup [crates/cast/src/cmd/wallet/mod.rs:35-37]().
*   `cast keychain`: Direct interface for the `AccountKeychain` precompile to inspect or modify on-chain key state [crates/cast/src/cmd/keychain.rs:68-80]().
*   `cast tip20`: Utilities for interacting with TIP-20 tokens and the `TIP20Factory` [crates/cast/src/cmd/tip20/mod.rs:1-10]().
*   `cast vaddr`: Support for TIP-1022 Virtual Addresses [crates/cast/src/cmd/vaddr/create.rs:1-10]().

### Forge & Anvil Integration
*   **Forge Script:** Supports Tempo sessions, allowing scripts to broadcast transactions using temporary session keys instead of root private keys [crates/script/src/wallet_session.rs:1-15]().
*   **Anvil:** Includes a specialized Tempo mode (`--tempo`) that initializes the environment with Tempo precompiles, TIP-20 genesis tokens (PathUSD, AlphaUSD, etc.), and enforces Tempo-specific validation rules like native value rejection [crates/anvil/tests/it/tempo.rs:1-8]().

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "CLI Command Entities"
        C1["cast wallet session"] --> E1["SessionArgs"]
        C2["cast keychain"] --> E2["KeychainSubcommand"]
        C3["cast send --tempo.*"] --> E3["TempoOpts"]
    end

    subgraph "Core Logic Entities"
        E1 --> L1["crates/common/src/tempo/session.rs"]
        E2 --> L2["crates/cast/src/cmd/keychain.rs"]
        E3 --> L3["crates/cli/src/opts/tempo.rs"]
    end

    subgraph "EVM Entities"
        L3 --> EVM1["TempoHardfork"]
        EVM1 --> EVM2["ACCOUNT_KEYCHAIN_ADDRESS"]
        EVM1 --> EVM3["TIP_FEE_MANAGER_ADDRESS"]
    end
```
**Sources:** [crates/cast/src/cmd/wallet/session.rs:1-10](), [crates/cast/src/cmd/keychain.rs:68-71](), [crates/cli/src/opts/tempo.rs:24-26](), [crates/evm/hardforks/src/lib.rs:188-197](), [crates/anvil/tests/it/tempo.rs:39-45]()

For details on CLI usage and transport layers, see **[Tempo Tooling (cast & forge)](#7.2)**.

---

## Hardfork and Network Support

Foundry treats Tempo as a first-class network type alongside Ethereum and Optimism.

| Entity | Description | Location |
| :--- | :--- | :--- |
| `FoundryHardfork::Tempo` | Enum variant for Tempo-specific hardforks (e.g., T1, T2, T3). | [crates/evm/hardforks/src/lib.rs:30]() |
| `TempoNetwork` | Alloy network implementation for Tempo's Type 0x76 transactions. | [crates/cast/src/cmd/send.rs:25-26]() |
| `TempoHardfork` | Mapping of Tempo hardforks to `revm` Spec IDs. | [crates/evm/hardforks/src/lib.rs:194]() |
| `TEMPO_PRECOMPILE_ADDRESSES` | List of addresses for Tempo's payment and identity precompiles. | [crates/anvil/tests/it/tempo.rs:32-36]() |

**Sources:** [crates/evm/hardforks/src/lib.rs:24-31](), [crates/cast/src/cmd/send.rs:106-119](), [crates/anvil/tests/it/tempo.rs:32-36]()

---

