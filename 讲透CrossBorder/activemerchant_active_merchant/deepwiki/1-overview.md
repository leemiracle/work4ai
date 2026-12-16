<!-- source: DeepWiki mcp.deepwiki.com · repo activemerchant/active_merchant · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [CONTRIBUTORS](CONTRIBUTORS)
- [README.md](README.md)
- [lib/active_merchant/version.rb](lib/active_merchant/version.rb)
- [shipit.rubygems.yml](shipit.rubygems.yml)
- [test/fixtures.yml](test/fixtures.yml)

</details>



Active Merchant is a Ruby library that provides a unified interface for processing payments across 100+ different payment gateways. Originally extracted from Shopify's ecommerce platform, it abstracts the complexity of integrating with diverse payment processors by offering a consistent API for common payment operations like purchases, authorizations, captures, and refunds.

This document provides a high-level overview of Active Merchant's architecture, core components, and supported payment gateways. For specific gateway implementations, see [Major Payment Gateways](#4). For advanced payment features like network tokenization and 3D Secure, see [Advanced Features](#6). For implementation details and contributing guidelines, see [Getting Started](#2) and [Testing & Development](#7).

## Library Architecture

Active Merchant follows a gateway pattern where all payment processors inherit from a common base class, ensuring consistent behavior across different implementations.

### Core Architecture Overview

```mermaid
graph TB
    subgraph "ActiveMerchant::Billing Module"
        Base["Base"]
        Gateway["Gateway"]
        CreditCard["CreditCard"]
        Response["Response"]
        Utils["Utils & Formatters"]
    end
    
    subgraph "Payment Gateway Implementations"
        StripeGateway["StripeGateway"]
        AdyenGateway["AdyenGateway"] 
        BraintreeBlueGateway["BraintreeBlueGateway"]
        AuthorizeNetGateway["AuthorizeNetGateway"]
        CyberSourceGateway["CyberSourceGateway"]
        WorldpayGateway["WorldpayGateway"]
        Others["100+ Other Gateways"]
    end
    
    subgraph "Payment Methods"
        CreditCardMethod["CreditCard"]
        NetworkToken["NetworkTokenizationCreditCard"]
        BankAccount["BankAccount"]
    end
    
    subgraph "Application Layer"
        RailsApp["Rails Applications"]
        RubyApp["Ruby Applications"]
    end
    
    Base --> Gateway
    Gateway --> StripeGateway
    Gateway --> AdyenGateway
    Gateway --> BraintreeBlueGateway
    Gateway --> AuthorizeNetGateway
    Gateway --> CyberSourceGateway
    Gateway --> WorldpayGateway
    Gateway --> Others
    
    CreditCard --> CreditCardMethod
    CreditCard --> NetworkToken
    CreditCard --> BankAccount
    
    RailsApp --> StripeGateway
    RailsApp --> AdyenGateway
    RubyApp --> BraintreeBlueGateway
```

**Sources:** [README.md:1-250](), [test/fixtures.yml:1-1200](), [CHANGELOG:1-600]()

### Gateway Interface Pattern

All payment gateways implement a standard set of transaction methods, providing consistent behavior regardless of the underlying payment processor.

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment_method, options)
        +authorize(money, payment_method, options)
        +capture(money, authorization, options)
        +refund(money, identification, options)
        +void(identification, options)
        +verify(payment_method, options)
        +store(payment_method, options)
        +unstore(identification, options)
        +supports_scrubbing()
        +scrub(transcript)
    }
    
    class StripeGateway {
        +api_version: "2020-08-27"
        +supports_network_tokenization()
        +supports_stored_credentials()
    }
    
    class AdyenGateway {
        +api_version: "v68"
        +supports_3ds()
        +add_network_token()
    }
    
    class BraintreeBlueGateway {
        +merchant_id: String
        +supports_network_tokenization()
        +generate_client_token()
    }
    
    class Response {
        +success: Boolean
        +message: String
        +authorization: String
        +avs_result: Hash
        +cvv_result: Hash
        +test: Boolean
        +fraud_review: Boolean
    }
    
    Gateway <|-- StripeGateway
    Gateway <|-- AdyenGateway  
    Gateway <|-- BraintreeBlueGateway
    Gateway --> Response : returns
```

**Sources:** [test/fixtures.yml:33-36](), [test/fixtures.yml:113-125](), [test/fixtures.yml:14-17]()

## Supported Payment Gateways

Active Merchant supports over 100 payment gateways, categorized by market presence and feature completeness.

### Tier 1 Gateways (Major Global Processors)

| Gateway | Countries | Key Features |
|---------|-----------|-------------|
| **Stripe** | US, CA, EU, AU, SG | Payment Intents API, Network Tokens, 3DS |
| **Adyen** | Global (50+ countries) | Unified Commerce Platform, Network Tokens |
| **Braintree** | US, CA, EU, AU | PayPal Integration, Vault, Network Tokens |
| **CyberSource** | Global | Enterprise Features, Level 2/3 Data, Tax |
| **Authorize.Net** | US, CA, AU | CIM Vault, Network Tokens, ACH |
| **WorldPay** | Global | Comprehensive Transaction Support |
| **PayPal** | Global | Express Checkout, Payflow Pro, Direct |

### Regional & Specialty Gateways

```mermaid
graph LR
    subgraph "North America"
        NMI["NMI"]
        Orbital["Orbital Paymentech"]
        Mercury["Mercury"]
        Elavon["Elavon"]
    end
    
    subgraph "Europe"  
        CheckoutV2["Checkout.com"]
        Credorax["Credorax"]
        Clearhaus["Clearhaus"]
        Ogone["Ogone"]
    end
    
    subgraph "Asia Pacific"
        PinPayments["Pin Payments"]
        SecurePayAU["SecurePay AU"]
        NABTransact["NAB Transact"]
        Bambora["Bambora APAC"]
    end
    
    subgraph "Latin America"
        Decidir["Decidir"]
        PayU["PayU Latam"]
        Conekta["Conekta"]
        Ebanx["EBANX"]
    end
```

**Sources:** [README.md:96-241](), [test/fixtures.yml:32-1200]()

## Payment Method Support

Active Merchant supports traditional and modern payment methods with consistent validation and processing.

### Payment Method Types

```mermaid
graph TB
    subgraph "Traditional Payment Methods"
        CC["CreditCard"]
        DC["DebitCard"] 
        BankAcc["BankAccount"]
    end
    
    subgraph "Modern Payment Methods"
        NT["NetworkTokenizationCreditCard"]
        ApplePay["Apple Pay"]
        GooglePay["Google Pay"]
        TokenizedCard["Gateway Tokens"]
    end
    
    subgraph "Validation & Processing"
        Validator["CreditCard.validate()"]
        BrandDetect["Brand Detection"]
        Luhn["Luhn Algorithm"]
    end
    
    CC --> Validator
    NT --> Validator
    Validator --> BrandDetect
    BrandDetect --> Luhn
    
    CC -.-> NT
    ApplePay -.-> NT
    GooglePay -.-> NT
```

**Sources:** [README.md:62-69](), [CHANGELOG:13-14](), [CHANGELOG:21-22]()

## Modern Payment Features

Active Merchant supports advanced payment processing features required for modern commerce.

### Security & Compliance Features

| Feature | Description | Supported Gateways |
|---------|-------------|-------------------|
| **3D Secure 2.0** | Strong Customer Authentication | Stripe, Adyen, CyberSource, WorldPay |
| **Network Tokenization** | Card-on-file security | Stripe, Adyen, Braintree, AuthorizeNet |
| **Stored Credentials** | CIT/MIT flagging | Most major gateways |
| **PCI Compliance** | Data scrubbing, secure handling | All gateways |
| **Fraud Detection** | Gateway-specific fraud tools | Adyen, CyberSource, Stripe |

### Business Features

```mermaid
graph LR
    subgraph "Transaction Types"
        Purchase["purchase()"]
        Auth["authorize()"]
        Capture["capture()"]
        Refund["refund()"]
        Void["void()"]
        Verify["verify()"]
    end
    
    subgraph "Advanced Features"
        Recurring["Recurring Payments"]
        MultiStep["Multi-step Processing"]  
        Level23["Level 2/3 Data"]
        Installments["Installment Processing"]
    end
    
    subgraph "Integration Features"
        Store["store()"]
        Unstore["unstore()"]
        Inquire["inquire()"]
        Metadata["Transaction Metadata"]
    end
    
    Purchase --> Recurring
    Auth --> MultiStep
    Store --> Recurring
    Capture --> Level23
```

**Sources:** [CHANGELOG:36-44](), [CHANGELOG:51-69](), [CHANGELOG:122-135]()

## Ruby/Rails Integration

Active Merchant integrates seamlessly with Ruby applications and provides Rails-specific conveniences.

### Installation & Setup

The library is distributed as a Ruby gem and can be used standalone or as a Rails plugin:

```ruby
# Gemfile
gem 'activemerchant'

# Configuration
ActiveMerchant::Billing::Base.mode = :test
```

### Framework Integration

```mermaid
graph TB
    subgraph "Ruby Ecosystem"
        Gem["activemerchant gem"]
        Bundler["Bundler"]
        RubyGems["RubyGems"]
    end
    
    subgraph "Rails Integration"
        Plugin["Rails Plugin"]
        Initializers["config/initializers"]
        Controllers["ApplicationController"]
        Models["Payment Models"]
    end
    
    subgraph "Standalone Usage"
        Script["Ruby Scripts"]
        Service["Service Objects"]
        Background["Background Jobs"]
    end
    
    Gem --> Plugin
    Gem --> Script
    Plugin --> Initializers
    Plugin --> Controllers
    Script --> Service
    Service --> Background
```

**Sources:** [README.md:22-42](), [README.md:9-10](), [lib/active_merchant/version.rb:1-3]()

## Testing Infrastructure

Active Merchant provides comprehensive testing capabilities for both unit and integration testing.

### Test Configuration System

The library includes a sophisticated fixture system for managing test credentials across 100+ gateways:

```mermaid
graph TB
    subgraph "Test Configuration"
        Fixtures["test/fixtures.yml"]
        LocalConfig["~/.active_merchant/fixtures.yml"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Test Types"
        Unit["Unit Tests"]
        Remote["Remote Tests"] 
        Integration["Integration Tests"]
    end
    
    subgraph "Gateway Categories"
        PublicCreds["Public Test Credentials"]
        ContactRequired["Contact Required"]
        IPRestricted["IP Whitelist Required"]
    end
    
    Fixtures --> Unit
    LocalConfig --> Remote
    Unit --> PublicCreds
    Remote --> ContactRequired
    Remote --> IPRestricted
```

**Sources:** [test/fixtures.yml:1-13](), [test/fixtures.yml:33-36](), [test/fixtures.yml:97-99]()

Active Merchant continues to evolve with regular updates, maintaining compatibility with modern payment processing requirements while preserving its simple, unified API that has made it the standard payment library for Ruby applications since 2006.

---

