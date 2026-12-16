<!-- source: DeepWiki mcp.deepwiki.com · repo activemerchant/active_merchant · page 3 Core Architecture · fetched 2026-11-17 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing.rb](lib/active_merchant/billing.rb)
- [lib/active_merchant/billing/credit_card.rb](lib/active_merchant/billing/credit_card.rb)
- [lib/active_merchant/billing/credit_card_formatting.rb](lib/active_merchant/billing/credit_card_formatting.rb)
- [lib/active_merchant/billing/credit_card_methods.rb](lib/active_merchant/billing/credit_card_methods.rb)
- [lib/active_merchant/billing/gateway.rb](lib/active_merchant/billing/gateway.rb)
- [lib/active_merchant/billing/gateways/adyen.rb](lib/active_merchant/billing/gateways/adyen.rb)
- [lib/active_merchant/billing/gateways/braintree_blue.rb](lib/active_merchant/billing/gateways/braintree_blue.rb)
- [lib/active_merchant/billing/gateways/global_collect.rb](lib/active_merchant/billing/gateways/global_collect.rb)
- [lib/active_merchant/billing/gateways/mundipagg.rb](lib/active_merchant/billing/gateways/mundipagg.rb)
- [lib/active_merchant/versionable.rb](lib/active_merchant/versionable.rb)
- [test/remote/gateways/remote_adyen_test.rb](test/remote/gateways/remote_adyen_test.rb)
- [test/remote/gateways/remote_braintree_blue_test.rb](test/remote/gateways/remote_braintree_blue_test.rb)
- [test/remote/gateways/remote_global_collect_test.rb](test/remote/gateways/remote_global_collect_test.rb)
- [test/remote/gateways/remote_mundipagg_test.rb](test/remote/gateways/remote_mundipagg_test.rb)
- [test/unit/credit_card_formatting_test.rb](test/unit/credit_card_formatting_test.rb)
- [test/unit/credit_card_methods_test.rb](test/unit/credit_card_methods_test.rb)
- [test/unit/credit_card_test.rb](test/unit/credit_card_test.rb)
- [test/unit/gateways/adyen_test.rb](test/unit/gateways/adyen_test.rb)
- [test/unit/gateways/braintree_blue_test.rb](test/unit/gateways/braintree_blue_test.rb)
- [test/unit/gateways/global_collect_test.rb](test/unit/gateways/global_collect_test.rb)
- [test/unit/gateways/mundipagg_test.rb](test/unit/gateways/mundipagg_test.rb)
- [test/unit/versionable_test.rb](test/unit/versionable_test.rb)

</details>



This document covers the core architectural patterns, design principles, and key components that form the foundation of Active Merchant. It focuses on the base classes, interfaces, and abstractions that enable Active Merchant to support over 100 payment gateways through a unified API. For information about specific gateway implementations, see [Major Payment Gateways](#4) and [Regional & Specialty Gateways](#5). For advanced payment features, see [Advanced Features](#6).

## Architectural Overview

Active Merchant is built around a plugin-style architecture where payment gateways are implemented as classes that inherit from a common base class and implement a standard interface. This design enables consistent handling of diverse payment processors while allowing gateway-specific customizations.

```mermaid
graph TB
    App["Application Code"]
    
    subgraph "Active Merchant Core"
        Gateway["Gateway (Base Class)"]
        CreditCard["CreditCard"]
        Response["Response"]
        Utils["Utility Modules"]
    end
    
    subgraph "Gateway Implementations"
        Adyen["AdyenGateway"]
        Braintree["BraintreeBlueGateway"] 
        Stripe["StripeGateway"]
        Others["100+ Other Gateways"]
    end
    
    subgraph "Payment Processors"
        AdyenAPI["Adyen API"]
        BraintreeAPI["Braintree API"]
        StripeAPI["Stripe API"]
        OtherAPIs["Other APIs"]
    end
    
    App --> Gateway
    Gateway --> Adyen
    Gateway --> Braintree
    Gateway --> Stripe
    Gateway --> Others
    
    App --> CreditCard
    App --> Response
    
    Adyen --> AdyenAPI
    Braintree --> BraintreeAPI
    Stripe --> StripeAPI
    Others --> OtherAPIs
```

**Sources:** [lib/active_merchant/billing/gateway.rb:55-166](), [lib/active_merchant/billing/gateways/adyen.rb:1-10](), [lib/active_merchant/billing/gateways/braintree_blue.rb:40-44]()

## Gateway Base Class Architecture

The `Gateway` class serves as the foundation for all payment gateway implementations, defining a standard interface and common functionality.

### Core Gateway Interface

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, identification, options)
        +void(identification, options)
        +verify(payment, options)
        +store(payment, options)
        +unstore(identification, options)
        
        +supports?(card_type)
        +test?()
        +supports_scrubbing?()
        +scrub(transcript)
        
        #commit(action, parameters, options)
        #parse(response_body)
        #ssl_post(url, data, headers)
    }
    
    class AdyenGateway {
        +initialize(options)
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +supports_network_tokenization?()
        +scrub(transcript)
        -add_payment(post, payment, options)
        -add_address(post, options)
    }
    
    class BraintreeBlueGateway {
        +initialize(options)
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +verify_credentials()
        +supports_network_tokenization?()
        -create_transaction(type, money, payment, options)
    }
    
    Gateway <|-- AdyenGateway
    Gateway <|-- BraintreeBlueGateway
```

The gateway interface defines eight core methods that most concrete gateways implement: `purchase`, `authorize`, `capture`, `refund`, `void`, `verify`, `store`, and `unstore`. Each method follows consistent parameter patterns and returns standardized `Response` objects.

**Sources:** [lib/active_merchant/billing/gateway.rb:13-23](), [lib/active_merchant/billing/gateways/adyen.rb:44-166](), [lib/active_merchant/billing/gateways/braintree_blue.rb:90-184]()

### Gateway Configuration System

Gateways use class attributes for configuration that can be set at the class level and inherited by subclasses:

| Attribute | Purpose | Example |
|-----------|---------|---------|
| `supported_cardtypes` | Card brands supported | `[:visa, :master, :american_express]` |
| `supported_countries` | ISO country codes | `%w(US CA GB)` |
| `default_currency` | Default transaction currency | `'USD'` |
| `money_format` | Amount format preference | `:cents` or `:dollars` |
| `homepage_url` | Gateway provider URL | `'https://www.adyen.com/'` |
| `display_name` | Human-readable name | `'Adyen'` |

**Sources:** [lib/active_merchant/billing/gateway.rb:118-145](), [lib/active_merchant/billing/gateways/adyen.rb:9-18]()

## Payment Method Abstraction

Active Merchant abstracts different payment methods through a polymorphic design that allows gateways to handle various payment types uniformly.

```mermaid
classDiagram
    class Model {
        <<abstract>>
        +validate()
        +valid?()
        +errors()
        +empty?(value)
    }
    
    class CreditCard {
        +number: String
        +month: Integer
        +year: Integer
        +brand: String
        +verification_value: String
        +first_name: String
        +last_name: String
        +validate()
        +name()
        +display_number()
    }
    
    class NetworkTokenizationCreditCard {
        +payment_cryptogram: String
        +eci: String
        +source: Symbol
        +transaction_id: String
        +network_token?()
    }
    
    class Check {
        +account_number: String
        +routing_number: String
        +name: String
        +bank_name: String
    }
    
    Model <|-- CreditCard
    CreditCard <|-- NetworkTokenizationCreditCard
    Model <|-- Check
    
    CreditCard --> CreditCardMethods
    
    class CreditCardMethods {
        +valid_number?(number)
        +brand?(number)
        +valid_expiry_year?(year)
        +valid_month?(month)
        +valid_card_verification_value?(cvv, brand)
    }
```

**Sources:** [lib/active_merchant/billing/credit_card.rb:73-74](), [lib/active_merchant/billing/model.rb](), [lib/active_merchant/billing/credit_card_methods.rb:6-11]()

### Credit Card Brand Detection

The credit card validation system uses sophisticated BIN (Bank Identification Number) range detection to identify card brands:

```mermaid
flowchart TD
    Input["Card Number"]
    
    Extract["Extract BIN/Prefix"]
    
    VisaCheck{"Visa Pattern\n^4\\d{12}(\\d{3})?(\\d{3})?$"}
    MasterCheck{"Mastercard\n16 digits &&\nBIN in ranges"}
    EloCheck{"Elo\n16 digits &&\nBIN in ranges"}
    
    VisaResult["'visa'"]
    MasterResult["'master'"]
    EloResult["'elo'"]
    UnknownResult["nil"]
    
    Input --> Extract
    Extract --> VisaCheck
    VisaCheck -->|match| VisaResult
    VisaCheck -->|no match| MasterCheck
    MasterCheck -->|match| MasterResult
    MasterCheck -->|no match| EloCheck
    EloCheck -->|match| EloResult
    EloCheck -->|no match| UnknownResult
```

The `CARD_COMPANY_DETECTORS` hash contains lambda functions for each supported card brand, implementing detection logic based on patterns and BIN ranges:

**Sources:** [lib/active_merchant/billing/credit_card_methods.rb:7-60](), [lib/active_merchant/billing/credit_card_methods.rb:115-124](), [lib/active_merchant/billing/credit_card_methods.rb:211-220]()

## Transaction Processing Flow

The standard transaction flow follows a consistent pattern across all gateways, ensuring predictable behavior regardless of the underlying payment processor.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Gateway as "Gateway"
    participant Formatter as "CreditCardFormatting"
    participant HTTP as "PostsData"
    participant API as "Payment API"
    
    App->>Gateway: purchase(money, credit_card, options)
    Gateway->>Gateway: validate_parameters()
    Gateway->>Formatter: format_card_data()
    Gateway->>Gateway: build_request()
    Gateway->>HTTP: ssl_post(url, data, headers)
    HTTP->>API: HTTPS Request
    API-->>HTTP: API Response
    HTTP-->>Gateway: Raw Response
    Gateway->>Gateway: parse(response)
    Gateway->>Gateway: build_response_object()
    Gateway-->>App: Response Object
```

Each gateway implements the abstract methods while leveraging common functionality from included modules:

- `PostsData`: Handles HTTPS communication, SSL certificates, and connection management
- `CreditCardFormatting`: Provides utilities for formatting expiry dates and card numbers
- `Versionable`: Manages API version tracking for gateways with multiple API versions

**Sources:** [lib/active_merchant/billing/gateway.rb:56-58](), [lib/active_merchant/billing/gateways/adyen.rb:850-871]()

## Response Standardization

All gateway operations return `Response` objects that provide a consistent interface for handling results:

```mermaid
classDiagram
    class Response {
        +success: Boolean
        +message: String
        +params: Hash
        +authorization: String
        +test: Boolean
        +error_code: String
        +avs_result: AVSResult
        +cvv_result: CVVResult
        +network_transaction_id: String
        
        +success?()
        +failure?()
        +fraud_review?()
    }
    
    class AVSResult {
        +code: String
        +message: String
        +street_match: String
        +postal_match: String
    }
    
    class CVVResult {
        +code: String
        +message: String
    }
    
    Response --> AVSResult
    Response --> CVVResult
```

Response objects standardize transaction results across different payment processors, providing consistent access to success status, error messages, authorization codes, and fraud detection results.

**Sources:** [lib/active_merchant/billing/response.rb](), [lib/active_merchant/billing/gateways/adyen.rb:860-870]()

## Error Handling and Standardization

Active Merchant defines standard error codes that gateways map their provider-specific errors to, enabling consistent error handling across different payment processors:

| Standard Error Code | Description | Common Scenarios |
|-------------------|-------------|------------------|
| `incorrect_number` | Card number format invalid | Failed Luhn check, wrong length |
| `invalid_cvc` | CVV format invalid | Wrong digit count for card type |
| `expired_card` | Card past expiration | Month/year validation failed |
| `card_declined` | Issuer declined transaction | Insufficient funds, risk rules |
| `processing_error` | Gateway/network error | Timeout, service unavailable |
| `config_error` | Merchant setup issue | Invalid credentials, missing config |

**Sources:** [lib/active_merchant/billing/gateway.rb:83-101](), [lib/active_merchant/billing/gateways/adyen.rb:24-36]()

## Module System and Extensibility

Active Merchant's modular design allows for shared functionality through mixins and enables easy extension:

```mermaid
graph LR
    Gateway["Gateway"]
    
    subgraph "Core Modules"
        PostsData["PostsData"]
        CreditCardFormatting["CreditCardFormatting"] 
        Versionable["Versionable"]
    end
    
    subgraph "Specialized Modules"
        BraintreeCommon["BraintreeCommon"]
        Empty["Empty"]
    end
    
    Gateway --> PostsData
    Gateway --> CreditCardFormatting
    Gateway --> Versionable
    
    BraintreeBlueGateway --> BraintreeCommon
    BraintreeBlueGateway --> Empty
    BraintreeBlueGateway --> Gateway
```

This modular approach allows gateways to share common functionality while maintaining flexibility for provider-specific requirements. The `Versionable` module enables gateways to track multiple API versions simultaneously.

**Sources:** [lib/active_merchant/billing/gateway.rb:56-58](), [lib/active_merchant/billing/gateways/braintree_blue.rb:40-42](), [lib/active_merchant/versionable.rb:16-18]()

---

