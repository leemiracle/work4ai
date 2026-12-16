<!-- source: DeepWiki mcp.deepwiki.com · repo activemerchant/active_merchant · page 6 Advanced Features · fetched 2026-11-17 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/elavon.rb](lib/active_merchant/billing/gateways/elavon.rb)
- [lib/active_merchant/billing/gateways/secure_pay_au.rb](lib/active_merchant/billing/gateways/secure_pay_au.rb)
- [lib/active_merchant/billing/gateways/simetrik.rb](lib/active_merchant/billing/gateways/simetrik.rb)
- [lib/active_merchant/billing/gateways/stripe.rb](lib/active_merchant/billing/gateways/stripe.rb)
- [lib/active_merchant/billing/gateways/stripe_payment_intents.rb](lib/active_merchant/billing/gateways/stripe_payment_intents.rb)
- [lib/active_merchant/billing/gateways/viaklix.rb](lib/active_merchant/billing/gateways/viaklix.rb)
- [lib/active_merchant/billing/network_tokenization_credit_card.rb](lib/active_merchant/billing/network_tokenization_credit_card.rb)
- [test/remote/gateways/remote_elavon_test.rb](test/remote/gateways/remote_elavon_test.rb)
- [test/remote/gateways/remote_secure_pay_au_test.rb](test/remote/gateways/remote_secure_pay_au_test.rb)
- [test/remote/gateways/remote_simetrik_test.rb](test/remote/gateways/remote_simetrik_test.rb)
- [test/remote/gateways/remote_stripe_3ds_test.rb](test/remote/gateways/remote_stripe_3ds_test.rb)
- [test/remote/gateways/remote_stripe_payment_intents_test.rb](test/remote/gateways/remote_stripe_payment_intents_test.rb)
- [test/remote/gateways/remote_stripe_test.rb](test/remote/gateways/remote_stripe_test.rb)
- [test/remote/gateways/remote_viaklix_test.rb](test/remote/gateways/remote_viaklix_test.rb)
- [test/test_helper.rb](test/test_helper.rb)
- [test/unit/gateways/elavon_test.rb](test/unit/gateways/elavon_test.rb)
- [test/unit/gateways/secure_pay_au_test.rb](test/unit/gateways/secure_pay_au_test.rb)
- [test/unit/gateways/simetrik_test.rb](test/unit/gateways/simetrik_test.rb)
- [test/unit/gateways/stripe_payment_intents_test.rb](test/unit/gateways/stripe_payment_intents_test.rb)
- [test/unit/gateways/stripe_test.rb](test/unit/gateways/stripe_test.rb)
- [test/unit/gateways/viaklix_test.rb](test/unit/gateways/viaklix_test.rb)
- [test/unit/network_tokenization_credit_card_test.rb](test/unit/network_tokenization_credit_card_test.rb)

</details>



This document covers the advanced payment processing features and security implementations available in Active Merchant. These features enable merchants to handle complex payment scenarios including mobile wallets, enhanced authentication, recurring payments, and B2B transaction processing.

For basic payment operations, see [Core Architecture](#3). For gateway-specific implementations, see [Major Payment Gateways](#4).

## Overview of Advanced Payment Capabilities

Active Merchant provides sophisticated payment processing features that go beyond simple credit card transactions. These advanced capabilities include support for modern payment methods, enhanced security protocols, and enterprise-level transaction processing.

```mermaid
graph TB
    subgraph "Advanced Payment Methods"
        NetworkToken["NetworkTokenizationCreditCard"]
        ApplePay["Apple Pay"]
        GooglePay["Google Pay"]
        EMV["EMV Chip Data"]
        TrackData["Magnetic Stripe"]
    end
    
    subgraph "Security & Authentication"
        ThreeDS["3D Secure 1.0/2.0"]
        Cryptogram["Payment Cryptograms"]
        ECI["ECI Values"]
        ExternalAuth["External Auth Data"]
    end
    
    subgraph "Transaction Management"
        StoredCreds["Stored Credentials"]
        NetworkTxnId["Network Transaction ID"]
        RecurringPayments["Recurring Payments"]
        MIT["Merchant Initiated Transactions"]
    end
    
    subgraph "Enterprise Features"
        Level3["Level 2/3 Data"]
        LineItems["Line Item Details"]
        TaxProcessing["Tax Calculation"]
        B2BData["B2B Transaction Data"]
    end
    
    NetworkToken --> Cryptogram
    ApplePay --> NetworkToken
    GooglePay --> NetworkToken
    
    ThreeDS --> ExternalAuth
    StoredCreds --> NetworkTxnId
    RecurringPayments --> MIT
    
    Level3 --> LineItems
    Level3 --> TaxProcessing
```

**Payment Method Type Detection Flow**

```mermaid
flowchart TD
    PaymentMethod["Payment Method Input"] --> IsString{"Is String?"}
    IsString -->|Yes| Token["Token/Stored ID"]
    IsString -->|No| IsNetworkToken{"NetworkTokenizationCreditCard?"}
    
    IsNetworkToken -->|Yes| CheckSource{"Check source attribute"}
    IsNetworkToken -->|No| RegularCard["Regular CreditCard"]
    
    CheckSource --> ApplePayFlow["source == :apple_pay"]
    CheckSource --> GooglePayFlow["source == :google_pay"]
    CheckSource --> NetworkTokenFlow["source == :network_token"]
    CheckSource --> AndroidPayFlow["source == :android_pay"]
    
    ApplePayFlow --> WalletProcessing["Mobile Wallet Processing"]
    GooglePayFlow --> WalletProcessing
    AndroidPayFlow --> WalletProcessing
    NetworkTokenFlow --> TokenProcessing["Network Token Processing"]
    
    RegularCard --> EMVCheck{"Has EMV data?"}
    EMVCheck -->|Yes| EMVProcessing["EMV Processing"]
    EMVCheck -->|No| TrackCheck{"Has track data?"}
    TrackCheck -->|Yes| MagStripeProcessing["Magnetic Stripe Processing"]
    TrackCheck -->|No| ManualEntry["Manual Entry Processing"]
```

Sources: [lib/active_merchant/billing/network_tokenization_credit_card.rb:1-51](), [lib/active_merchant/billing/gateways/stripe.rb:451-498](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:514-525]()

## Network Tokenization & Mobile Wallets

Network tokenization replaces sensitive card data with cryptographically secure tokens, enabling secure mobile payments and reducing PCI compliance scope. Active Merchant supports multiple tokenization sources through the `NetworkTokenizationCreditCard` class.

### Core Tokenization Implementation

The `NetworkTokenizationCreditCard` class extends the base `CreditCard` class with additional fields required for tokenized payments:

**Key Attributes:**
- `payment_cryptogram`: Cryptographic proof of payment authorization
- `eci`: Electronic Commerce Indicator for transaction security level
- `transaction_id`: Unique transaction identifier
- `source`: Token source (`:apple_pay`, `:google_pay`, `:android_pay`, `:network_token`)
- `payment_data`: Encrypted payment data for mobile wallets

```mermaid
classDiagram
    class CreditCard {
        +String number
        +Integer month
        +Integer year
        +String verification_value
        +String brand
    }
    
    class NetworkTokenizationCreditCard {
        +String payment_cryptogram
        +String eci
        +String transaction_id
        +Hash metadata
        +Hash payment_data
        +Symbol source
        +network_token?()
        +mobile_wallet?()
        +encrypted_wallet?()
    }
    
    CreditCard <|-- NetworkTokenizationCreditCard
    
    class StripeGateway {
        +supports_network_tokenization?()
        +add_creditcard()
        +tokenize_apple_google()
    }
    
    class StripePaymentIntentsGateway {
        +digital_wallet_payment_method?()
        +new_apple_google_pay_flow()
        +add_network_token_data()
    }
    
    NetworkTokenizationCreditCard --> StripeGateway
    NetworkTokenizationCreditCard --> StripePaymentIntentsGateway
```

### Mobile Wallet Processing

Mobile wallets (Apple Pay, Google Pay) require special handling for cryptogram data and wallet-specific parameters:

**Apple Pay Processing:**
```mermaid
sequenceDiagram
    participant App as "Mobile App"
    participant AM as "Active Merchant"
    participant Gateway as "Gateway"
    participant Network as "Card Network"
    
    App->>AM: NetworkTokenizationCreditCard (Apple Pay)
    AM->>AM: Check source == :apple_pay
    AM->>AM: Extract payment_cryptogram & eci
    AM->>Gateway: Submit with tokenization_method: "apple_pay"
    Gateway->>Network: Process with cryptogram
    Network-->>Gateway: Authorization response
    Gateway-->>AM: Transaction result
    AM-->>App: Payment response
```

**Google Pay Implementation:**
The Stripe gateway handles Google Pay with automatic tokenization method detection:

Sources: [lib/active_merchant/billing/network_tokenization_credit_card.rb:17-28](), [lib/active_merchant/billing/gateways/stripe.rb:477-482](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:345-347]()

### Gateway-Specific Tokenization Support

Different gateways implement tokenization support with varying approaches:

| Gateway | Apple Pay | Google Pay | Network Tokens | Implementation |
|---------|-----------|------------|----------------|----------------|
| Stripe | ✓ | ✓ | ✓ | `tokenization_method` field |
| Stripe PI | ✓ | ✓ | ✓ | `payment_method_options.card.network_token` |
| Elavon | ✓ | ✓ | ✗ | `ssl_applepay_web` / `ssl_google_pay` |

Sources: [lib/active_merchant/billing/gateways/stripe.rb:270-272](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:331-333](), [lib/active_merchant/billing/gateways/elavon.rb:220-228]()

## 3D Secure Authentication

3D Secure (3DS) provides an additional layer of authentication for online card transactions. Active Merchant supports both 3DS 1.0.2 and 3DS 2.0 protocols with external authentication data handling.

### 3D Secure Data Structure

**3DS Authentication Flow:**

```mermaid
flowchart TD
    InitiateAuth["Initiate 3DS Authentication"] --> CheckVersion{"3DS Version?"}
    
    CheckVersion -->|"1.0.2"| V1Data["Collect 3DS 1.0 Data"]
    CheckVersion -->|"2.0+"| V2Data["Collect 3DS 2.0 Data"]
    
    V1Data --> V1Fields["ECI, CAVV, XID"]
    V2Data --> V2Fields["ECI, CAVV, DS Transaction ID"]
    
    V1Fields --> ExternalAuth["External Auth Data"]
    V2Fields --> ExternalAuth
    
    ExternalAuth --> GatewaySubmit["Submit to Gateway"]
    GatewaySubmit --> ProcessAuth["Process with 3DS Data"]
```

### External 3D Secure Data Handling

The Stripe Payment Intents gateway supports external 3DS authentication data:

**3DS 1.0.2 Format:**
- `eci`: Electronic Commerce Indicator
- `cavv`: Cardholder Authentication Verification Value  
- `xid`: Transaction ID from ACS

**3DS 2.0 Format:**
- `version`: Protocol version (e.g., "2.1.0")
- `eci`: Electronic Commerce Indicator
- `cavv`: Authentication Value
- `ds_transaction_id`: Directory Server Transaction ID

Sources: [test/unit/gateways/stripe_payment_intents_test.rb:209-246](), [test/remote/gateways/remote_stripe_payment_intents_test.rb:465-496]()

### 3D Secure Request Options

Gateways can request 3DS authentication using the `request_three_d_secure` parameter:

- `"any"`: Request 3DS when supported
- `"automatic"`: Gateway decides when to request 3DS
- `"challenge"`: Always request 3DS challenge

```mermaid
graph LR
    RequestThreeDS["request_three_d_secure"] --> Any["'any'"]
    RequestThreeDS --> Automatic["'automatic'"]
    RequestThreeDS --> Challenge["'challenge'"]
    
    Any --> GatewayLogic["Gateway determines necessity"]
    Automatic --> RiskBased["Risk-based decision"]
    Challenge --> ForceChallenge["Always challenge cardholder"]
```

Sources: [test/unit/gateways/stripe_payment_intents_test.rb:171-207]()

## Stored Credentials & Recurring Payments

Stored credential frameworks enable secure storage and reuse of payment credentials for recurring transactions while maintaining compliance with card network regulations.

### Stored Credential Transaction Types

**Initial vs Subsequent Transactions:**

```mermaid
stateDiagram-v2
    [*] --> InitialTransaction
    InitialTransaction --> CardholderPresent: Cardholder Initiated
    InitialTransaction --> MerchantSetup: Merchant Setup
    
    CardholderPresent --> StoredForFuture: Store credentials
    MerchantSetup --> StoredForFuture
    
    StoredForFuture --> SubsequentCIT: Cardholder Initiated
    StoredForFuture --> SubsequentMIT: Merchant Initiated
    
    SubsequentCIT --> RecurringCIT: Recurring
    SubsequentCIT --> UnscheduledCIT: Unscheduled
    
    SubsequentMIT --> RecurringMIT: Recurring billing
    SubsequentMIT --> UnscheduledMIT: Account top-up
    SubsequentMIT --> InstallmentMIT: Installment
```

### Network Transaction ID Management

Network Transaction IDs (NTIDs) link subsequent transactions to initial authorizations:

**NTID Flow:**
1. Initial transaction receives NTID from card network
2. NTID stored with payment credentials
3. Subsequent transactions include NTID for reduced interchange
4. MIT transactions require NTID for exemption eligibility

### Stored Credential Implementation

**Required Parameters:**
- `initial_transaction`: Boolean indicating first use of credentials
- `reason_type`: Purpose (`"recurring"`, `"unscheduled"`, `"installment"`)
- `initiator`: Who initiated (`"cardholder"`, `"merchant"`)
- `network_transaction_id`: NTID from previous transaction

Sources: [test/remote/gateways/remote_elavon_test.rb:210-283](), [test/remote/gateways/remote_stripe_payment_intents_test.rb:345-377]()

## Level 2/3 Processing & Enterprise Features

Level 2 and Level 3 processing provides enhanced data for B2B transactions, enabling lower interchange rates and better expense management for corporate cards.

### Level 2/3 Data Structure

**Enhanced Transaction Data:**

```mermaid
graph TB
    subgraph "Level 2 Data"
        CustomerRef["customer_reference"]
        TaxAmount["Tax amount"]
        MerchantRef["merchant_reference"]
    end
    
    subgraph "Level 3 Data"
        ShippingData["Shipping information"]
        LineItemsData["Line items array"]
        DetailedTax["Detailed tax breakdown"]
    end
    
    subgraph "Line Item Details"
        ProductCode["product_code"]
        Description["product_description"]
        Quantity["quantity"]
        UnitCost["unit_cost"]
        TaxAmountItem["tax_amount"]
        ExtendedTotal["extended_total"]
    end
    
    Level2Data --> Level3Data
    LineItemsData --> LineItemDetails
```

### Stripe Level 3 Implementation

The Stripe gateway supports comprehensive Level 3 data through the `level3` parameter:

**Supported Fields:**
- `merchant_reference`: Merchant's transaction reference
- `customer_reference`: Customer identifier
- `shipping_address_zip`: Destination ZIP code
- `shipping_from_zip`: Origin ZIP code  
- `shipping_amount`: Shipping cost
- `line_items`: Array of detailed line items

### Enterprise Transaction Features

**Advanced Payment Options:**

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| Statement Descriptors | Custom billing descriptors | `statement_descriptor_suffix` |
| Connected Accounts | Marketplace payments | `transfer_destination`, `application_fee` |
| Multi-currency | International transactions | `currency` parameter |
| Radar Integration | Fraud prevention | `radar_session_id`, `skip_radar_rules` |

```mermaid
flowchart LR
    Enterprise["Enterprise Transaction"] --> MultiCurrency["Multi-currency Support"]
    Enterprise --> Marketplace["Marketplace Features"]
    Enterprise --> FraudPrevention["Fraud Prevention"]
    Enterprise --> CustomDescriptors["Custom Descriptors"]
    
    MultiCurrency --> CurrencyConversion["Real-time conversion"]
    Marketplace --> SplitPayments["Split payments"]
    Marketplace --> ApplicationFees["Application fees"]
    FraudPrevention --> RadarRules["Radar rules"]
    FraudPrevention --> RiskScoring["Risk scoring"]
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:393-404](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:418-429](), [test/remote/gateways/remote_stripe_test.rb:136-166](), [test/remote/gateways/remote_stripe_payment_intents_test.rb:175-206]()

## Advanced Payment Method Processing

Active Merchant supports various advanced payment input methods beyond traditional manual entry, including EMV chip data, magnetic stripe data, and contactless payments.

### EMV Chip Data Processing

EMV transactions use chip data for enhanced security:

**EMV Data Fields:**
- `icc_data`: Chip data from card reader
- `read_method`: How card was read (`"contact"`, `"contactless"`)
- `encrypted_pin_cryptogram`: PIN verification data
- `encrypted_pin_ksn`: Key serial number for PIN

### Track Data & Magnetic Stripe

Magnetic stripe data enables swipe transactions:

**Track Data Format:**
- `track_data`: Raw magnetic stripe data
- `fallback_reason`: Why chip failed (`"no_chip"`, `"chip_error"`)
- `read_method`: Card reading method

**Processing Flow:**
```mermaid
flowchart TD
    CardPresent["Card Present Transaction"] --> ReadMethod{"Card Read Method"}
    
    ReadMethod --> ChipRead["EMV Chip"]
    ReadMethod --> SwipeRead["Magnetic Stripe"] 
    ReadMethod --> ContactlessRead["Contactless"]
    
    ChipRead --> EMVData["ICC Data Processing"]
    SwipeRead --> TrackData["Track Data Processing"]
    ContactlessRead --> ContactlessData["Contactless Processing"]
    
    EMVData --> ChipFallback{"Chip Failed?"}
    ChipFallback -->|Yes| FallbackSwipe["Fallback to Swipe"]
    ChipFallback -->|No| ProcessEMV["Process EMV Transaction"]
    
    FallbackSwipe --> SwipeWithReason["Swipe with fallback_reason"]
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:453-468](), [test/unit/gateways/stripe_test.rb:773-813]()

---

