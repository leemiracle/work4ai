<!-- source: DeepWiki mcp.deepwiki.com · repo foundry-rs/foundry · page 6 Wallet & Signer Infrastructure · fetched 2026-11-19 -->

# Wallet & Signer Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [crates/forge/src/cmd/create.rs](crates/forge/src/cmd/create.rs)
- [crates/forge/tests/cli/create.rs](crates/forge/tests/cli/create.rs)

</details>



Foundry provides a robust and unified infrastructure for managing Ethereum accounts and signing transactions. This subsystem abstracts the complexities of interacting with diverse key management solutions—ranging from local private keys and encrypted keystores to hardware wallets, cloud-based Key Management Services (KMS), and specialized smart account systems like Tempo.

The infrastructure is designed to be highly flexible, supporting single-signer workflows (typical of `cast send`) and complex multi-signer scenarios (common in `forge script` broadcasts).

## System Architecture

The core of the infrastructure is the `WalletSigner` enum, which acts as a universal interface for all supported signing methods. For operations requiring multiple distinct accounts, the `MultiWallet` container aggregates these signers, allowing the system to resolve the correct signer based on a transaction's `from` address.

### Core Entity Mapping

The following diagram illustrates how high-level wallet concepts map to specific code entities within the Foundry workspace.

**Wallet Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        PK["Private Key"]
        KS["Keystore File"]
        HW["Hardware Wallet"]
        Cloud["Cloud KMS"]
        Web["Browser Wallet"]
        Tempo["Tempo Smart Account"]
    end

    subgraph "Code Entity Space"
        WS["WalletSigner (Enum)"]
        MW["MultiWallet (Struct)"]
        WOpts["WalletOpts (Struct)"]
        BWO["BrowserWalletOpts (Struct)"]
        KE["KeyEntry (Tempo Struct)"]
        SE["SessionEntry (Tempo Struct)"]
        
        WS -- "variant" --> PKS["PrivateKeySigner"]
        WS -- "variant" --> LS["LedgerSigner"]
        WS -- "variant" --> TS["TrezorSigner"]
        WS -- "variant" --> AS["AwsSigner"]
        
        MW -- "contains" --> WS
        WOpts -- "produces" --> WS
        BWO -- "produces" --> BWS["BrowserSigner"]
        KE -- "maps to" --> WS
        SE -- "contains" --> SKM["SessionKeyMaterial"]
    end

    PK -.-> PKS
    KS -.-> PKS
    HW -.-> LS
    HW -.-> TS
    Cloud -.-> AS
    Web -.-> BWS
    Tempo -.-> KE
    Tempo -.-> SE
```
Sources: [crates/cast/src/cmd/wallet/mod.rs:21-21](), [crates/common/src/tempo/keystore.rs:56-85](), [crates/common/src/tempo/session.rs:117-141](), [crates/cast/src/tx.rs:23-23]()

## Wallet Types & Signers

Foundry supports a wide array of signing backends. These are unified under the `WalletSigner` enum, which implements the `alloy_signer::Signer` trait.

*   **Local Signers**: Includes raw private keys, BIP39 mnemonics, and encrypted JSON keystores. The `cast wallet` command provides utilities for creating new keys [crates/cast/src/cmd/wallet/mod.rs:43-71](), deriving accounts from mnemonics [crates/cast/src/cmd/wallet/mod.rs:106-118](), and generating vanity addresses [crates/cast/src/cmd/wallet/mod.rs:89-91]().
*   **Hardware Wallets**: Native support for Ledger and Trezor devices via HID, often configured via `WalletOpts` [crates/cast/src/tx.rs:23-23]().
*   **Cloud KMS**: Support for AWS KMS, Google Cloud KMS, and Turnkey for enterprise-grade key management.
*   **Tempo Signers**: Specialized support for the Tempo network, including `KeyEntry` for smart account access keys [crates/common/src/tempo/keystore.rs:56-85]() and temporary session keys managed via `SessionEntry` [crates/common/src/tempo/session.rs:117-141]().

Configuration for these signers is typically handled via `WalletOpts`, which parses CLI arguments into the appropriate signer configuration [crates/cast/src/cmd/wallet/mod.rs:101-101]().

For details, see [Wallet Types & Signers](#6.1).

Sources: [crates/cast/src/cmd/wallet/mod.rs:39-152](), [crates/common/src/tempo/keystore.rs:26-42](), [crates/common/src/tempo/session.rs:23-31](), [crates/cast/src/tx.rs:28-58]()

## Multi-Wallet & Broadcast Signing

In complex scenarios, such as `forge script`, multiple signers may be required to execute different parts of a script. The `MultiWallet` struct serves as a registry for these signers.

### Signing Flow

When a transaction needs to be signed (e.g., during a `broadcast` or `cast send`), the system resolves the sender using `SenderKind` [crates/cast/src/tx.rs:110-118](). If a signer is available, it is used to sign the transaction request before submission via `CastTxSender` [crates/cast/src/tx.rs:212-220]().

For Tempo-specific transactions, the system can also resolve signers from a local `keys.toml` file [crates/common/src/tempo/keystore.rs:140-149]() or use a live session identified by a `session_id` [crates/cli/src/opts/tempo.rs:26-32]().

**Multi-Wallet Resolution Flow**
```mermaid
sequenceDiagram
    participant B as Broadcast/Send Logic
    participant MW as MultiWallet
    participant TR as TempoRegistry
    participant WS as WalletSigner
    
    B->>MW: resolve_signer(from_address)
    Note over MW: Check CLI-provided signers
    MW-->>B: Option<WalletSigner>
    
    alt Signer Not Found in MultiWallet
        B->>TR: read_tempo_keys_file()
        TR-->>B: KeysFile
        B->>B: Find KeyEntry for address
        B->>WS: create_from_key_entry()
    end
    
    B->>WS: sign_transaction(tx)
    WS-->>B: Signature
```

For details, see [Multi-Wallet & Broadcast Signing](#6.2).

Sources: [crates/cast/src/tx.rs:121-155](), [crates/common/src/tempo/keystore.rs:168-180](), [crates/cast/src/cmd/send.rs:112-119](), [crates/cli/src/opts/tempo.rs:26-32]()

## Implementation Details

The wallet infrastructure heavily leverages the `alloy-rs` ecosystem for low-level cryptographic operations and trait definitions, such as `EthereumWallet` [crates/cast/src/cmd/send.rs:6-6]().

| Component | Responsibility | Key Files |
| :--- | :--- | :--- |
| **WalletSigner** | Unified enum for all signing backends. | `foundry-wallets` crate |
| **MultiWallet** | Manages a collection of signers for multi-account scripts. | `foundry-wallets` crate |
| **WalletOpts** | CLI argument parsing for single-signer commands. | `crates/foundry-wallets/src/opts.rs` |
| **Tempo Keystore** | Manages smart account access keys in `keys.toml`. | [crates/common/src/tempo/keystore.rs]() |
| **Session Registry** | Lifecycle management for temporary session keys in `sessions.toml`. | [crates/common/src/tempo/session.rs]() |
| **CastTxBuilder** | Orchestrates transaction construction and sender resolution. | [crates/cast/src/tx.rs]() |

Sources: [crates/cast/src/cmd/wallet/mod.rs:38-40](), [crates/common/src/tempo/mod.rs:21-32](), [crates/cast/src/tx.rs:195-210](), [crates/common/src/tempo/session.rs:15-18]()

---

