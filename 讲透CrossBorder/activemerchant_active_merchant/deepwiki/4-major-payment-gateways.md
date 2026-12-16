<!-- source: DeepWiki mcp.deepwiki.com · repo activemerchant/active_merchant · page 4 Major Payment Gateways · fetched 2026-11-17 -->

# Major Payment Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing.rb](lib/active_merchant/billing.rb)
- [lib/active_merchant/billing/gateway.rb](lib/active_merchant/billing/gateway.rb)
- [lib/active_merchant/billing/gateways/adyen.rb](lib/active_merchant/billing/gateways/adyen.rb)
- [lib/active_merchant/billing/gateways/braintree_blue.rb](lib/active_merchant/billing/gateways/braintree_blue.rb)
- [lib/active_merchant/billing/gateways/global_collect.rb](lib/active_merchant/billing/gateways/global_collect.rb)
- [lib/active_merchant/billing/gateways/secure_pay_au.rb](lib/active_merchant/billing/gateways/secure_pay_au.rb)
- [lib/active_merchant/billing/gateways/simetrik.rb](lib/active_merchant/billing/gateways/simetrik.rb)
- [lib/active_merchant/billing/gateways/stripe.rb](lib/active_merchant/billing/gateways/stripe.rb)
- [lib/active_merchant/billing/gateways/stripe_payment_intents.rb](lib/active_merchant/billing/gateways/stripe_payment_intents.rb)
- [lib/active_merchant/versionable.rb](lib/active_merchant/versionable.rb)
- [test/remote/gateways/remote_adyen_test.rb](test/remote/gateways/remote_adyen_test.rb)
- [test/remote/gateways/remote_braintree_blue_test.rb](test/remote/gateways/remote_braintree_blue_test.rb)
- [test/remote/gateways/remote_global_collect_test.rb](test/remote/gateways/remote_global_collect_test.rb)
- [test/remote/gateways/remote_secure_pay_au_test.rb](test/remote/gateways/remote_secure_pay_au_test.rb)
- [test/remote/gateways/remote_simetrik_test.rb](test/remote/gateways/remote_simetrik_test.rb)
- [test/remote/gateways/remote_stripe_3ds_test.rb](test/remote/gateways/remote_stripe_3ds_test.rb)
- [test/remote/gateways/remote_stripe_payment_intents_test.rb](test/remote/gateways/remote_stripe_payment_intents_test.rb)
- [test/remote/gateways/remote_stripe_test.rb](test/remote/gateways/remote_stripe_test.rb)
- [test/test_helper.rb](test/test_helper.rb)
- [test/unit/gateways/adyen_test.rb](test/unit/gateways/adyen_test.rb)
- [test/unit/gateways/braintree_blue_test.rb](test/unit/gateways/braintree_blue_test.rb)
- [test/unit/gateways/global_collect_test.rb](test/unit/gateways/global_collect_test.rb)
- [test/unit/gateways/secure_pay_au_test.rb](test/unit/gateways/secure_pay_au_test.rb)
- [test/unit/gateways/simetrik_test.rb](test/unit/gateways/simetrik_test.rb)
- [test/unit/gateways/stripe_payment_intents_test.rb](test/unit/gateways/stripe_payment_intents_test.rb)
- [test/unit/gateways/stripe_test.rb](test/unit/gateways/stripe_test.rb)
- [test/unit/versionable_test.rb](test/unit/versionable_test.rb)

</details>



## Purpose and Scope

This document covers the major payment gateway implementations in Active Merchant, focusing on the most widely-used and feature-rich gateways that serve as exemplars of the library's capabilities. These gateways represent the primary integrations that most merchants will use for processing payments.

For information about the Gateway base class and common architecture patterns, see [Core Architecture](#3). For regional and specialty gateways, see [Regional & Specialty Gateways](#5). For advanced payment features like 3D Secure and network tokenization, see [Advanced Features](#6).

The major gateways covered include Stripe (both legacy and Payment Intents APIs), Adyen, Braintree Blue, and several others that demonstrate the full range of Active Merchant's capabilities.

## Gateway Architecture Overview

All major payment gateways inherit from the common `Gateway` base class, providing a consistent interface while implementing gateway-specific functionality.

**Gateway Inheritance and Common Interface**

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
        +verify(payment, options)
        +store(payment, options)
        +supports_network_tokenization()
        +supports_scrubbing()
        +scrub(transcript)
    }
    
    class StripeGateway {
        +version: "2020-08-27"
        +supported_countries: 30+ countries
        +supported_cardtypes: 8 types
        +currencies_without_fractions
        +STANDARD_ERROR_CODE_MAPPING
        +scrub(transcript)
    }
    
    class StripePaymentIntentsGateway {
        +create_intent()
        +confirm_intent()
        +update_intent()
        +create_setup_intent()
        +new_apple_google_pay_flow()
    }
    
    class AdyenGateway {
        +version: "v68"
        +supported_countries: 40+ countries
        +add_3ds()
        +add_network_tokenization_card()
        +add_recurring_contract()
    }
    
    class BraintreeBlueGateway {
        +setup_purchase()
        +supports_network_tokenization()
        +verify_credentials()
        -braintree_gateway
    }
    
    Gateway <|-- StripeGateway
    StripeGateway <|-- StripePaymentIntentsGateway
    Gateway <|-- AdyenGateway
    Gateway <|-- BraintreeBlueGateway
```

Sources: [lib/active_merchant/billing/gateway.rb:55-400](), [lib/active_merchant/billing/gateways/stripe.rb:7-38](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:7-19](), [lib/active_merchant/billing/gateways/adyen.rb:3-23](), [lib/active_merchant/billing/gateways/braintree_blue.rb:40-47]()

## Major Gateway Implementations

The following diagram maps the major payment gateways to their implementation classes and key characteristics:

**Major Gateway Implementation Mapping**

```mermaid
graph TB
    subgraph "Stripe Ecosystem"
        StripeGateway["StripeGateway<br/>(Legacy Charges API)"]
        StripePaymentIntentsGateway["StripePaymentIntentsGateway<br/>(Current Payment Intents API)"]
    end
    
    subgraph "Global Leaders"
        AdyenGateway["AdyenGateway<br/>(European Leader)"]
        BraintreeBlueGateway["BraintreeBlueGateway<br/>(PayPal Owned)"]
    end
    
    subgraph "Regional Powerhouses"
        GlobalCollectGateway["GlobalCollectGateway<br/>(Worldline/Worldpay)"]
        AuthorizeNetGateway["AuthorizeNetGateway<br/>(US Market Leader)"]
    end
    
    subgraph "Key Features"
        NetworkTokenization["Network Tokenization"]
        ThreeDSecure["3D Secure 2.0"]
        AppleGooglePay["Apple/Google Pay"]
        Subscriptions["Recurring Payments"]
        FraudManagement["Fraud Management"]
    end
    
    StripeGateway --> NetworkTokenization
    StripePaymentIntentsGateway --> NetworkTokenization
    StripePaymentIntentsGateway --> AppleGooglePay
    AdyenGateway --> NetworkTokenization
    AdyenGateway --> ThreeDSecure
    AdyenGateway --> AppleGooglePay
    BraintreeBlueGateway --> NetworkTokenization
    BraintreeBlueGateway --> Subscriptions
    GlobalCollectGateway --> FraudManagement
    GlobalCollectGateway --> ThreeDSecure
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:1-38](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:1-19](), [lib/active_merchant/billing/gateways/adyen.rb:1-36](), [lib/active_merchant/billing/gateways/braintree_blue.rb:1-47](), [lib/active_merchant/billing/gateways/global_collect.rb:1-24]()

## Feature Comparison Matrix

| Gateway | Network Tokenization | 3D Secure | Mobile Wallets | Recurring | Level 2/3 | Countries |
|---------|---------------------|-----------|----------------|-----------|-----------|-----------|
| StripeGateway | ✓ | Basic | ✓ | ✓ | ✓ | 30+ |
| StripePaymentIntentsGateway | ✓ | Advanced | ✓ | ✓ | ✓ | 30+ |
| AdyenGateway | ✓ | Advanced | ✓ | ✓ | ✓ | 40+ |
| BraintreeBlueGateway | ✓ | Limited | ✓ | ✓ | ✓ | Global |
| GlobalCollectGateway | ✓ | Advanced | ✓ | ✓ | ✓ | 200+ |

Sources: [lib/active_merchant/billing/gateways/stripe.rb:270-272](), [lib/active_merchant/billing/gateways/adyen.rb:192-194](), [lib/active_merchant/billing/gateways/braintree_blue.rb:242-244](), [lib/active_merchant/billing/gateways/global_collect.rb:17-20]()

## Implementation Patterns

### Error Code Mapping

Major gateways implement standardized error code mapping to provide consistent error handling:

```ruby
# Stripe Gateway Error Mapping
STANDARD_ERROR_CODE_MAPPING = {
  'incorrect_number' => STANDARD_ERROR_CODE[:incorrect_number],
  'invalid_number' => STANDARD_ERROR_CODE[:invalid_number],
  'invalid_expiry_month' => STANDARD_ERROR_CODE[:invalid_expiry_date],
  'card_declined' => STANDARD_ERROR_CODE[:card_declined]
}
```

```ruby
# Adyen Gateway Error Mapping  
STANDARD_ERROR_CODE_MAPPING = {
  '101' => STANDARD_ERROR_CODE[:incorrect_number],
  '103' => STANDARD_ERROR_CODE[:invalid_cvc],
  '131' => STANDARD_ERROR_CODE[:incorrect_address]
}
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:39-55](), [lib/active_merchant/billing/gateways/adyen.rb:24-36]()

### Response Processing

Gateways follow consistent patterns for processing API responses:

**Response Processing Flow**

```mermaid
sequenceDiagram
    participant Client
    participant Gateway["Gateway Class"]
    participant API["Payment API"]
    participant Response["Response Object"]
    
    Client->>Gateway: purchase(money, card, options)
    Gateway->>Gateway: add_creditcard(post, card, options)
    Gateway->>Gateway: add_amount(post, money, options)
    Gateway->>API: ssl_request(method, url, data, headers)
    API-->>Gateway: Raw API Response
    Gateway->>Gateway: parse(response_body)
    Gateway->>Gateway: success_from(response)
    Gateway->>Response: new(success, message, params, options)
    Response-->>Client: Response Object
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:684-706](), [lib/active_merchant/billing/gateways/adyen.rb:688-720]()

### Network Tokenization Support

All major gateways support network tokenization for enhanced security:

```ruby
def supports_network_tokenization?
  true
end

# NetworkTokenizationCreditCard handling
if payment.is_a?(NetworkTokenizationCreditCard)
  tokenization_method = payment.source == :google_pay ? :android_pay : payment.source
  card[:cryptogram] = payment.payment_cryptogram
  card[:eci] = payment.eci
  card[:tokenization_method] = tokenization_method.to_s
end
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:270-282](), [lib/active_merchant/billing/gateways/adyen.rb:655-674](), [lib/active_merchant/billing/gateways/braintree_blue.rb:242-244]()

## Security and Compliance

### Data Scrubbing

All major gateways implement transcript scrubbing for PCI compliance:

```ruby
def scrub(transcript)
  transcript.
    gsub(%r((Authorization: Basic )\w+), '\1[FILTERED]').
    gsub(%r(("number\\?"\s*:\s*\\?")[^"]*)i, '\1[FILTERED]').
    gsub(%r(("cvc\\?"\s*:\s*\\?")[^"]*)i, '\1[FILTERED]')
end
```

**Common Scrubbing Patterns**

```mermaid
graph LR
    Transcript["Raw Transcript"] --> Scrubber["scrub() Method"]
    Scrubber --> FilterAuth["Filter Authorization Headers"]
    Scrubber --> FilterCard["Filter Card Numbers"]
    Scrubber --> FilterCVC["Filter CVC Codes"]
    Scrubber --> FilterCrypto["Filter Cryptograms"]
    FilterAuth --> Clean["Clean Transcript"]
    FilterCard --> Clean
    FilterCVC --> Clean
    FilterCrypto --> Clean
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:251-268](), [lib/active_merchant/billing/gateways/adyen.rb:196-205]()

## Gateway-Specific Features

### Stripe Payment Intents

The modern Stripe implementation uses the Payment Intents API for enhanced 3D Secure support:

```ruby
def create_intent(money, payment_method, options = {})
  post = {}
  add_amount(post, money, options, true)
  add_capture_method(post, options)
  add_confirmation_method(post, options)
  add_payment_method_token(post, payment_method, options)
  commit(:post, 'payment_intents', post, options)
end
```

Sources: [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:20-70]()

### Adyen 3D Secure 2.0

Adyen provides comprehensive 3D Secure 2.0 support with browser and app-based flows:

```ruby
def add_3ds(post, options)
  if three_ds_2_options = options[:three_ds_2]
    device_channel = three_ds_2_options[:channel]
    post[:threeDS2RequestData] = { 
      deviceChannel: device_channel,
      notificationURL: three_ds_2_options[:notification_url]
    }
  end
end
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:727-740]()

### Braintree Customer Vault

Braintree provides extensive customer vault capabilities:

```ruby
def store(payment_method, options = {})
  MultiResponse.run do |r|
    r.process { check_customer_exists(options[:customer]) }
    process_by = payment_method.is_a?(Check) ? :store_bank_account : :store_credit_card
    send process_by, payment_method, options, r
  end
end
```

Sources: [lib/active_merchant/billing/gateways/braintree_blue.rb:186-194]()

---

