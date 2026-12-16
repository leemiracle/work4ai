<!-- source: DeepWiki mcp.deepwiki.com · repo juspay/hyperswitch · page 10 Security & Data Protection · fetched 2026-11-17 -->

# Security & Data Protection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_models/src/payment_methods.rs](crates/api_models/src/payment_methods.rs)
- [crates/diesel_models/src/payment_method.rs](crates/diesel_models/src/payment_method.rs)
- [crates/hyperswitch_domain_models/src/payment_methods.rs](crates/hyperswitch_domain_models/src/payment_methods.rs)
- [crates/payment_methods/src/core/migration.rs](crates/payment_methods/src/core/migration.rs)
- [crates/router/src/core/payment_methods.rs](crates/router/src/core/payment_methods.rs)
- [crates/router/src/core/payment_methods/cards.rs](crates/router/src/core/payment_methods/cards.rs)
- [crates/router/src/core/payment_methods/migration.rs](crates/router/src/core/payment_methods/migration.rs)
- [crates/router/src/core/payment_methods/transformers.rs](crates/router/src/core/payment_methods/transformers.rs)
- [crates/router/src/core/payment_methods/vault.rs](crates/router/src/core/payment_methods/vault.rs)
- [crates/router/src/core/payments/tokenization.rs](crates/router/src/core/payments/tokenization.rs)
- [crates/router/src/core/payouts/helpers.rs](crates/router/src/core/payouts/helpers.rs)
- [crates/router/src/routes/payment_methods.rs](crates/router/src/routes/payment_methods.rs)
- [crates/router/src/services/authentication.rs](crates/router/src/services/authentication.rs)
- [crates/router/src/types/api/payment_methods.rs](crates/router/src/types/api/payment_methods.rs)

</details>



## Purpose and Scope

This page provides a high-level overview of HyperSwitch's security and data protection mechanisms. It covers the primary security features including payment method vaulting, network tokenization, connector access token management, 3DS authentication integration, and fraud prevention controls. Detailed technical documentation and implementation specifics are delegated to the respective child pages.

The scope includes:

- Vaulting and locker integration for secure payment method data storage.
- Network tokenization flow and management of network token identifiers.
- Connector access token caching and refresh mechanisms.
- 3DS authentication workflows via the Unified Authentication Service.
- Blocklist and card testing guard for fraud prevention.
- Encryption strategies including field-level encryption and secure communication.

For authentication and authorization details like API keys and JWTs, please refer to [Authentication & Authorization](#4.2), and for encryption in data storage, see [Encryption & Key Management](#5.5).

---

## System Overview

HyperSwitch implements a multi-layered security architecture combining vaults (internal and external), network tokenization, encryption, and access control. Sensitive payment data is protected through tokenization and encrypted storage, minimizing PCI DSS scope. Connectors interact securely via access tokens and encrypted payloads, and all critical operations respect proper authorization and authentication checks.

### Security Architecture & Code Entities

```mermaid
graph TB
    subgraph "CodeEntitySpace_Security"
        VaultCore["Vault Implementation: crates/router/src/core/payment_methods/vault.rs"] --> VaultableTrait["Trait: Vaultable"]
        TokenizationCore["Tokenization Module: crates/router/src/core/payments/tokenization.rs"] --> SaveInLocker["Function: save_in_locker"]
        DomainModels["Domain Models: crates/hyperswitch_domain_models/src/payment_methods.rs"] --> PaymentMethodStruct["Struct: PaymentMethod"]
        Transformers["Transformers: crates/router/src/core/payment_methods/transformers.rs"] --> StoreLockerReq["Struct: StoreLockerReq"]
        AuthModule["Authentication: crates/router/src/services/authentication.rs"] --> AuthTypeEnum["Enum: AuthenticationType"]
    end

    subgraph "NaturalLanguageSpace"
        Vaulting["Payment Method Vaulting"] --> VaultCore
        NetworkTokens["Network Tokenization Flow"] --> TokenizationCore
        FieldEncryption["Field-Level Encryption"] --> DomainModels
        SecurePayloads["Payload Transformation"] --> Transformers
    end
```

Sources:  
[crates/router/src/core/payment_methods/vault.rs:1-86]()  
[crates/router/src/core/payments/tokenization.rs:121-158]()  
[crates/hyperswitch_domain_models/src/payment_methods.rs:57-161]()  
[crates/router/src/core/payment_methods/transformers.rs:100-115]()  
[crates/router/src/services/authentication.rs:147-206]()

---

## Vault & Locker Integration

### Vault Architecture

HyperSwitch supports two main vaulting strategies to securely store payment method data:

| Vault Type       | Implementation                     | Use Case                              | Configured By                                 |
|------------------|----------------------------------|-------------------------------------|----------------------------------------------|
| **Internal Vault** | Basilisk Vault (Card Locker)     | Default secure storage inside HyperSwitch | `ExternalVaultDetails::Skip` [crates/router/src/core/payments/tokenization.rs:147-157]() |
| **External Vault** | External Vault Proxy (Connector Vault) | Third-party vaulting for connectors like Stripe, Adyen | `ExternalVaultDetails::ExternalVaultEnabled` [crates/router/src/core/payments/tokenization.rs:135-146]() |

The `save_in_locker` function delegates storage responsibility to the appropriate vault implementation based on the business profile's vault configuration [crates/router/src/core/payments/tokenization.rs:121-158]().

### Vaultable Trait

The `Vaultable` trait abstracts data types that can be stored in vaults. It decomposes sensitive data into two JSON blobs (`value1` and `value2`), separating core payment data from sensitive secrets like CVV.

For example, `domain::Card` implements `Vaultable` by encoding card information (e.g. number, expiry, nickname) in `value1`, and sensitive details (e.g. CVV, fingerprint) in `value2` [crates/router/src/core/payment_methods/vault.rs:71-130]().

This design enables secure and flexible storage in vaults while supporting different vault implementations.

For detailed design and implementation, see [Vault & Locker Integration](#10.1).

Sources:  
[crates/router/src/core/payments/tokenization.rs:121-158]()  
[crates/router/src/core/payment_methods/vault.rs:71-130]()

---

## Network Tokenization

Network tokenization enhances security by substituting Primary Account Numbers (PANs) with network-issued tokens (NTIDs, PARs). HyperSwitch manages the lifecycle of network tokens, including associations with payment methods and asynchronous webhook handling.

- Network token details are saved in the `CallbackMapper` database table to correlate webhook events from card networks [crates/router/src/core/payments/tokenization.rs:58-89]().
- Eligibility checks for network tokenization are exposed by API routes such as `get_pm_nt_eligibility_api` [crates/router/src/routes/payment_methods.rs:189-202]().

### Network Token Entities & Code Mapping

```mermaid
graph TD
    subgraph "CodeEntitySpace_Tokenization"
        PaymentMethodModel["Struct: PaymentMethod (crates/hyperswitch_domain_models/src/payment_methods.rs)"] --> NTFields["Fields: network_token_payment_method_data, network_token_locker_id"]
        TokenizationLogic["Function: save_network_token_details_in_nt_mapper (crates/router/src/core/payments/tokenization.rs)"] --> CallbackMapper["Table: CallbackMapperData::NetworkTokenWebhook"]
        CardRoute["Route: get_pm_nt_eligibility_api (crates/router/src/routes/payment_methods.rs)"] --> EligibilityCheck["Eligibility Verification"]
    end
```

For implementation details, see [Network Tokenization](#10.2).

Sources:  
[crates/hyperswitch_domain_models/src/payment_methods.rs:57-101]()  
[crates/router/src/routes/payment_methods.rs:189-202]()  
[crates/router/src/core/payments/tokenization.rs:58-89]()

---

## Access Token Management

Connector integrations often require OAuth access tokens for authentication. HyperSwitch manages the caching, refreshing, and proxying of these tokens to optimize connector interactions.

- Access token management is implemented in the `core/payment_methods/access_token.rs` module [crates/router/src/core/payment_methods.rs:2]().
- Token management supports both payment and payout APIs, ensuring secure storage and timely refresh [crates/router/src/core/payment_methods/vault.rs:33]().

For comprehensive details and usage scenarios, consult [Access Token Management](#10.3).

Sources:  
[crates/router/src/core/payment_methods/access_token.rs:1-50]()  
[crates/router/src/core/payment_methods.rs:2]()  
[crates/router/src/core/payment_methods/vault.rs:33]()

---

## 3DS Authentication

HyperSwitch includes a unified 3D Secure (3DS) authentication mechanism called the Unified Authentication Service (UAS):

- UAS harmonizes interactions with multiple external 3DS providers such as ClickToPay and Netcetera.
- The `pm_auth` module integrates 3DS specific logic, storing challenge data, browser info, and session identifiers within the payment method auth flow [crates/router/src/core/payment_methods.rs:77-78]().
- This unified approach streamlines cardholder authentication handling and supports risk management.

For a detailed walkthrough of 3DS flows and service integrations, see [3DS Authentication](#10.4).

Sources:  
[crates/router/src/core/payment_methods.rs:77-78]()  
[crates/router/src/core/payment_methods/cards.rs:20-40]()

---

## Blocklist & Card Testing Guard

To mitigate fraud and card testing attacks, HyperSwitch provides a blocklist system coupled with card testing guard features:

- Merchants can block cards using `locker_fingerprint_id`, a secure fingerprinting identifier that avoids storing sensitive PAN data directly [crates/router/src/core/payment_methods/cards.rs:146-150]().
- Blocking applies during processing and vaulting of payment methods, preventing usage of risky or test cards.
- The Card Testing Guard subsystem alerts and optionally blocks suspicious card usage based on merchant-configurable criteria.

For in-depth coverage, including blocking lifecycle and batch job processes, see [Blocklist & Card Testing Guard](#10.5).

Sources:  
[crates/router/src/core/payment_methods/cards.rs:146-150]()  
[crates/router/src/core/payment_methods/transformers.rs:193-205]()  
[crates/hyperswitch_domain_models/src/payment_methods.rs:100-110]()

---

## Encryption & Data Protection

### Field-Level Encryption

Sensitive data fields in payment method models leverage field-level encryption to secure data at rest:

- The `Encryptable` trait wraps sensitive fields, encrypting their contents transparently using AES-GCM 256-bit (`GcmAes256`) encryption.
- Encrypted fields include payment method data, billing addresses, customer details, and network token data.
- Encryption macros are used in domain models, ensuring seamless encryption/decryption during persistence and retrieval.

| Entity           | Field                                | Encryption Type & Notes                                                             |
|------------------|------------------------------------|------------------------------------------------------------------------------------|
| `PaymentMethod`   | `payment_method_data`               | `OptionalEncryptableValue`(v1), `Encryptable<PaymentMethodsData>`(v2)               |
|                  | `customer_details`                  | `OptionalEncryptableValue`(v1), `Encryptable<CustomerDocumentDetails>`(v2)         |
|                  | `payment_method_billing_address`   | `OptionalEncryptableValue`(v1), `Encryptable<Address>`(v2)                         |
|                  | `network_token_payment_method_data`| `OptionalEncryptableValue`(v1), `Encryptable<PaymentMethodsData>`(v2)              |

This consistent encryption approach supports secure PCI compliance and data confidentiality.

### JWE / JWS Communication

Secure communication with vault services and connectors often leverages JSON Web Encryption (JWE) and JSON Web Signature (JWS):

- The utility `create_encrypted_data` prepares encrypted request payloads following JWE specifications before sending to external vaults [crates/router/src/core/payment_methods/transformers.rs:50-56]().
- This provides confidentiality and integrity across network boundaries.

Sources:  
[crates/hyperswitch_domain_models/src/payment_methods.rs:57-161]()  
[crates/router/src/core/payment_methods/vault.rs:1-12]()  
[crates/router/src/core/payment_methods/transformers.rs:30-60]()

---

## Child Pages

For in-depth implementation details, architecture, and usage instructions, please see the following child pages:

- [Vault & Locker Integration](#10.1) — Details on payment method vaulting, locker types, and vault proxy integration.
- [Network Tokenization](#10.2) — Documentation of network tokenization flows, NTID/PAR management, and network token lifecycle.
- [Access Token Management](#10.3) — Coverage of caching, refreshing, and handling connector access tokens and UCS tokens.
- [3DS Authentication](#10.4) — Detailed 3D Secure flows, external authentication services, and UAS integration.
- [Blocklist & Card Testing Guard](#10.5) — Explanation of the blocklist system, fingerprint blocking, and fraud guard batch jobs.

---

