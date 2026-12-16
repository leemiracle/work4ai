<!-- source: DeepWiki mcp.deepwiki.com · repo activemerchant/active_merchant · page 2 Getting Started · fetched 2026-11-17 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [CONTRIBUTORS](CONTRIBUTORS)
- [Gemfile](Gemfile)
- [README.md](README.md)
- [activemerchant.gemspec](activemerchant.gemspec)
- [lib/active_merchant/version.rb](lib/active_merchant/version.rb)
- [shipit.rubygems.yml](shipit.rubygems.yml)
- [test/fixtures.yml](test/fixtures.yml)

</details>



This page provides a practical introduction to using Active Merchant for payment processing in your applications. It covers installation, core concepts, and basic usage patterns to get you processing payments quickly.

For detailed documentation of specific gateways, see [Major Payment Gateways](#4) and [Regional & Specialty Gateways](#5). For advanced features like network tokenization and 3D Secure, see [Advanced Features](#6). For testing and development practices, see [Testing & Development](#7).

## Installation and Setup

Active Merchant is distributed as a Ruby gem and can be installed via RubyGems or Bundler. The library requires Ruby 3.1+ and has minimal dependencies.

### Installation Methods

**Via Bundler (Recommended):**
Add to your `Gemfile`:
```ruby
gem 'activemerchant'
```

**Via RubyGems:**
```bash
gem install activemerchant
```

**From Source:**
```bash
git clone git://github.com/activemerchant/active_merchant.git
```

### Dependencies Overview

```mermaid
graph TD
    AM["ActiveMerchant Gem"] --> AS["activesupport >= 4.2"]
    AM --> Builder["builder >= 2.1.2, < 4.0.0"]
    AM --> I18n["i18n >= 0.6.9"]
    AM --> Nokogiri["nokogiri ~> 1.4"]
    AM --> REXML["rexml ~> 3.3, >= 3.3.8"]
    
    subgraph "Development Dependencies"
        Mocha["mocha ~> 1"]
        TestUnit["test-unit ~> 3"]
        Rake["rake"]
        Thor["thor"]
    end
    
    subgraph "Gateway-Specific Dependencies"
        Braintree["braintree >= 4.26.0"]
        JOSE["jose ~> 1.2.0"]
        JWE["jwe"]
    end
```

Sources: [activemerchant.gemspec:25-29](), [Gemfile:7-15]()

## Core Architecture and Code Mapping

Active Merchant's architecture centers around a few key classes that provide a consistent interface across all payment gateways.

### Core Class Relationships

```mermaid
classDiagram
    class Base {
        +mode: Symbol
        +test_mode?()
        +live_mode?()
    }
    
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
        +verify(payment, options)
        +store(payment, options)
        +supports_scrubbing()
    }
    
    class CreditCard {
        +number: String
        +month: Integer
        +year: Integer
        +verification_value: String
        +first_name: String
        +last_name: String
        +brand: String
        +validate()
        +display_number()
    }
    
    class NetworkTokenizationCreditCard {
        +payment_cryptogram: String
        +eci: String
        +source: Symbol
        +payment_data: String
    }
    
    class Response {
        +success: Boolean
        +message: String
        +authorization: String
        +avs_result: Hash
        +cvv_result: Hash
        +test: Boolean
        +params: Hash
    }
    
    class SpecificGateway {
        +login: String
        +password: String
        +endpoint_url()
        +commit(action, parameters)
    }
    
    Base <|-- Gateway
    Gateway <|-- SpecificGateway
    CreditCard <|-- NetworkTokenizationCreditCard
    Gateway --> Response : returns
    Gateway ..> CreditCard : processes
    Gateway ..> NetworkTokenizationCreditCard : processes
```

### File Location Mapping

| Component | File Path | Key Classes |
|-----------|-----------|-------------|
| Base Classes | `lib/active_merchant/billing/` | `Base`, `Gateway` |
| Credit Cards | `lib/active_merchant/billing/credit_card.rb` | `CreditCard`, `NetworkTokenizationCreditCard` |
| Response Handling | `lib/active_merchant/billing/response.rb` | `Response` |
| Gateway Implementations | `lib/active_merchant/billing/gateways/` | Gateway-specific classes |
| Test Fixtures | `test/fixtures.yml` | Configuration data |

Sources: [README.md:49-82](), [lib/active_merchant/version.rb:1-3]()

## Basic Usage Workflow

Here's the fundamental workflow for processing payments with Active Merchant:

### Transaction Processing Flow

```mermaid
sequenceDiagram
    participant App as "Your Application"
    participant AM as "ActiveMerchant::Billing"
    participant Gateway as "Gateway Instance"
    participant PaymentAPI as "Payment Gateway API"
    
    App->>AM: Base.mode = :test
    App->>Gateway: new(credentials)
    App->>AM: CreditCard.new(card_details)
    App->>Gateway: purchase(amount, credit_card, options)
    
    Gateway->>Gateway: validate_params()
    Gateway->>Gateway: build_request()
    Gateway->>PaymentAPI: HTTP POST request
    PaymentAPI->>Gateway: API response
    Gateway->>Gateway: parse_response()
    Gateway->>App: Response object
    
    App->>App: response.success?
    alt Success
        App->>App: process_successful_payment()
    else Failure
        App->>App: handle_error(response.message)
    end
```

### Complete Example

```ruby
require 'active_merchant'

# Set test mode
ActiveMerchant::Billing::Base.mode = :test

# Initialize gateway with credentials
gateway = ActiveMerchant::Billing::TrustCommerceGateway.new(
  :login => 'TestMerchant',
  :password => 'password'
)

# Create credit card object
credit_card = ActiveMerchant::Billing::CreditCard.new(
  :first_name         => 'Bob',
  :last_name          => 'Bobsen',
  :number             => '4242424242424242',
  :month              => '8',
  :year               => Time.now.year + 1,
  :verification_value => '000'
)

# Validate card before processing
if credit_card.validate.empty?
  # Process payment (amount in cents)
  response = gateway.purchase(1000, credit_card)
  
  if response.success?
    puts "Transaction successful: #{response.authorization}"
  else
    puts "Transaction failed: #{response.message}"
  end
end
```

Sources: [README.md:46-82]()

## Environment Configuration

Active Merchant supports both test and live modes, with different behaviors for each environment.

### Mode Configuration

```mermaid
graph LR
    subgraph "Test Mode"
        TestMode["ActiveMerchant::Billing::Base.mode = :test"]
        TestCreds["Test Credentials"]
        TestEndpoints["Test API Endpoints"]
        TestCards["Test Credit Card Numbers"]
    end
    
    subgraph "Live Mode"
        LiveMode["ActiveMerchant::Billing::Base.mode = :production"]
        LiveCreds["Production Credentials"]
        LiveEndpoints["Live API Endpoints"]
        RealCards["Real Credit Card Processing"]
    end
    
    TestMode --> TestCreds
    TestCreds --> TestEndpoints
    TestEndpoints --> TestCards
    
    LiveMode --> LiveCreds
    LiveCreds --> LiveEndpoints
    LiveEndpoints --> RealCards
```

### Test Credentials

Active Merchant provides test credentials for many gateways. You can use the default test credentials or configure your own in a fixtures file:

```yaml
# ~/.active_merchant/fixtures.yml
authorize_net:
  login: 7Tt72zseSzH
  password: 7gTh55rdy92ZkP4z

stripe:
  secret_key: sk_test_...
  publishable_key: pk_test_...
```

Sources: [test/fixtures.yml:33-36](), [test/fixtures.yml:1-12]()

## Supported Transaction Types

All Active Merchant gateways support a core set of transaction methods with consistent signatures:

| Method | Purpose | Parameters |
|--------|---------|------------|
| `purchase(money, payment, options)` | Single-step sale | Amount, payment method, options hash |
| `authorize(money, payment, options)` | Authorization only | Amount, payment method, options hash |
| `capture(money, authorization, options)` | Capture authorized funds | Amount, authorization ID, options hash |
| `refund(money, authorization, options)` | Refund processed payment | Amount, transaction ID, options hash |
| `void(authorization, options)` | Cancel authorization | Authorization ID, options hash |
| `verify(payment, options)` | Verify payment method | Payment method, options hash |
| `store(payment, options)` | Store payment method | Payment method, options hash |

### Amount Handling

**Important:** Active Merchant expects all monetary amounts as integers in cents:

```ruby
amount = 1000    # $10.00
amount = 150     # $1.50
amount = 1       # $0.01
```

Sources: [README.md:59-82]()

## Next Steps

Once you have Active Merchant installed and working with basic transactions, you can explore:

- **Gateway Selection**: Review [Major Payment Gateways](#4) to choose the right processor for your needs
- **Payment Methods**: Learn about [Credit Cards & Payment Methods](#3.2) including network tokenization
- **Error Handling**: Understand [Response Objects & Error Handling](#3.3) for robust applications
- **Testing**: Set up proper [Testing Infrastructure](#7.1) for your payment integration
- **Advanced Features**: Implement [3D Secure Authentication](#6.2) and [Stored Credentials](#6.3)

The [Core Architecture](#3) section provides detailed information about Active Merchant's internal structure and design patterns.

Sources: [README.md:17-21](), [README.md:84-91]()

---

