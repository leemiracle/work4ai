<!-- source: DeepWiki mcp.deepwiki.com · repo osaurus-ai/osaurus · page 13 Security and Identity · fetched 2026-11-16 -->

# Security and Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Packages/OsaurusCore/Identity/APIKeyManager.swift](Packages/OsaurusCore/Identity/APIKeyManager.swift)
- [Packages/OsaurusCore/Identity/APIKeyValidator.swift](Packages/OsaurusCore/Identity/APIKeyValidator.swift)
- [Packages/OsaurusCore/Identity/IdentityModels.swift](Packages/OsaurusCore/Identity/IdentityModels.swift)
- [Packages/OsaurusCore/Identity/MasterKey.swift](Packages/OsaurusCore/Identity/MasterKey.swift)
- [Packages/OsaurusCore/Identity/MasterMnemonicStore.swift](Packages/OsaurusCore/Identity/MasterMnemonicStore.swift)
- [Packages/OsaurusCore/Identity/OsaurusIdentity.swift](Packages/OsaurusCore/Identity/OsaurusIdentity.swift)
- [Packages/OsaurusCore/Identity/RecoveryManager.swift](Packages/OsaurusCore/Identity/RecoveryManager.swift)
- [Packages/OsaurusCore/Views/Identity/RecoverFromMnemonicSheet.swift](Packages/OsaurusCore/Views/Identity/RecoverFromMnemonicSheet.swift)
- [docs/IDENTITY.md](docs/IDENTITY.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the security and identity architecture in Osaurus, a decentralized macOS AI edge runtime. Osaurus implements a cryptographic identity system where every participant—human, agent, and device—is identified by a unique `secp256k1` address [docs/IDENTITY.md:1-5](). This architecture enables verifiable authority and secure communication without depending on a central runtime server. The security model is reinforced by hardware-bound device attestation, an on-device privacy filter for scrubbing sensitive information before outbound transmission, and an end-to-end encrypted secure channel infrastructure [docs/IDENTITY.md:27-32]().

As a parent wiki page, this document summarizes the major sub-systems. For detailed technical specifications, implementation internals, and code-level walkthroughs, refer to the respective child pages:
- [Cryptographic Identity and Access Keys](#13.1)
- [Privacy Filter](#13.2)
- [Secure Channel and Channel Security](#13.3)

---

## Cryptographic Identity and Access Keys

The Osaurus identity system is structured as a three-tier cryptographic hierarchy comprising the **Master Address** (Human), **Agent Addresses**, and **Device IDs** [docs/IDENTITY.md:43-54](). 

- **Master Identity**: A root `secp256k1` key generated via `SecRandomCopyBytes` and stored securely in the iCloud Keychain [Packages/OsaurusCore/Identity/MasterKey.swift:13-42](). It is backed up by a 24-word BIP39 mnemonic stored via `MasterMnemonicStore` [Packages/OsaurusCore/Identity/MasterMnemonicStore.swift:21-53]() and [Packages/OsaurusCore/Identity/OsaurusIdentity.swift:26-44](). The `MasterKey` also handles dual-write operations to ensure the key is available across different keychain groups [Packages/OsaurusCore/Identity/MasterKey.swift:100-119]().
- **Agent Keys**: Deterministic child keys derived from the master using HMAC-SHA512 with domain separation (`osaurus-agent-v1`) [docs/IDENTITY.md:85-88](). These keys are re-derived on demand and gated behind biometric authentication via `LAContext` [Packages/OsaurusCore/Identity/APIKeyManager.swift:49-65]().
- **Access Keys (`osk-v1`)**: Portable, scoped tokens used for API authentication. They are signed by an agent or master address and include a nonce for revocation tracking managed by `APIKeyManager` [Packages/OsaurusCore/Identity/APIKeyManager.swift:13-119](). The `APIKeyValidator` is responsible for validating these keys, checking for issuer, audience, whitelist, and revocation status [Packages/OsaurusCore/Identity/APIKeyValidator.swift:66-127]().
- **Recovery**: The `RecoveryManager` generates one-time recovery codes for identity creation [Packages/OsaurusCore/Identity/RecoveryManager.swift:12-20](). The `RecoverFromMnemonicSheet` UI facilitates restoring an identity from a 24-word BIP39 phrase [Packages/OsaurusCore/Views/Identity/RecoverFromMnemonicSheet.swift:23-33]().
- **Health and Drift**: The `IdentityHealthCheck` subsystem detects drift between the installed master key and persisted agent/access key derivatives when keys are rotated or restored [Packages/OsaurusCore/Identity/IdentityHealthCheck.swift:5-15]().

For details, see [Cryptographic Identity and Access Keys](#13.1).

### Identity Flow and Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        ["User Identity"]
        ["Agent Identity"]
        ["Portable Token osk-v1"]
        ["Recovery Phrase"]
    end

    subgraph "Code Entity Space"
        direction TB
        MasterKey
        OsaurusIdentity
        AgentKey
        APIKeyManager
        APIKeyValidator
        RecoveryManager
        RecoverFromMnemonicSheet
        
        subgraph "Storage Mechanisms"
            KeychainService["iCloud Keychain (MasterKey.service)"]
            MasterMnemonicStore
            AgentModel["Agent Model (agentAddress)"]
            RevocationStore
        end
    end

    ["User Identity"] --> OsaurusIdentity
    OsaurusIdentity --> MasterKey
    MasterKey -- "Stores in" --> KeychainService
    OsaurusIdentity -- "Generates" --> RecoveryManager
    RecoveryManager -- "Provides" --> ["Recovery Phrase"]
    ["Recovery Phrase"] -- "Stores in" --> MasterMnemonicStore
    MasterMnemonicStore -- "Loads from" --> RecoverFromMnemonicSheet
    RecoverFromMnemonicSheet -- "Restores via" --> OsaurusIdentity

    ["Agent Identity"] --> AgentKey
    AgentKey -- "Derives from" --> MasterKey
    AgentKey -- "Persists Address" --> AgentModel
    
    ["Portable Token osk-v1"] --> APIKeyManager
    APIKeyManager -- "Signs with" --> MasterKey
    APIKeyManager -- "Signs with" --> AgentKey
    APIKeyManager -- "Manages" --> RevocationStore
    APIKeyValidator -- "Validates" --> APIKeyManager
    APIKeyValidator -- "Checks" --> RevocationStore
    APIKeyValidator -- "Checks" --> AgentModel
```
Sources: [Packages/OsaurusCore/Identity/OsaurusIdentity.swift:5-12](), [docs/IDENTITY.md:43-54](), [Packages/OsaurusCore/Identity/APIKeyManager.swift:33-37](), [Packages/OsaurusCore/Identity/MasterMnemonicStore.swift:21-31](), [Packages/OsaurusCore/Identity/MasterKey.swift:100-119](), [Packages/OsaurusCore/Identity/APIKeyValidator.swift:66-127](), [Packages/OsaurusCore/Identity/RecoveryManager.swift:12-20](), [Packages/OsaurusCore/Views/Identity/RecoverFromMnemonicSheet.swift:23-33]().

---

## Privacy Filter

The Privacy Filter is an on-device subsystem that intercepts outbound requests to remote providers to prevent the leakage of PII (Personally Identifiable Information) and sensitive secrets. It employs a hybrid detection strategy combining deterministic regular expression matching (`RegexEntityDetector`) with on-device machine learning classifiers (`RampartPrivacyDetector`) [docs/IDENTITY.md:27-32]().

The pipeline operates on a **fail-closed** architecture: if leaked entities are detected post-scrub, requests are intercepted and blocked [docs/IDENTITY.md:27-32](). Redacted entities are replaced with stable placeholders governed by a `RedactionMap`, while streaming unscrubbers restore original payloads in incoming responses for UI presentation [docs/IDENTITY.md:27-32]().

For details, see [Privacy Filter](#13.2).

### Privacy Filtering Pipeline

```mermaid
graph LR
    subgraph "Natural Language Space"
        RawMessage["Raw User Message"]
    end

    subgraph "Code Entity Space"
        PrivacyFilterEngine["PrivacyFilterEngine"]
        PrivacyFilterPipeline["PrivacyFilterPipeline"]
        RegexEntityDetector["RegexEntityDetector"]
        RampartPrivacyDetector["RampartPrivacyDetector"]
        RedactionMap["RedactionMap"]
        MessageScrubbing["MessageScrubbing"]
    end

    subgraph "Network Space"
        ScrubbedMessage["Scrubbed Message"]
        RemoteProviderService["RemoteProviderService"]
    end

    RawMessage --> PrivacyFilterEngine
    PrivacyFilterEngine --> PrivacyFilterPipeline
    PrivacyFilterPipeline --> RegexEntityDetector
    PrivacyFilterPipeline --> RampartPrivacyDetector
    PrivacyFilterPipeline --> MessageScrubbing
    MessageScrubbing -- "Uses" --> RedactionMap
    MessageScrubbing --> ScrubbedMessage
    ScrubbedMessage --> RemoteProviderService
```
Sources: [docs/IDENTITY.md:27-32]().

---

## Secure Channel and Channel Security

Osaurus provides provider-neutral security for remote agent communication and end-to-end encryption (E2EE) [docs/IDENTITY.md:3-5](). 

- **Secure Channel**: An E2EE system utilizing signed-ephemeral X25519 handshakes and ChaCha20-Poly1305 data sealing to guarantee forward secrecy [docs/SECURITY.md:39]().
- **Anti-Replay**: Replay attacks are mitigated using sliding sequence windows and `ChannelReplayNonceStore` [docs/SECURITY.md:39]().
- **Device Attestation**: Request signing integrates a hardware-bound device assertion via Apple App Attest, ensuring operations originate from verified Secure Enclave credentials [Packages/OsaurusCore/Identity/OsaurusIdentity.swift:97-99]().
- **Relay Infrastructure**: WebSocket tunnels managed by `RelayTunnelManager` handle external agent routing and proxy health verification [Packages/OsaurusCore/Networking/RelayTunnelManager.swift:5-8]().

For details, see [Secure Channel and Channel Security](#13.3).

### Security Mechanism Summary

| Feature | Mechanism | Code Reference |
| :--- | :--- | :--- |
| **At-Rest Storage** | iCloud Keychain with dual-write replication | [Packages/OsaurusCore/Identity/MasterKey.swift:84-119]() |
| **Request Integrity** | Two-layer signing (`secp256k1` + App Attest) | [Packages/OsaurusCore/Identity/OsaurusIdentity.swift:97-99]() |
| **Key Revocation** | Counter-based tracking in `RevocationStore` | [Packages/OsaurusCore/Identity/APIKeyManager.swift:125-152]() |
| **Device Attestation** | Secure Enclave P-256 via `DeviceKey.ensureAttested()` | [Packages/OsaurusCore/Identity/OsaurusIdentity.swift:96-99]() |
| **Identity Health** | Pure drift diagnosis via `IdentityHealthCheck` | [Packages/OsaurusCore/Identity/IdentityHealthCheck.swift:56-75]() |

Sources: [Packages/OsaurusCore/Identity/MasterKey.swift:84-119](), [Packages/OsaurusCore/Identity/OsaurusIdentity.swift:96-99](), [Packages/OsaurusCore/Identity/APIKeyManager.swift:125-152](), [Packages/OsaurusCore/Identity/IdentityHealthCheck.swift:56-75]().

---

