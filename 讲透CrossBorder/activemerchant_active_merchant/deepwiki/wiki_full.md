# Page: Overview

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

# Page: Getting Started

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

# Page: Installation & Dependencies

# Installation & Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gemfile](Gemfile)
- [activemerchant.gemspec](activemerchant.gemspec)

</details>



This page covers the installation process for Active Merchant and explains its dependency requirements. It includes system requirements, installation methods, and the purpose of each dependency. For basic usage examples after installation, see [Basic Usage Examples](#2.2).

## System Requirements

Active Merchant requires Ruby 3.1 or higher. This requirement is enforced at the gem level to ensure compatibility with modern Ruby features and security updates.

**Ruby Version Requirement:**
- Minimum: Ruby 3.1.0
- Recommended: Latest stable Ruby version

The Ruby version constraint is defined in the gemspec and ensures compatibility with the library's codebase and dependencies.

Sources: [activemerchant.gemspec:16]()

## Basic Installation

### Installing from RubyGems

The simplest way to install Active Merchant is through RubyGems:

```bash
gem install activemerchant
```

### Installing via Bundler

For Rails applications or projects using Bundler, add Active Merchant to your `Gemfile`:

```ruby
gem 'activemerchant'
```

Then run:

```bash
bundle install
```

## Runtime Dependencies

Active Merchant has several required runtime dependencies that provide essential functionality for payment processing.

### Core Dependencies

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `activesupport` | `>= 4.2` | Rails utilities, core extensions, and helper methods |
| `builder` | `>= 2.1.2, < 4.0.0` | XML generation for SOAP and REST API requests |
| `i18n` | `>= 0.6.9` | Internationalization support for error messages |
| `nokogiri` | `~> 1.4` | XML parsing and manipulation for API responses |
| `rexml` | `~> 3.3, >= 3.3.8` | Ruby's built-in XML processing library |

### Dependency Architecture

```mermaid
graph TB
    AM["ActiveMerchant"]
    
    subgraph "Core Framework"
        AS["activesupport"]
        I18N["i18n"]
    end
    
    subgraph "XML Processing"
        Builder["builder"]
        Nokogiri["nokogiri"] 
        REXML["rexml"]
    end
    
    subgraph "Use Cases"
        RequestGen["API Request Generation"]
        ResponseParse["API Response Parsing"]
        Utilities["Framework Utilities"]
        Localization["Error Message Localization"]
    end
    
    AM --> AS
    AM --> Builder
    AM --> I18N
    AM --> Nokogiri
    AM --> REXML
    
    AS --> Utilities
    Builder --> RequestGen
    Nokogiri --> ResponseParse
    REXML --> ResponseParse
    I18N --> Localization
```

**Dependency Roles:**
- **activesupport**: Provides core Rails utilities like `Hash#with_indifferent_access`, time helpers, and string extensions used throughout the codebase
- **builder**: Used for generating XML payloads required by many payment gateway APIs
- **nokogiri**: Primary XML parser for processing API responses from payment gateways
- **rexml**: Fallback XML processor and Ruby standard library dependency
- **i18n**: Enables localized error messages and internationalization support

Sources: [activemerchant.gemspec:25-29]()

## Development Dependencies

Development dependencies are only required when contributing to Active Merchant or running the test suite. These are not installed in production environments.

### Testing Framework Dependencies

```mermaid
graph LR
    subgraph "Test Framework"
        TestUnit["test-unit"]
        Mocha["mocha"]
    end
    
    subgraph "Development Tools"
        Pry["pry"]
        PryByebug["pry-byebug"]
        Rake["rake"]
        Thor["thor"]
    end
    
    subgraph "Gateway Testing"
        Braintree["braintree"]
        ConcurrentRuby["concurrent-ruby"]
        JOSE["jose"]
        JWE["jwe"]
        Mechanize["mechanize"]
        Timecop["timecop"]
    end
    
    subgraph "Code Quality"
        RuboCop["rubocop"]
    end
    
    TestUnit --> UnitTests["Unit Tests"]
    Mocha --> Mocking["HTTP Mocking"]
    Braintree --> GatewayTests["Gateway Integration Tests"]
    RuboCop --> CodeQuality["Code Quality Checks"]
```

### Development Dependency Details

| Category | Gem | Version | Purpose |
|----------|-----|---------|---------|
| **Testing** | `test-unit` | `~> 3` | Primary testing framework |
| **Testing** | `mocha` | `~> 1` | Mocking and stubbing for HTTP requests |
| **Debugging** | `pry` | Latest | Interactive debugging console |
| **Debugging** | `pry-byebug` | Latest | Debugger integration with pry |
| **Build** | `rake` | Latest | Build automation and task management |
| **Build** | `thor` | Latest | Command-line tool framework |
| **Code Quality** | `rubocop` | `~> 1.26.0` | Ruby style guide enforcement |

### Gateway-Specific Testing Dependencies

These dependencies support testing specific payment gateways and are kept separate from the main gemspec:

| Gem | Purpose |
|-----|---------|
| `braintree` | Braintree gateway integration testing |
| `concurrent-ruby` | Thread-safe operations for concurrent testing |
| `jose` | JSON Web Encryption/Signature for secure token handling |
| `jwe` | JSON Web Encryption support |
| `mechanize` | Web scraping for gateway testing scenarios |
| `timecop` | Time manipulation for testing time-sensitive operations |

Sources: [activemerchant.gemspec:31-36](), [Gemfile:7-15]()

## Platform-Specific Considerations

### JRuby Support

Active Merchant supports JRuby with additional SSL dependencies:

```ruby
gem 'jruby-openssl', platforms: :jruby
```

This provides SSL/TLS support required for secure communication with payment gateway APIs when running on JRuby.

### Installation Process Flow

```mermaid
flowchart TD
    Start["Start Installation"]
    CheckRuby["Check Ruby Version >= 3.1"]
    InstallGem["Install activemerchant gem"]
    ResolveDeps["Resolve Runtime Dependencies"]
    
    subgraph "Runtime Dependencies"
        InstallAS["Install activesupport"]
        InstallBuilder["Install builder"]
        InstallI18n["Install i18n"]
        InstallNokogiri["Install nokogiri"]
        InstallREXML["Install rexml"]
    end
    
    subgraph "Platform Check"
        CheckPlatform["Check Platform"]
        JRubySSL["Install jruby-openssl (JRuby only)"]
        StandardRuby["Standard Ruby (no additional deps)"]
    end
    
    Complete["Installation Complete"]
    
    Start --> CheckRuby
    CheckRuby --> InstallGem
    InstallGem --> ResolveDeps
    ResolveDeps --> InstallAS
    ResolveDeps --> InstallBuilder
    ResolveDeps --> InstallI18n
    ResolveDeps --> InstallNokogiri
    ResolveDeps --> InstallREXML
    
    InstallREXML --> CheckPlatform
    CheckPlatform --> JRubySSL
    CheckPlatform --> StandardRuby
    JRubySSL --> Complete
    StandardRuby --> Complete
```

Sources: [Gemfile:4]()

## Verifying Installation

After installation, verify that Active Merchant is properly installed and dependencies are resolved:

```ruby
require 'active_merchant'

# Check version
puts ActiveMerchant::VERSION

# Verify core functionality
puts ActiveMerchant::Billing::Gateway.implementations.length
```

This will display the Active Merchant version and the number of available payment gateway implementations, confirming successful installation.

## Troubleshooting Common Issues

### Nokogiri Installation Issues

Nokogiri can sometimes fail to install due to missing system dependencies. On Ubuntu/Debian:

```bash
sudo apt-get install build-essential libxml2-dev libxslt1-dev
```

On macOS with Homebrew:

```bash
brew install zlib pkgconfig
```

### Ruby Version Conflicts

If you encounter Ruby version conflicts, ensure you're running Ruby 3.1 or higher:

```bash
ruby --version
```

Consider using a Ruby version manager like `rbenv` or `rvm` to manage multiple Ruby versions.

Sources: [activemerchant.gemspec:16](), [activemerchant.gemspec:25-29](), [Gemfile:1-15]()

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [CONTRIBUTORS](CONTRIBUTORS)
- [README.md](README.md)
- [lib/active_merchant/billing/credit_card.rb](lib/active_merchant/billing/credit_card.rb)
- [lib/active_merchant/billing/credit_card_formatting.rb](lib/active_merchant/billing/credit_card_formatting.rb)
- [lib/active_merchant/billing/credit_card_methods.rb](lib/active_merchant/billing/credit_card_methods.rb)
- [lib/active_merchant/billing/gateways/mundipagg.rb](lib/active_merchant/billing/gateways/mundipagg.rb)
- [lib/active_merchant/version.rb](lib/active_merchant/version.rb)
- [shipit.rubygems.yml](shipit.rubygems.yml)
- [test/fixtures.yml](test/fixtures.yml)
- [test/remote/gateways/remote_mundipagg_test.rb](test/remote/gateways/remote_mundipagg_test.rb)
- [test/unit/credit_card_formatting_test.rb](test/unit/credit_card_formatting_test.rb)
- [test/unit/credit_card_methods_test.rb](test/unit/credit_card_methods_test.rb)
- [test/unit/credit_card_test.rb](test/unit/credit_card_test.rb)
- [test/unit/gateways/mundipagg_test.rb](test/unit/gateways/mundipagg_test.rb)

</details>



This page demonstrates fundamental Active Merchant operations through practical code examples. It covers setting up payment gateways, creating payment methods, processing transactions, and handling responses. For comprehensive gateway-specific documentation, see [Major Payment Gateways](#4) and [Regional & Specialty Gateways](#5). For detailed architecture information, see [Core Architecture](#3).

## Gateway Initialization

All payment processing begins with initializing a gateway instance. Each gateway requires specific credentials and configuration options.

```mermaid
graph TB
    App["Application Code"] --> Gateway["Gateway Instance"]
    Gateway --> Credentials["Gateway Credentials"]
    Gateway --> Config["Configuration Options"]
    
    subgraph "Gateway Types"
        Gateway --> TrustCommerce["TrustCommerceGateway"]
        Gateway --> Stripe["StripeGateway"] 
        Gateway --> Mundipagg["MundipaggGateway"]
        Gateway --> Braintree["BraintreeGateway"]
    end
    
    subgraph "Common Setup"
        Credentials --> Login["login/username"]
        Credentials --> Password["password/api_key"]
        Credentials --> Additional["merchant_id, etc."]
        Config --> Mode["test/live mode"]
        Config --> Currency["default currency"]
    end
```

**Basic Gateway Setup Example:**

```ruby
# Set test mode globally
ActiveMerchant::Billing::Base.mode = :test

# Initialize a specific gateway
gateway = ActiveMerchant::Billing::TrustCommerceGateway.new(
  login: 'TestMerchant',
  password: 'password'
)
```

**Sources:** [README.md:52-57](), [lib/active_merchant/billing/gateways/mundipagg.rb:31-34]()

## Creating Payment Methods

The `CreditCard` class represents payment method information and provides validation capabilities.

```mermaid
graph LR
    CC["CreditCard"] --> Number["number"]
    CC --> Expiry["month/year"]
    CC --> Name["first_name/last_name"]
    CC --> CVV["verification_value"]
    CC --> Brand["brand"]
    
    subgraph "Validation Methods"
        CC --> Validate["validate()"]
        CC --> ValidNumber["valid_number?()"]
        CC --> BrandDetect["brand?()"]
    end
    
    subgraph "Display Methods"
        CC --> Display["display_number()"]
        CC --> FirstDigits["first_digits()"]
        CC --> LastDigits["last_digits()"]
    end
```

**Credit Card Creation Example:**

```ruby
# Create a credit card object
credit_card = ActiveMerchant::Billing::CreditCard.new(
  first_name:         'Bob',
  last_name:          'Bobsen', 
  number:             '4242424242424242',
  month:              '8',
  year:               Time.now.year + 1,
  verification_value: '000'
)

# Validate the card
errors = credit_card.validate
if errors.empty?
  puts "Card is valid"
  puts "Brand: #{credit_card.brand}"           # => "visa"  
  puts "Display: #{credit_card.display_number}" # => "XXXX-XXXX-XXXX-4242"
else
  puts "Validation errors: #{errors}"
end
```

**Sources:** [README.md:63-69](), [lib/active_merchant/billing/credit_card.rb:60-71](), [lib/active_merchant/billing/credit_card.rb:327-329]()

## Transaction Processing Flow

Active Merchant supports standard payment operations with a consistent interface across all gateways.

```mermaid
flowchart TD
    Start["Application"] --> Amount["Set Amount in Cents"]
    Amount --> Payment["Create Payment Method"]
    Payment --> Options["Set Transaction Options"]
    
    Options --> TxnType{"Transaction Type"}
    
    TxnType -->|"One-step"| Purchase["gateway.purchase()"]
    TxnType -->|"Two-step"| Authorize["gateway.authorize()"]
    
    Authorize --> Capture["gateway.capture()"]
    
    Purchase --> Response["Response Object"]
    Capture --> Response
    
    Response --> Success{"response.success?"}
    Success -->|"Yes"| HandleSuccess["Process Success"]
    Success -->|"No"| HandleError["Handle Error"]
    
    HandleSuccess --> Authorization["response.authorization"]
    HandleSuccess --> Message["response.message"]
    
    HandleError --> ErrorMsg["response.message"]
    HandleError --> ErrorCode["response.error_code"]
```

### Purchase Transaction

A purchase immediately charges the payment method:

```ruby
# Amount in cents ($10.00)
amount = 1000

# Process immediate purchase
response = gateway.purchase(amount, credit_card)

if response.success?
  puts "Successfully charged $#{sprintf("%.2f", amount / 100)}"
  puts "Authorization: #{response.authorization}"
  puts "Message: #{response.message}"
else
  puts "Transaction failed: #{response.message}"
end
```

### Authorize and Capture

Authorization reserves funds, capture actually charges them:

```ruby
# Reserve funds
auth_response = gateway.authorize(amount, credit_card)

if auth_response.success?
  puts "Authorized: #{auth_response.authorization}"
  
  # Later, capture the funds
  capture_response = gateway.capture(amount, auth_response.authorization)
  
  if capture_response.success?
    puts "Captured successfully"
  else
    puts "Capture failed: #{capture_response.message}"
  end
end
```

**Sources:** [README.md:74-81](), [lib/active_merchant/billing/gateways/mundipagg.rb:36-44](), [lib/active_merchant/billing/gateways/mundipagg.rb:47-56]()

## Response Handling

All gateway operations return `Response` objects with standardized methods for checking status and extracting information.

```mermaid
classDiagram
    class Response {
        +success: Boolean
        +message: String
        +authorization: String
        +test: Boolean
        +avs_result: Hash
        +cvv_result: Hash
        +params: Hash
        +error_code: String
    }
    
    Response --> Success["Success Path"]
    Response --> Failure["Failure Path"]
    
    Success --> Authorization["Extract authorization"]
    Success --> ProcessOrder["Complete order"]
    
    Failure --> ErrorCode["Check error_code"]
    Failure --> Message["Display message"]
    Failure --> Retry["Retry or decline"]
```

**Response Processing Example:**

```ruby
response = gateway.purchase(amount, credit_card, options)

# Check transaction result
if response.success?
  # Success handling
  authorization = response.authorization
  transaction_id = response.params['transaction_id']
  
  # Store authorization for future operations (refunds, etc.)
  order.update!(
    authorization: authorization,
    transaction_id: transaction_id,
    status: 'paid'
  )
  
else
  # Error handling
  error_code = response.error_code
  error_message = response.message
  
  logger.error "Payment failed: #{error_code} - #{error_message}"
  
  # Display user-friendly error
  case error_code
  when 'card_declined'
    flash[:error] = "Your card was declined. Please try a different card."
  when 'insufficient_funds'
    flash[:error] = "Insufficient funds. Please check your account balance."
  else
    flash[:error] = "Payment processing error. Please try again."
  end
end

# Test mode detection
if response.test?
  puts "This was a test transaction"
end
```

**Sources:** [lib/active_merchant/billing/credit_card_methods.rb:324-351]()

## Transaction Options

Most gateway operations accept an options hash for additional transaction data:

| Option | Purpose | Example |
|--------|---------|---------|
| `order_id` | Merchant order reference | `'12345'` |
| `description` | Transaction description | `'Widget purchase'` |
| `billing_address` | Customer billing address | `address()` hash |
| `shipping_address` | Shipping address | `address()` hash |
| `email` | Customer email | `'user@example.com'` |
| `currency` | Transaction currency | `'USD'` |

**Options Example:**

```ruby
options = {
  order_id: '12345',
  description: 'Online store purchase',
  billing_address: {
    name:     'Bob Bobsen',
    address1: '123 Main St',
    city:     'Springfield', 
    state:    'IL',
    zip:      '62701',
    country:  'US'
  },
  email: 'bob@example.com',
  currency: 'USD'
}

response = gateway.purchase(amount, credit_card, options)
```

**Sources:** [test/unit/gateways/mundipagg_test.rb:35-40](), [test/remote/gateways/remote_mundipagg_test.rb:19-25]()

## Error Handling Patterns

Active Merchant provides consistent error handling across different gateway implementations:

```mermaid
graph TD
    Transaction["Gateway Transaction"] --> Response["Response Object"]
    
    Response --> CheckSuccess{"response.success?"}
    
    CheckSuccess -->|"false"| ErrorType{"Error Type"}
    
    ErrorType --> NetworkError["Network/Connection Error"]
    ErrorType --> ValidationError["Validation Error"] 
    ErrorType --> GatewayError["Gateway Error"]
    ErrorType --> CardError["Card Error"]
    
    NetworkError --> Retry["Retry Logic"]
    ValidationError --> Fix["Fix Input Data"]
    GatewayError --> LogError["Log & Alert"]
    CardError --> UserMessage["User-Friendly Message"]
    
    CheckSuccess -->|"true"| ProcessSuccess["Process Success"]
```

**Error Handling Implementation:**

```ruby
begin
  response = gateway.purchase(amount, credit_card, options)
  
  if response.success?
    # Process successful transaction
    handle_successful_payment(response)
  else
    # Handle business logic errors
    handle_payment_error(response)
  end
  
rescue ActiveMerchant::ConnectionError => e
  # Network connectivity issues
  logger.error "Gateway connection failed: #{e.message}"
  retry_payment_later
  
rescue ActiveMerchant::ResponseError => e  
  # Invalid gateway response
  logger.error "Gateway response error: #{e.message}"
  alert_administrators
  
rescue StandardError => e
  # Unexpected errors
  logger.error "Unexpected payment error: #{e.message}"
  raise
end

def handle_payment_error(response)
  case response.error_code
  when 'card_declined', 'insufficient_funds'
    # Customer can retry with different card
    show_user_error(response.message)
  when 'invalid_amount', 'currency_not_supported'
    # Configuration or coding error
    alert_developers(response.message)
  else
    # Generic failure
    show_generic_error
  end
end
```

**Sources:** [lib/active_merchant/billing/gateways/mundipagg.rb:13-29](), [test/unit/gateways/mundipagg_test.rb:129-136]()

## Multi-Response Operations

Some operations like `verify` use multiple API calls and return `MultiResponse` objects:

```ruby
# Verify card with auth + void
response = gateway.verify(credit_card, options)

if response.success?
  puts "Card verification successful"
  
  # Access individual responses
  response.responses.each_with_index do |resp, i|
    puts "Step #{i+1}: #{resp.message}"
  end
else
  puts "Card verification failed: #{response.message}"
end
```

**Sources:** [lib/active_merchant/billing/gateways/mundipagg.rb:86-91]()

This covers the essential patterns for using Active Merchant in payment processing applications. Each gateway may have specific features and requirements, but these fundamental operations remain consistent across the platform.

---

# Page: Core Architecture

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

# Page: Gateway Base Class

# Gateway Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing.rb](lib/active_merchant/billing.rb)
- [lib/active_merchant/billing/gateway.rb](lib/active_merchant/billing/gateway.rb)
- [lib/active_merchant/billing/gateways/adyen.rb](lib/active_merchant/billing/gateways/adyen.rb)
- [lib/active_merchant/billing/gateways/braintree_blue.rb](lib/active_merchant/billing/gateways/braintree_blue.rb)
- [lib/active_merchant/billing/gateways/global_collect.rb](lib/active_merchant/billing/gateways/global_collect.rb)
- [lib/active_merchant/versionable.rb](lib/active_merchant/versionable.rb)
- [test/remote/gateways/remote_adyen_test.rb](test/remote/gateways/remote_adyen_test.rb)
- [test/remote/gateways/remote_braintree_blue_test.rb](test/remote/gateways/remote_braintree_blue_test.rb)
- [test/remote/gateways/remote_global_collect_test.rb](test/remote/gateways/remote_global_collect_test.rb)
- [test/unit/gateways/adyen_test.rb](test/unit/gateways/adyen_test.rb)
- [test/unit/gateways/braintree_blue_test.rb](test/unit/gateways/braintree_blue_test.rb)
- [test/unit/gateways/global_collect_test.rb](test/unit/gateways/global_collect_test.rb)
- [test/unit/versionable_test.rb](test/unit/versionable_test.rb)

</details>



## Purpose and Scope

The Gateway Base Class serves as the foundation for all payment gateway implementations in Active Merchant. It provides a standardized interface, common functionality, and configuration patterns that ensure consistent behavior across 100+ different payment processors. This document covers the base `Gateway` class structure, standard methods, error handling, and implementation patterns.

For information about specific gateway implementations, see [Major Payment Gateways](#4) and [Regional & Specialty Gateways](#5). For details about payment method handling, see [Credit Cards & Payment Methods](#3.2).

## Class Hierarchy and Module Structure

The `Gateway` class forms the base of Active Merchant's payment processing architecture through inheritance and module composition:

```mermaid
classDiagram
    class Gateway {
        <<abstract base>>
        +purchase(money, credit_card, options)
        +authorize(money, credit_card, options)
        +capture(money, authorization, options)
        +void(identification, options)
        +refund(money, identification, options)
        +verify(credit_card, options)
        +store(credit_card, options)
        +unstore(identification, options)
        +supports_scrubbing?()
        +supports_network_tokenization?()
    }
    
    class PostsData {
        <<module>>
        +ssl_post()
        +ssl_get()
        +handle_response()
    }
    
    class CreditCardFormatting {
        <<module>>
        +format()
        +normalize()
    }
    
    class Versionable {
        <<module>>
        +version()
        +fetch_version()
    }
    
    class AdyenGateway {
        +authorize()
        +capture()
        +purchase()
        +supports_network_tokenization?()
    }
    
    class BraintreeBlueGateway {
        +authorize()
        +capture()
        +purchase()
        +supports_network_tokenization?()
    }
    
    class GlobalCollectGateway {
        +authorize()
        +capture()
        +purchase()
    }
    
    Gateway <|-- AdyenGateway
    Gateway <|-- BraintreeBlueGateway
    Gateway <|-- GlobalCollectGateway
    PostsData <|-- Gateway
    CreditCardFormatting <|-- Gateway
    Versionable <|-- Gateway
```

**Sources:** [lib/active_merchant/billing/gateway.rb:55-59](), [lib/active_merchant/billing/gateways/adyen.rb:3](), [lib/active_merchant/billing/gateways/braintree_blue.rb:40](), [lib/active_merchant/billing/gateways/global_collect.rb:3]()

## Standard Gateway Interface

All gateway implementations must provide a consistent set of transaction methods. The Gateway base class defines the expected interface through documentation and provides utility methods:

```mermaid
flowchart TD
    Client["Client Application"] --> Gateway["Gateway Instance"]
    
    Gateway --> Purchase["purchase(money, payment, options)"]
    Gateway --> Authorize["authorize(money, payment, options)"]
    Gateway --> Capture["capture(money, authorization, options)"]
    Gateway --> Void["void(identification, options)"]
    Gateway --> Refund["refund(money, identification, options)"]
    Gateway --> Verify["verify(credit_card, options)"]
    Gateway --> Store["store(credit_card, options)"]
    Gateway --> Unstore["unstore(identification, options)"]
    
    Purchase --> Response["Response Object"]
    Authorize --> Response
    Capture --> Response
    Void --> Response
    Refund --> Response
    Verify --> Response
    Store --> Response
    Unstore --> Response
    
    Response --> Success["success?"]
    Response --> Message["message"]
    Response --> Authorization["authorization"]
    Response --> ErrorCode["error_code"]
```

### Core Transaction Methods

The standard transaction methods form the primary interface for payment processing:

| Method | Purpose | Required Parameters | Returns |
|--------|---------|-------------------|---------|
| `purchase` | Complete payment in one step | `money`, `payment`, `options` | `Response` |
| `authorize` | Reserve funds without capture | `money`, `payment`, `options` | `Response` |
| `capture` | Capture previously authorized funds | `money`, `authorization`, `options` | `Response` |
| `void` | Cancel uncaptured authorization | `identification`, `options` | `Response` |
| `refund` | Return captured funds | `money`, `identification`, `options` | `Response` |
| `verify` | Validate payment method | `credit_card`, `options` | `Response` |

**Sources:** [lib/active_merchant/billing/gateway.rb:11-24]()

### Optional Storage Methods

Some gateways support storing payment methods for future use:

- `store(credit_card, options = {})` - Store payment method securely
- `unstore(identification, options = {})` - Remove stored payment method

**Sources:** [lib/active_merchant/billing/gateway.rb:21-23]()

## Gateway Configuration and Class Attributes

The Gateway base class provides a configuration system using class attributes that subclasses can override:

```mermaid
graph TD
    Gateway["Gateway Base Class"] --> MoneyFormat["money_format"]
    Gateway --> DefaultCurrency["default_currency"]
    Gateway --> SupportedCardtypes["supported_cardtypes"]
    Gateway --> CurrenciesWithoutFractions["currencies_without_fractions"]
    Gateway --> HomepageUrl["homepage_url"]
    Gateway --> DisplayName["display_name"]
    Gateway --> TestUrl["test_url"]
    Gateway --> LiveUrl["live_url"]
    
    MoneyFormat --> Dollars[":dollars - '12.50'"]
    MoneyFormat --> Cents[":cents - '1250'"]
    
    SupportedCardtypes --> VisaMaster["[:visa, :master, ...]"]
    
    CurrenciesWithoutFractions --> JPY["'JPY', 'KRW', etc."]
```

### Key Configuration Attributes

- **`money_format`**: Controls amount formatting (`:dollars` or `:cents`)
- **`default_currency`**: Default transaction currency if none specified
- **`supported_cardtypes`**: Array of supported card brand symbols
- **`currencies_without_fractions`**: Currencies that don't use decimal places
- **`test_url` / `live_url`**: Gateway endpoint URLs for different environments

**Sources:** [lib/active_merchant/billing/gateway.rb:115-136]()

## Standardized Error Handling

The Gateway class defines standard error codes that provide consistent error reporting across all gateway implementations:

```mermaid
graph LR
    GatewayErrors["STANDARD_ERROR_CODE"] --> CardErrors["Card Validation Errors"]
    GatewayErrors --> ProcessingErrors["Processing Errors"]
    GatewayErrors --> ConfigErrors["Configuration Errors"]
    
    CardErrors --> IncorrectNumber["incorrect_number"]
    CardErrors --> InvalidCvc["invalid_cvc"]
    CardErrors --> ExpiredCard["expired_card"]
    CardErrors --> CardDeclined["card_declined"]
    
    ProcessingErrors --> ProcessingError["processing_error"]
    ProcessingErrors --> CallIssuer["call_issuer"]
    ProcessingErrors --> PickupCard["pickup_card"]
    
    ConfigErrors --> ConfigError["config_error"]
    ConfigErrors --> UnsupportedFeature["unsupported_feature"]
```

### Standard Error Code Categories

| Category | Error Codes | Description |
|----------|-------------|-------------|
| Card Validation | `incorrect_number`, `invalid_cvc`, `expired_card` | Issues with card data format or validity |
| Processing | `processing_error`, `call_issuer`, `pickup_card` | Transaction processing failures |
| Configuration | `config_error`, `unsupported_feature` | Gateway setup or capability issues |
| Address Verification | `incorrect_zip`, `incorrect_address` | Billing address validation failures |

**Sources:** [lib/active_merchant/billing/gateway.rb:63-101]()

## Implementation Patterns

### Gateway Initialization Pattern

All gateways follow a consistent initialization pattern using required credentials:

```mermaid
sequenceDiagram
    participant Client
    participant Gateway
    participant Credentials
    
    Client->>Gateway: new(options)
    Gateway->>Gateway: requires!(options, :key1, :key2)
    Gateway->>Credentials: store credentials
    Gateway->>Gateway: super(options)
    Gateway-->>Client: gateway instance
```

Example implementations show this pattern:
- AdyenGateway requires `:username`, `:password`, `:merchant_account`
- BraintreeBlueGateway requires `:merchant_id`, `:public_key`, `:private_key`
- GlobalCollectGateway requires `:merchant_id`, `:api_key_id`, `:secret_api_key`

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:38-42](), [lib/active_merchant/billing/gateways/braintree_blue.rb:55-57](), [lib/active_merchant/billing/gateways/global_collect.rb:25-28]()

### Feature Support Detection

Gateways can declare support for optional features through boolean methods:

- `supports_scrubbing?()` - Can remove sensitive data from logs
- `supports_network_tokenization?()` - Handles Apple Pay/Google Pay tokens

```ruby
# Default implementations return false
def supports_scrubbing?
  false
end

def supports_network_tokenization?
  false
end
```

**Sources:** [lib/active_merchant/billing/gateway.rb:191-202]()

### Version Management

The Gateway class includes the `Versionable` module for API version tracking:

```mermaid
graph TD
    Versionable["Versionable Module"] --> ClassMethod["version(version, feature)"]
    Versionable --> FetchMethod["fetch_version(feature)"]
    
    ClassMethod --> DefaultAPI["version('v1') - default_api"]
    ClassMethod --> CustomFeature["version('2.0', :payment_api)"]
    
    FetchMethod --> GetDefault["fetch_version() # default_api"]
    FetchMethod --> GetCustom["fetch_version(:payment_api)"]
```

Example usage in gateways:
- `version 'v68', :payment_api` (Adyen)
- `version Braintree::Configuration::API_VERSION` (Braintree)

**Sources:** [lib/active_merchant/versionable.rb:16-22](), [lib/active_merchant/billing/gateways/adyen.rb:20-22](), [lib/active_merchant/billing/gateways/braintree_blue.rb:46-47]()

---

# Page: Credit Cards & Payment Methods

# Credit Cards & Payment Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/credit_card.rb](lib/active_merchant/billing/credit_card.rb)
- [lib/active_merchant/billing/credit_card_formatting.rb](lib/active_merchant/billing/credit_card_formatting.rb)
- [lib/active_merchant/billing/credit_card_methods.rb](lib/active_merchant/billing/credit_card_methods.rb)
- [lib/active_merchant/billing/gateways/elavon.rb](lib/active_merchant/billing/gateways/elavon.rb)
- [lib/active_merchant/billing/gateways/mundipagg.rb](lib/active_merchant/billing/gateways/mundipagg.rb)
- [lib/active_merchant/billing/gateways/viaklix.rb](lib/active_merchant/billing/gateways/viaklix.rb)
- [lib/active_merchant/billing/network_tokenization_credit_card.rb](lib/active_merchant/billing/network_tokenization_credit_card.rb)
- [test/remote/gateways/remote_elavon_test.rb](test/remote/gateways/remote_elavon_test.rb)
- [test/remote/gateways/remote_mundipagg_test.rb](test/remote/gateways/remote_mundipagg_test.rb)
- [test/remote/gateways/remote_viaklix_test.rb](test/remote/gateways/remote_viaklix_test.rb)
- [test/unit/credit_card_formatting_test.rb](test/unit/credit_card_formatting_test.rb)
- [test/unit/credit_card_methods_test.rb](test/unit/credit_card_methods_test.rb)
- [test/unit/credit_card_test.rb](test/unit/credit_card_test.rb)
- [test/unit/gateways/elavon_test.rb](test/unit/gateways/elavon_test.rb)
- [test/unit/gateways/mundipagg_test.rb](test/unit/gateways/mundipagg_test.rb)
- [test/unit/gateways/viaklix_test.rb](test/unit/gateways/viaklix_test.rb)
- [test/unit/network_tokenization_credit_card_test.rb](test/unit/network_tokenization_credit_card_test.rb)

</details>



This page covers the credit card and payment method handling within Active Merchant, including the core `CreditCard` class, payment method validation, brand detection, and specialized payment types like network tokenization and mobile wallets.

For information about specific gateway implementations that process these payment methods, see [Major Payment Gateways](#4) and [Regional & Specialty Gateways](#5). For details on the base Gateway architecture, see [Gateway Base Class](#3.1).

## Core Credit Card Architecture

**Credit Card Class Hierarchy and Relationships**

```mermaid
classDiagram
    class Model {
        +initialize(attributes)
        +validate()
        +errors_hash(errors)
    }
    
    class CreditCardMethods {
        <<module>>
        +brand?(number)
        +valid_number?(number)
        +valid_month?(month)
        +valid_expiry_year?(year)
        +valid_card_verification_value?(cvv, brand)
        +first_digits(number)
        +last_digits(number)
        +mask(number)
        +electron?(number)
    }
    
    class CreditCard {
        +number: String
        +month: Integer
        +year: Integer
        +brand: String
        +first_name: String
        +last_name: String
        +verification_value: String
        +track_data: String
        +icc_data: String
        +manual_entry: Boolean
        +validate()
        +display_number()
        +expired?()
        +name()
        +emv?()
        +network_token?()
        +mobile_wallet?()
        +encrypted_wallet?()
    }
    
    class NetworkTokenizationCreditCard {
        +payment_cryptogram: String
        +eci: String
        +transaction_id: String
        +metadata: Hash
        +payment_data: Hash
        +source: Symbol
        +network_token?()
        +mobile_wallet?()
        +encrypted_wallet?()
    }
    
    class CreditCardFormatting {
        <<module>>
        +expdate(credit_card)
        +strftime_yyyymm(credit_card)
        +format(number, option)
    }
    
    Model <|-- CreditCard
    CreditCard <|-- NetworkTokenizationCreditCard
    CreditCard --> CreditCardMethods : includes
    CreditCard --> CreditCardFormatting : uses
```

Sources: [lib/active_merchant/billing/credit_card.rb:73-471](), [lib/active_merchant/billing/credit_card_methods.rb:1-571](), [lib/active_merchant/billing/network_tokenization_credit_card.rb:1-51](), [lib/active_merchant/billing/credit_card_formatting.rb:1-28]()

## Credit Card Class Structure

The `CreditCard` class serves as the primary representation of payment card data in Active Merchant. It inherits from the `Model` base class and includes the `CreditCardMethods` module for validation and utility functions.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `number` | String | Card number, automatically filtered of non-digits |
| `month` | Integer | Expiry month (1-12) |
| `year` | Integer | Expiry year |
| `brand` | String | Card brand (auto-detected or manually set) |
| `first_name` | String | Cardholder first name |
| `last_name` | String | Cardholder last name |
| `verification_value` | String | CVV/CVC security code |
| `track_data` | String | Magnetic stripe data |
| `icc_data` | String | EMV chip data (BER-encoded TLV) |
| `manual_entry` | Boolean | Whether card was manually entered |
| `read_method` | String | Source of card data (contactless, chip, etc.) |
| `encrypted_pin_cryptogram` | String | Encrypted PIN data |
| `encrypted_pin_ksn` | String | PIN encryption key serial number |

Sources: [lib/active_merchant/billing/credit_card.rb:87-246]()

### Validation Configuration

Card validation is controlled by class-level settings:

```ruby
CreditCard.require_verification_value = true  # Require CVV globally
CreditCard.require_name = true               # Require cardholder name globally
```

Individual instances can override these requirements:

```ruby
card.require_verification_value = false  # Override for this card only
```

The `validate()` method returns a hash of validation errors, with special handling for the 'bogus' card brand which skips most validations for testing purposes.

Sources: [lib/active_merchant/billing/credit_card.rb:78-86](), [lib/active_merchant/billing/credit_card.rb:184-202](), [lib/active_merchant/billing/credit_card.rb:342-352]()

## Card Brand Detection and Validation

Active Merchant supports automatic detection of over 40 card brands through the `CreditCardMethods` module using BIN (Bank Identification Number) ranges.

### Brand Detection Flow

**Card Brand Detection Process**

```mermaid
flowchart TD
    CardNumber["Card Number"] --> TestMode{"Test Mode?"}
    TestMode -->|Yes| TestCards["Test Card Numbers: 1,2,3,success,failure,error"]
    TestMode -->|No| BrandDetection["CARD_COMPANY_DETECTORS"]
    
    TestCards --> Bogus["Return 'bogus'"]
    
    BrandDetection --> Visa["visa: ^4\\d{12}(\\d{3})?(\\d{3})?$"]
    BrandDetection --> Master["master: BIN ranges + size check"]
    BrandDetection --> Amex["american_express: ^3[47]\\d{13}$"]
    BrandDetection --> Discover["discover: BIN patterns"]
    BrandDetection --> Regional["40+ Regional Brands"]
    
    Visa --> ValidateCard["Validate with Algorithm"]
    Master --> ValidateCard
    Amex --> ValidateCard
    Discover --> ValidateCard
    Regional --> ValidateCard
    
    ValidateCard --> Luhn["Luhn Algorithm"]
    ValidateCard --> Custom["Brand-Specific Algorithms"]
    
    Luhn --> Result["Valid/Invalid"]
    Custom --> Result
    Bogus --> Result
```

Sources: [lib/active_merchant/billing/credit_card_methods.rb:7-60](), [lib/active_merchant/billing/credit_card_methods.rb:457-481]()

### Supported Card Brands

The `CARD_COMPANY_DETECTORS` hash contains brand detection logic for:

**Major International Brands:**
- `visa`, `master`, `american_express`, `discover`, `diners_club`, `jcb`

**Regional and Specialty Brands:**
- `maestro`, `dankort`, `elo`, `alelo`, `cabal`, `naranja`, `unionpay`
- `sodexo`, `vr`, `carnet`, `synchrony`, `routex`, `verve`, `mada`
- `bp_plus`, `passcard`, `edenred`, `anda`, `creditel`, `confiable`
- `olimpica`, `hipercard`, `panal`, `tuya`, `uatp`, `patagonia_365`, `tarjeta_sol`

Each brand uses specific BIN ranges defined in constants like `MASTERCARD_RANGES`, `ELO_RANGES`, `MAESTRO_BINS`, etc.

Sources: [lib/active_merchant/billing/credit_card_methods.rb:7-60](), [lib/active_merchant/billing/credit_card_methods.rb:115-307]()

### Validation Algorithms

The system implements multiple validation approaches:

**Luhn Algorithm** (primary method):
- Uses optimized byte-to-digit lookup tables (`BYTES_TO_DIGITS`, `BYTES_TO_DIGITS_DOUBLED`)
- Implements standard Luhn checksum validation
- Applied to most card brands

**Brand-Specific Algorithms:**
- **Naranja**: Custom weighted algorithm with specific multipliers
- **Creditel**: Unique validation using different multiplier sequence  
- **No Validation**: Brands like `alia`, `confiable`, `maestro_no_luhn`, `anda`, `tarjeta-d`, `hipercard`
- **Sodexo**: Some BINs bypass Luhn validation
- **BP Plus, Passcard, Edenred**: Use Luhn with non-zero check digit validation

Sources: [lib/active_merchant/billing/credit_card_methods.rb:466-568]()

## Network Tokenization and Mobile Wallets

The `NetworkTokenizationCreditCard` class extends `CreditCard` to support tokenized payment methods following the EMV Network Tokenization specification.

### Tokenization Architecture

**Network Tokenization Payment Sources**

```mermaid
graph TB
    subgraph "Payment Sources"
        ApplePay["apple_pay"]
        GooglePay["google_pay"] 
        AndroidPay["android_pay"]
        NetworkToken["network_token"]
    end
    
    subgraph "NetworkTokenizationCreditCard"
        Source["source: Symbol"]
        PaymentData["payment_data: Hash"]
        Cryptogram["payment_cryptogram: String"]
        ECI["eci: String"]
        TransactionID["transaction_id: String"]
        Metadata["metadata: Hash"]
    end
    
    subgraph "Detection Methods"
        NetworkTokenQ["network_token?()"]
        MobileWalletQ["mobile_wallet?()"]
        EncryptedWalletQ["encrypted_wallet?()"]
    end
    
    ApplePay --> Source
    GooglePay --> Source  
    AndroidPay --> Source
    NetworkToken --> Source
    
    Source --> PaymentData
    Source --> Cryptogram
    Source --> ECI
    Source --> TransactionID
    Source --> Metadata
    
    Source --> NetworkTokenQ
    PaymentData --> EncryptedWalletQ
    Source --> MobileWalletQ
```

Sources: [lib/active_merchant/billing/network_tokenization_credit_card.rb:17-44]()

### Payment Data Structure

For mobile wallet transactions, the `payment_data` contains encrypted payment information. The class relaxes validation requirements since these payment methods don't require traditional CVV or name validation:

```ruby
self.require_verification_value = false
self.require_name = false
```

### Type Detection Methods

| Method | Returns | Condition |
|--------|---------|-----------|
| `network_token?()` | Boolean | `source == :network_token` |
| `mobile_wallet?()` | Boolean | `source` in `[:apple_pay, :android_pay, :google_pay]` |
| `encrypted_wallet?()` | Boolean | `payment_data.present?` |
| `type()` | String | Always returns `'network_tokenization'` |

Sources: [lib/active_merchant/billing/network_tokenization_credit_card.rb:22-48]()

## Gateway Integration

Payment methods integrate with gateway implementations through standardized interfaces. Gateways check payment method types and extract appropriate data for their APIs.

### Payment Method Processing Flow

**Gateway Payment Method Handling**

```mermaid
sequenceDiagram
    participant Gateway as "Gateway"
    participant Payment as "Payment Method"
    participant Methods as "CreditCardMethods"
    participant Formatter as "CreditCardFormatting"
    
    Gateway->>Payment: "Receive payment method"
    Gateway->>Payment: "payment.is_a?(String)?"
    
    alt "String Token"
        Gateway->>Gateway: "Use stored token"
    else "NetworkTokenizationCreditCard"
        Gateway->>Payment: "payment.source"
        Gateway->>Payment: "payment.payment_data"
        Gateway->>Gateway: "add_network_token()"
    else "Traditional CreditCard"
        Gateway->>Methods: "valid_number?(payment.number)"
        Gateway->>Methods: "brand?(payment.number)"
        Gateway->>Formatter: "expdate(payment)"
        Gateway->>Gateway: "add_creditcard()"
    end
    
    Gateway->>Gateway: "Build request XML/JSON"
    Gateway->>Gateway: "Submit to processor"
```

Sources: [lib/active_merchant/billing/gateways/elavon.rb:197-228]()

### Example Implementation: Elavon Gateway

The Elavon gateway demonstrates multi-payment-type handling in `add_payment()`:

```ruby
def add_payment(xml, payment, options)
  if payment.is_a?(String) || options[:ssl_token]
    xml.ssl_token options[:ssl_token] || payment
  elsif payment.is_a?(NetworkTokenizationCreditCard)
    add_network_token(xml, payment)
  else
    add_creditcard(xml, payment, options)
  end
end
```

For network tokenization, wallet-specific handling:

```ruby
def add_network_token(xml, payment_method)
  payment = payment_method.payment_data.to_s&.gsub('=>', ':')
  case payment_method.source
  when :apple_pay
    xml.ssl_applepay_web url_encode(payment)
  when :google_pay
    xml.ssl_google_pay url_encode(payment)
  end
end
```

Sources: [lib/active_merchant/billing/gateways/elavon.rb:197-228]()

### Voucher Card Handling

Some gateways like Mundipagg handle voucher cards (Sodexo, VR, Alelo) differently from traditional credit cards:

```ruby
def voucher?(payment)
  return false if payment.is_a?(String)
  %w[sodexo vr].include? card_brand(payment)
end
```

This demonstrates how the brand detection system integrates with gateway-specific business logic.

Sources: [lib/active_merchant/billing/gateways/mundipagg.rb:205-209]()

## Card Number Formatting and Security

Active Merchant provides utilities for safely handling and displaying card data while maintaining PCI compliance.

### Display and Masking Methods

| Method | Example Input | Example Output | Purpose |
|--------|---------------|----------------|---------|
| `display_number()` | `"4242424242424242"` | `"XXXX-XXXX-XXXX-4242"` | Safe display |
| `last_digits()` | `"4242424242424242"` | `"4242"` | Last 4 digits |
| `first_digits()` | `"4242424242424242"` | `"424242"` | First 6 digits (BIN) |
| `mask(number)` | `"4242424242424242"` | `"XXXX-XXXX-XXXX-4242"` | Static masking |

### Number Filtering

The `CreditCard` class automatically filters non-digit characters from card numbers, with special handling for brands that allow spaces:

```ruby
BRANDS_WITH_SPACES_IN_NUMBER = %w(bp_plus)

def filter_number(value)
  regex = if allow_spaces_in_card?(value)
            /[^\d ]/
          else
            /[^\d]/
          end
  value.to_s.gsub(regex, '')
end
```

Sources: [lib/active_merchant/billing/credit_card.rb:317-337](), [lib/active_merchant/billing/credit_card.rb:76](), [lib/active_merchant/billing/credit_card.rb:384-391]()

## EMV and Contactless Support

Active Merchant supports EMV chip card transactions and contactless payments through specialized data fields.

### EMV Data Fields

| Field | Type | Purpose |
|-------|------|---------|
| `icc_data` | String | EMV chip transaction data (BER-encoded TLV) |
| `read_method` | String | How card data was obtained |
| `encrypted_pin_cryptogram` | String | Encrypted PIN ciphertext |
| `encrypted_pin_ksn` | String | PIN encryption key serial number |

### Read Method Descriptions

The `READ_METHOD_DESCRIPTIONS` constant maps read method codes to human-readable descriptions:

| Code | Description |
|------|-------------|
| `nil` | A card reader was not used |
| `'fallback_no_chip'` | Magstripe read because card has no chip |
| `'fallback_chip_error'` | Magstripe read because chip failed |
| `'contactless'` | Contactless EMV kernel |
| `'contactless_magstripe'` | Contactless non-EMV protocol |
| `'contact'` | Contact EMV protocol |
| `'contact_quickchip'` | Quickchip EMV kernel |

The `emv?()` method returns `true` when `icc_data` is present, indicating an EMV transaction.

Sources: [lib/active_merchant/billing/credit_card.rb:218-246](), [lib/active_merchant/billing/credit_card.rb:362-364]()

## Testing and Development Support

Active Merchant provides comprehensive testing capabilities for payment method development and integration testing.

### Test Mode Card Numbers

In test mode, the system accepts special card numbers for predictable testing scenarios:

```ruby
def valid_test_mode_card_number?(number)
  ActiveMerchant::Billing::Base.test? &&
    %w[1 2 3 success failure error].include?(number)
end
```

These numbers bypass normal validation and return the 'bogus' brand, which skips most validation checks.

### Bogus Card Brand

The 'bogus' brand allows complete bypass of validation for development and testing:

```ruby
# In validate method
return errors_hash(errors) if brand == 'bogus'
```

This enables developers to focus on integration logic without worrying about card validation details during initial development.

Sources: [lib/active_merchant/billing/credit_card_methods.rb:457-460](), [lib/active_merchant/billing/credit_card.rb:346]()

### Test Infrastructure

The test suite includes comprehensive coverage:

- **Unit tests**: Card validation, brand detection, formatting (`test/unit/credit_card_test.rb`, `test/unit/credit_card_methods_test.rb`)
- **Network tokenization tests**: Mobile wallet functionality (`test/unit/network_tokenization_credit_card_test.rb`)
- **Gateway integration tests**: Real payment method usage in gateway implementations (`test/unit/gateways/elavon_test.rb`)

The test infrastructure validates all supported card brands with real BIN ranges and ensures proper handling across different payment scenarios.

Sources: [test/unit/credit_card_test.rb:1-449](), [test/unit/credit_card_methods_test.rb:1-629](), [test/unit/network_tokenization_credit_card_test.rb:1-60]()

---

# Page: Response Objects & Error Handling

# Response Objects & Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing.rb](lib/active_merchant/billing.rb)
- [lib/active_merchant/billing/gateway.rb](lib/active_merchant/billing/gateway.rb)
- [lib/active_merchant/billing/gateways/adyen.rb](lib/active_merchant/billing/gateways/adyen.rb)
- [lib/active_merchant/billing/gateways/airwallex.rb](lib/active_merchant/billing/gateways/airwallex.rb)
- [lib/active_merchant/billing/gateways/braintree_blue.rb](lib/active_merchant/billing/gateways/braintree_blue.rb)
- [lib/active_merchant/billing/gateways/credorax.rb](lib/active_merchant/billing/gateways/credorax.rb)
- [lib/active_merchant/billing/gateways/global_collect.rb](lib/active_merchant/billing/gateways/global_collect.rb)
- [lib/active_merchant/billing/gateways/pay_trace.rb](lib/active_merchant/billing/gateways/pay_trace.rb)
- [lib/active_merchant/errors.rb](lib/active_merchant/errors.rb)
- [lib/active_merchant/versionable.rb](lib/active_merchant/versionable.rb)
- [test/remote/gateways/remote_adyen_test.rb](test/remote/gateways/remote_adyen_test.rb)
- [test/remote/gateways/remote_airwallex_test.rb](test/remote/gateways/remote_airwallex_test.rb)
- [test/remote/gateways/remote_braintree_blue_test.rb](test/remote/gateways/remote_braintree_blue_test.rb)
- [test/remote/gateways/remote_credorax_test.rb](test/remote/gateways/remote_credorax_test.rb)
- [test/remote/gateways/remote_global_collect_test.rb](test/remote/gateways/remote_global_collect_test.rb)
- [test/remote/gateways/remote_pay_trace_test.rb](test/remote/gateways/remote_pay_trace_test.rb)
- [test/unit/gateways/adyen_test.rb](test/unit/gateways/adyen_test.rb)
- [test/unit/gateways/airwallex_test.rb](test/unit/gateways/airwallex_test.rb)
- [test/unit/gateways/braintree_blue_test.rb](test/unit/gateways/braintree_blue_test.rb)
- [test/unit/gateways/credorax_test.rb](test/unit/gateways/credorax_test.rb)
- [test/unit/gateways/global_collect_test.rb](test/unit/gateways/global_collect_test.rb)
- [test/unit/gateways/pay_trace_test.rb](test/unit/gateways/pay_trace_test.rb)
- [test/unit/versionable_test.rb](test/unit/versionable_test.rb)

</details>



This document covers Active Merchant's response object architecture and error handling patterns. It explains how gateways return standardized response objects, how errors are mapped and handled across different payment processors, and the common patterns used for success/failure determination and result processing.

For information about the Gateway base class architecture, see [Gateway Base Class](#3.1). For details about specific gateway implementations, see [Major Payment Gateways](#4).

## Response Object Structure

Active Merchant uses a standardized `Response` class to encapsulate the results of all payment operations. Every gateway method (`purchase`, `authorize`, `capture`, `refund`, `void`, etc.) returns a `Response` object with consistent properties regardless of the underlying payment processor.

### Core Response Properties

The `Response` object provides several key properties that are populated by gateway implementations:

- `success` - Boolean indicating if the transaction succeeded
- `message` - Human-readable description of the result
- `params` - Hash containing the raw response data from the payment processor
- `authorization` - String identifier for referencing the transaction in future operations
- `test` - Boolean indicating if the transaction was processed in test mode
- `error_code` - Standardized error code when the transaction fails
- `avs_result` - Address Verification Service results
- `cvv_result` - Card Verification Value results
- `network_transaction_id` - Network-level transaction identifier for stored credentials

```mermaid
graph TB
    GatewayMethod["Gateway Method<br/>(purchase, authorize, etc.)"] --> Response["Response Object"]
    
    Response --> Success["success: Boolean"]
    Response --> Message["message: String"] 
    Response --> Params["params: Hash"]
    Response --> Authorization["authorization: String"]
    Response --> Test["test: Boolean"]
    Response --> ErrorCode["error_code: String"]
    Response --> AVSResult["avs_result: AVSResult"]
    Response --> CVVResult["cvv_result: CVVResult"]
    Response --> NetworkTxnId["network_transaction_id: String"]
    
    Params --> RawData["Raw processor response data"]
    Authorization --> FutureOps["Used for capture, refund, void"]
```

Sources: [lib/active_merchant/billing/gateway.rb:55-185](), [lib/active_merchant/billing/gateways/adyen.rb:860-871](), [lib/active_merchant/billing/gateways/braintree_blue.rb:418-425]()

## Standard Error Code Mapping

Active Merchant defines a standardized set of error codes that gateways map their processor-specific error responses to. This provides a consistent interface for handling common error scenarios across different payment processors.

### Standardized Error Codes

The base `Gateway` class defines these standard error codes:

| Error Code | Description | Common Scenarios |
|------------|-------------|------------------|
| `incorrect_number` | Card number format invalid | Does not comply with ISO/IEC 7812 |
| `invalid_number` | Card number not recognized | Processor couldn't match card |
| `invalid_expiry_date` | Expiry date format wrong | Incorrect formatting |
| `invalid_cvc` | Security code format wrong | 3-4 digit format violation |
| `expired_card` | Card is past expiry date | Date validation failure |
| `incorrect_cvc` | Security code doesn't match | Processor verification failed |
| `incorrect_zip` | ZIP code format wrong | Address verification issue |
| `incorrect_address` | Billing address mismatch | AVS verification failed |
| `card_declined` | Generic card decline | Processor refused transaction |
| `processing_error` | Gateway or processor error | System-level failure |
| `call_issuer` | Requires voice authorization | Manual intervention needed |
| `pickup_card` | Card should be confiscated | Fraud prevention measure |
| `config_error` | Gateway configuration issue | Merchant setup problem |
| `test_mode_live_card` | Live card used in test mode | Environment mismatch |
| `unsupported_feature` | Feature not supported | Gateway limitation |
| `invalid_amount` | Amount value invalid | Format or range issue |

```mermaid
graph LR
    ProcessorError["Processor-Specific<br/>Error Response"] --> Gateway["Gateway Implementation"]
    
    Gateway --> Mapping["Error Code Mapping"]
    
    Mapping --> StandardCode["Standardized<br/>Error Code"]
    
    subgraph Examples["Gateway Examples"]
        AdyenMap["Adyen:<br/>'101' → 'incorrect_number'"]
        BraintreeMap["Braintree:<br/>'81707' → 'invalid_cvc'"]
        CredoraxMap["Credorax:<br/>'14' → 'incorrect_number'"]
    end
    
    StandardCode --> Examples
```

Sources: [lib/active_merchant/billing/gateway.rb:83-101]()

## Gateway-Specific Error Handling Patterns

Different gateways implement error code mapping using various patterns, but all follow the same principle of converting processor-specific codes to standardized ones.

### Adyen Error Mapping

Adyen maintains a mapping table for their numeric response codes:

```mermaid
graph TB
    AdyenResponse["Adyen API Response"] --> ErrorExtraction["extract error code"]
    ErrorExtraction --> MappingLookup["STANDARD_ERROR_CODE_MAPPING lookup"]
    MappingLookup --> StandardError["Standard Error Code"]
    
    subgraph AdyenCodes["Adyen Code Examples"]
        Code101["'101' → incorrect_number"]
        Code103["'103' → invalid_cvc"] 
        Code131["'131' → incorrect_address"]
        Code100["'100' → invalid_amount"]
    end
    
    MappingLookup --> AdyenCodes
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:24-36](), [lib/active_merchant/billing/gateways/adyen.rb:866]()

### Braintree Error Handling

Braintree uses their SDK's result objects and extracts error information from multiple possible sources:

```mermaid
graph TB
    BraintreeResult["Braintree::Result"] --> CheckSuccess["result.success?"]
    
    CheckSuccess -->|false| ErrorSources["Multiple Error Sources"]
    CheckSuccess -->|true| SuccessFlow["Success Response"]
    
    ErrorSources --> ValidationErrors["result.errors"]
    ErrorSources --> VerificationErrors["result.credit_card_verification"]
    ErrorSources --> TransactionErrors["result.transaction.processor_response_code"]
    
    ValidationErrors --> ErrorMessage["Formatted Error Message"]
    VerificationErrors --> ErrorMessage
    TransactionErrors --> ErrorMessage
```

Sources: [lib/active_merchant/billing/gateways/braintree_blue.rb:403-413](), [lib/active_merchant/billing/gateways/braintree_blue.rb:492-510]()

### Credorax Response Processing

Credorax provides descriptive error messages through their response message mapping:

```mermaid
graph TB
    CredoraxResponse["Credorax Response"] --> StatusCheck["Check transaction status"]
    
    StatusCheck --> ResponseCode["Response Code"]
    ResponseCode --> MessageLookup["RESPONSE_MESSAGES lookup"]
    MessageLookup --> HumanMessage["Human-readable message"]
    
    subgraph CredoraxMessages["Example Messages"]
        Code00["'00' → 'Approved or completed successfully'"]
        Code14["'14' → 'Invalid card number'"]
        Code51["'51' → 'Insufficient funds'"]
        Code91["'91' → 'Issuer not available'"]
    end
    
    MessageLookup --> CredoraxMessages
```

Sources: [lib/active_merchant/billing/gateways/credorax.rb:37-134]()

## Response Creation Patterns

Gateways follow consistent patterns when creating `Response` objects, typically within a `commit` method that handles the final processing of API responses.

### Standard Response Creation Flow

```mermaid
sequenceDiagram
    participant Gateway as "Gateway Method"
    participant Commit as "commit()"
    participant Parser as "Response Parser"
    participant Response as "Response Object"
    
    Gateway->>Commit: API request data
    Commit->>Parser: Raw API response
    Parser->>Parser: Extract success/failure
    Parser->>Parser: Extract message
    Parser->>Parser: Map error codes
    Parser->>Parser: Extract authorization
    Parser->>Parser: Process AVS/CVV
    Parser->>Response: Create Response object
    Response->>Gateway: Return standardized response
```

### Adyen Response Creation

Adyen's `commit` method demonstrates the typical pattern:

```mermaid
graph TB
    APICall["ssl_post(url, data, headers)"] --> ParseResponse["parse(raw_response)"]
    ParseResponse --> SuccessCheck["success_from(action, response)"]
    ParseResponse --> MessageExtract["message_from(action, response)"]
    ParseResponse --> AuthExtract["authorization_from(response)"]
    ParseResponse --> ErrorCodeExtract["error_code_from(response)"]
    ParseResponse --> AVSExtract["avs_code_from(response)"]
    ParseResponse --> CVVExtract["cvv_result_from(response)"]
    
    SuccessCheck --> ResponseObject["Response.new(...)"]
    MessageExtract --> ResponseObject
    AuthExtract --> ResponseObject
    ErrorCodeExtract --> ResponseObject
    AVSExtract --> ResponseObject
    CVVExtract --> ResponseObject
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:850-871]()

## AVS and CVV Result Processing

Active Merchant provides specialized result objects for Address Verification Service (AVS) and Card Verification Value (CVV) responses, which require mapping from processor-specific codes to standardized formats.

### AVS Result Mapping

Many gateways maintain mapping tables to convert processor AVS codes to standard codes:

```mermaid
graph LR
    ProcessorAVS["Processor AVS Code"] --> GatewayMapping["Gateway AVS Mapping"]
    GatewayMapping --> StandardAVS["Standard AVS Code"]
    StandardAVS --> AVSResult["AVSResult Object"]
    
    subgraph AdyenAVSCodes["Adyen AVS Examples"]
        A1["'1' → 'A' (Address match, ZIP no)"]
        A7["'7' → 'D' (Both match)"]
        A2["'2' → 'N' (Neither match)"]
    end
    
    GatewayMapping --> AdyenAVSCodes
```

### CVV Result Mapping

Similar patterns apply to CVV result processing:

```mermaid
graph LR
    ProcessorCVV["Processor CVV Code"] --> GatewayMapping["Gateway CVV Mapping"]
    GatewayMapping --> StandardCVV["Standard CVV Code"]
    StandardCVV --> CVVResult["CVVResult Object"]
    
    subgraph AdyenCVVCodes["Adyen CVV Examples"]
        C1["'1' → 'M' (Matches)"]
        C2["'2' → 'N' (Does not match)"]
        C4["'4' → 'S' (Not provided but required)"]
    end
    
    GatewayMapping --> AdyenCVVCodes
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:209-247](), [lib/active_merchant/billing/gateways/adyen.rb:873-879]()

## Multi-Response Operations

Some payment operations require multiple API calls and use `MultiResponse` to aggregate results while maintaining the standard response interface.

### Purchase as Authorize + Capture

```mermaid
graph TB
    Purchase["gateway.purchase()"] --> MultiResponse["MultiResponse.run"]
    
    MultiResponse --> AuthorizeStep["r.process { authorize() }"]
    MultiResponse --> CaptureStep["r.process { capture() }"]
    
    AuthorizeStep --> AuthResponse["Authorization Response"]
    CaptureStep --> CapResponse["Capture Response"]
    
    AuthResponse --> FinalResponse["Aggregated Response"]
    CapResponse --> FinalResponse
    
    FinalResponse --> AuthFromFirst["authorization from first"]
    FinalResponse --> SuccessFromBoth["success from both"]
```

### Verify as Authorize + Void

```mermaid
graph TB
    Verify["gateway.verify()"] --> MultiResponse["MultiResponse.run(:use_first_response)"]
    
    MultiResponse --> AuthorizeStep["r.process { authorize() }"]
    MultiResponse --> VoidStep["r.process(:ignore_result) { void() }"]
    
    AuthorizeStep --> AuthResponse["Authorization Response"]
    VoidStep --> VoidResponse["Void Response (ignored)"]
    
    AuthResponse --> FinalResponse["Final Response"]
    VoidResponse -.-> FinalResponse
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:44-52](), [lib/active_merchant/billing/gateways/braintree_blue.rb:179-183]()

## Error Handling Best Practices

### Response Success Checking

Always check the `success?` method rather than parsing individual fields:

```ruby
response = gateway.purchase(amount, credit_card, options)
if response.success?
  # Handle successful transaction
  puts "Transaction ID: #{response.authorization}"
else
  # Handle failure
  puts "Error: #{response.message}"
  puts "Error Code: #{response.error_code}" if response.error_code
end
```

### Gateway-Specific Error Information

Access gateway-specific error details through the `params` hash:

```ruby
if response.failure?
  case response.error_code
  when 'incorrect_number'
    # Handle invalid card number
  when 'insufficient_funds'
    # Handle insufficient funds
  else
    # Check gateway-specific details
    puts "Gateway response: #{response.params}"
  end
end
```

Sources: [test/unit/gateways/adyen_test.rb:158-167](), [test/unit/gateways/braintree_blue_test.rb:170-183]()

---

# Page: Major Payment Gateways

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

# Page: Stripe

# Stripe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/secure_pay_au.rb](lib/active_merchant/billing/gateways/secure_pay_au.rb)
- [lib/active_merchant/billing/gateways/simetrik.rb](lib/active_merchant/billing/gateways/simetrik.rb)
- [lib/active_merchant/billing/gateways/stripe.rb](lib/active_merchant/billing/gateways/stripe.rb)
- [lib/active_merchant/billing/gateways/stripe_payment_intents.rb](lib/active_merchant/billing/gateways/stripe_payment_intents.rb)
- [test/remote/gateways/remote_secure_pay_au_test.rb](test/remote/gateways/remote_secure_pay_au_test.rb)
- [test/remote/gateways/remote_simetrik_test.rb](test/remote/gateways/remote_simetrik_test.rb)
- [test/remote/gateways/remote_stripe_3ds_test.rb](test/remote/gateways/remote_stripe_3ds_test.rb)
- [test/remote/gateways/remote_stripe_payment_intents_test.rb](test/remote/gateways/remote_stripe_payment_intents_test.rb)
- [test/remote/gateways/remote_stripe_test.rb](test/remote/gateways/remote_stripe_test.rb)
- [test/test_helper.rb](test/test_helper.rb)
- [test/unit/gateways/secure_pay_au_test.rb](test/unit/gateways/secure_pay_au_test.rb)
- [test/unit/gateways/simetrik_test.rb](test/unit/gateways/simetrik_test.rb)
- [test/unit/gateways/stripe_payment_intents_test.rb](test/unit/gateways/stripe_payment_intents_test.rb)
- [test/unit/gateways/stripe_test.rb](test/unit/gateways/stripe_test.rb)

</details>



This document covers the Stripe payment gateway implementations in Active Merchant, including both the legacy Charges API and the modern Payment Intents API. It details the core transaction operations, payment method handling, advanced features like 3D Secure and network tokenization, and the testing infrastructure.

For information about other major payment gateways, see [Major Payment Gateways](#4). For network tokenization concepts that apply across gateways, see [Network Tokenization & Mobile Wallets](#6.1).

## Gateway Implementations

Active Merchant provides two Stripe gateway implementations that serve different use cases:

| Gateway Class | API Used | Primary Use Case |
|---------------|----------|------------------|
| `StripeGateway` | Charges API | Legacy integrations, simple transactions |
| `StripePaymentIntentsGateway` | Payment Intents API | Modern integrations, 3D Secure, complex payment flows |

### Gateway Class Hierarchy

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
    }
    
    class StripeGateway {
        +version: "2020-08-27"
        +live_url: "https://api.stripe.com/v1/"
        +supports_network_tokenization(): true
        +scrub(transcript)
        +store(payment, options)
        +unstore(identification, options)
        +verify(payment, options)
    }
    
    class StripePaymentIntentsGateway {
        +create_intent(money, payment_method, options)
        +confirm_intent(intent_id, payment_method, options)
        +show_intent(intent_id, options)
        +update_intent(money, intent_id, payment_method, options)
        +create_setup_intent(payment_method, options)
        +retrieve_setup_intent(setup_intent_id, options)
    }
    
    Gateway <|-- StripeGateway
    StripeGateway <|-- StripePaymentIntentsGateway
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:7-8](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:7-8]()

## Core Transaction Methods

### StripeGateway Transaction Flow

```mermaid
flowchart TD
    CreditCard["CreditCard/Token"] --> Purchase["purchase()"]
    CreditCard --> Authorize["authorize()"]
    
    Purchase --> ChargesAPI["POST /charges"]
    Authorize --> ChargesAPI
    
    ChargesAPI --> Response["Response Object"]
    
    Authorize --> Capture["capture(authorization)"]
    Capture --> CaptureAPI["POST /charges/{id}/capture"]
    CaptureAPI --> Response
    
    Purchase --> Refund["refund(money, authorization)"]
    Refund --> RefundAPI["POST /charges/{id}/refunds"]
    RefundAPI --> Response
    
    Authorize --> Void["void(authorization)"]
    Void --> VoidAPI["POST /charges/{id}/refunds"]
    VoidAPI --> Response
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:85-94](), [lib/active_merchant/billing/gateways/stripe.rb:104-113](), [lib/active_merchant/billing/gateways/stripe.rb:115-130](), [lib/active_merchant/billing/gateways/stripe.rb:132-139](), [lib/active_merchant/billing/gateways/stripe.rb:141-165]()

### StripePaymentIntentsGateway Transaction Flow

```mermaid
flowchart TD
    PaymentMethod["Payment Method"] --> CreateIntent["create_intent()"]
    CreateIntent --> IntentAPI["POST /payment_intents"]
    IntentAPI --> Intent["PaymentIntent Object"]
    
    Intent --> ConfirmIntent["confirm_intent()"]
    ConfirmIntent --> ConfirmAPI["POST /payment_intents/{id}/confirm"]
    ConfirmAPI --> SucceededIntent["Succeeded Intent"]
    
    Intent --> UpdateIntent["update_intent()"]
    UpdateIntent --> UpdateAPI["POST /payment_intents/{id}"]
    UpdateAPI --> UpdatedIntent["Updated Intent"]
    
    SucceededIntent --> CaptureIntent["capture()"]
    CaptureIntent --> CaptureIntentAPI["POST /payment_intents/{id}/capture"]
    CaptureIntentAPI --> CapturedIntent["Captured Intent"]
    
    Intent --> VoidIntent["void()"]
    VoidIntent --> CancelAPI["POST /payment_intents/{id}/cancel"]
    CancelAPI --> CanceledIntent["Canceled Intent"]
```

Sources: [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:20-70](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:81-97](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:142-166](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:216-229](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:231-235]()

## Payment Method Support

### Supported Payment Types

Both gateways support multiple payment method types:

| Payment Method | Class | StripeGateway | StripePaymentIntentsGateway |
|----------------|-------|---------------|----------------------------|
| Credit Cards | `CreditCard` | ✓ | ✓ |
| Network Tokens | `NetworkTokenizationCreditCard` | ✓ | ✓ |
| Apple Pay | `NetworkTokenizationCreditCard` (source: `:apple_pay`) | ✓ | ✓ |
| Google Pay | `NetworkTokenizationCreditCard` (source: `:google_pay`) | ✓ | ✓ |
| Bank Accounts | `Check` | ✓ (stored only) | ✓ (via legacy) |
| Stripe Tokens | `String` | ✓ | ✓ |

Sources: [lib/active_merchant/billing/gateways/stripe.rb:33](), [lib/active_merchant/billing/gateways/stripe.rb:270-272](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:331-333]()

### Payment Method Processing

```mermaid
flowchart TD
    PaymentInput["Payment Method Input"] --> TypeCheck{"Check Type"}
    
    TypeCheck -->|CreditCard| AddCard["add_creditcard()"]
    TypeCheck -->|NetworkTokenizationCreditCard| AddNetworkToken["add_network_token_info()"]
    TypeCheck -->|String Token| AddToken["extract_token_from_string()"]
    TypeCheck -->|Check| TokenizeBank["tokenize_bank_account()"]
    
    AddCard --> CardData["card[number, exp_month, exp_year, cvc]"]
    AddNetworkToken --> TokenData["payment_method_options[card][network_token]"]
    AddToken --> TokenReference["payment_method: token_id"]
    TokenizeBank --> BankToken["source: bank_token_id"]
    
    CardData --> StripeAPI["Stripe API Request"]
    TokenData --> StripeAPI
    TokenReference --> StripeAPI
    BankToken --> StripeAPI
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:451-498](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:514-525](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:527-539]()

## Configuration and Authentication

### Gateway Initialization

```mermaid
classDiagram
    class StripeGatewayConfig {
        +login: String
        +fee_refund_login: String
        +version: String
        +supported_countries: Array
        +supported_cardtypes: Array
        +default_currency: String
    }
    
    class StripePaymentIntentsConfig {
        +ALLOWED_METHOD_STATES: Array
        +ALLOWED_CANCELLATION_REASONS: Array
        +CREATE_INTENT_ATTRIBUTES: Array
        +CONFIRM_INTENT_ATTRIBUTES: Array
        +UPDATE_INTENT_ATTRIBUTES: Array
    }
    
    StripeGatewayConfig --> StripePaymentIntentsConfig : inherits
```

Both gateways require an API key (`login`) and support:
- **Supported Countries**: 30+ countries including US, CA, GB, AU, EU countries
- **Supported Card Types**: Visa, MasterCard, American Express, Discover, JCB, Diners Club, Maestro, UnionPay
- **Default Currency**: USD
- **API Version**: `2020-08-27`

Sources: [lib/active_merchant/billing/gateways/stripe.rb:30-37](), [lib/active_merchant/billing/gateways/stripe.rb:78-83](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:10-18]()

## Advanced Features

### Network Tokenization Support

Both gateways support network tokenization for secure payment processing:

```mermaid
flowchart LR
    ApplePay["Apple Pay Token"] --> NetworkToken["NetworkTokenizationCreditCard"]
    GooglePay["Google Pay Token"] --> NetworkToken
    NetworkToken["Network Token"] --> NetworkToken
    
    NetworkToken --> Cryptogram["payment_cryptogram"]
    NetworkToken --> ECI["eci (Electronic Commerce Indicator)"]
    NetworkToken --> Source["source (:apple_pay, :google_pay, :network_token)"]
    
    Cryptogram --> StripeAPI["Stripe API Request"]
    ECI --> StripeAPI
    Source --> StripeAPI
    
    StripeAPI --> TokenizedPayment["Tokenized Payment Processing"]
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:477-482](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:345-347](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:541-558]()

### 3D Secure Authentication

The Payment Intents gateway provides comprehensive 3D Secure support:

```mermaid
flowchart TD
    External3DS["External 3DS Data"] --> ThreeDSOptions["three_d_secure options"]
    
    ThreeDSOptions --> Version{"3DS Version"}
    Version -->|1.0.2| V1Data["eci, cavv, xid"]
    Version -->|2.x| V2Data["eci, cavv, ds_transaction_id"]
    
    V1Data --> PaymentMethodOptions["payment_method_options[card][three_d_secure]"]
    V2Data --> PaymentMethodOptions
    
    PaymentMethodOptions --> StripeRequest["Stripe Payment Intent Request"]
    StripeRequest --> AuthenticatedPayment["Authenticated Payment"]
```

Sources: [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:646-667](), [test/unit/gateways/stripe_payment_intents_test.rb:209-246]()

### Customer and Payment Method Storage

```mermaid
flowchart TD
    Store["store(payment, options)"] --> CustomerCheck{"Customer Exists?"}
    
    CustomerCheck -->|No| CreateCustomer["POST /customers"]
    CustomerCheck -->|Yes| UseCustomer["Use Existing Customer"]
    
    CreateCustomer --> AttachPayment["Attach Payment Method"]
    UseCustomer --> AttachPayment
    
    AttachPayment --> PaymentIntents{"Gateway Type?"}
    PaymentIntents -->|StripeGateway| CardsAPI["POST /customers/{id}/cards"]
    PaymentIntents -->|StripePaymentIntentsGateway| PaymentMethodAPI["POST /payment_methods/{id}/attach"]
    
    CardsAPI --> StoredCard["Stored Card Token"]
    PaymentMethodAPI --> StoredPaymentMethod["Stored Payment Method"]
    
    StoredCard --> Authorization["customer_id|card_id"]
    StoredPaymentMethod --> Authorization
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:182-215](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:260-279](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:281-297]()

## Error Handling and Response Processing

### Error Code Mapping

```mermaid
classDiagram
    class StripeErrorCodes {
        +STANDARD_ERROR_CODE_MAPPING: Hash
        +incorrect_number: String
        +invalid_number: String  
        +invalid_expiry_month: String
        +invalid_expiry_year: String
        +invalid_cvc: String
        +expired_card: String
        +incorrect_cvc: String
        +card_declined: String
        +call_issuer: String
        +processing_error: String
    }
    
    class ResponseProcessor {
        +success_from(response, options)
        +message_from(success, response)
        +authorization_from(success, url, method, response, options)
        +error_code_from(response)
    }
    
    StripeErrorCodes --> ResponseProcessor : used by
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:39-55](), [lib/active_merchant/billing/gateways/stripe.rb:735-810]()

### AVS and CVV Result Processing

Both gateways translate Stripe's card check responses to standard AVS and CVV codes:

| Stripe Response | AVS Code | Description |
|-----------------|----------|-------------|
| `line1: pass, zip: pass` | Y | Address and ZIP match |
| `line1: pass, zip: fail` | A | Address matches, ZIP fails |
| `line1: fail, zip: pass` | Z | ZIP matches, address fails |
| `line1: fail, zip: fail` | N | No match |

| Stripe CVC Response | CVV Code | Description |
|---------------------|----------|-------------|
| `pass` | M | Match |
| `fail` | N | No match |
| `unchecked` | P | Not processed |

Sources: [lib/active_merchant/billing/gateways/stripe.rb:14-28](), [lib/active_merchant/billing/gateways/stripe.rb:692-704]()

## Testing Infrastructure

### Test Environment Configuration

```mermaid
flowchart TD
    TestSetup["Test Setup"] --> FixtureLoad["Load fixtures(:stripe)"]
    FixtureLoad --> GatewayInit["Initialize Gateway"]
    
    GatewayInit --> TestCards["Test Credit Cards"]
    TestCards --> Card4242["4242424242424242 (Success)"]
    TestCards --> Card0002["4000000000000002 (Declined)"]
    TestCards --> Card3063["4000000000003063 (3DS Required)"]
    
    TestSetup --> MockResponses["Mock HTTP Responses"]
    MockResponses --> SuccessResponse["successful_purchase_response"]
    MockResponses --> FailureResponse["failed_purchase_response"]
    MockResponses --> ThreeDSResponse["successful_3ds_response"]
    
    TestSetup --> RemoteTests["Remote API Tests"]
    RemoteTests --> LiveCredentials["Live Test Credentials"]
    RemoteTests --> RealTransactions["Real API Calls"]
```

### Test Categories

The test suite includes comprehensive coverage:

| Test Type | File | Purpose |
|-----------|------|---------|
| Unit Tests | `test/unit/gateways/stripe_test.rb` | Mock HTTP requests, test request building |
| Unit Tests | `test/unit/gateways/stripe_payment_intents_test.rb` | Payment Intents specific logic |
| Remote Tests | `test/remote/gateways/remote_stripe_test.rb` | Live API integration |
| Remote Tests | `test/remote/gateways/remote_stripe_payment_intents_test.rb` | Payment Intents live testing |
| 3DS Tests | `test/remote/gateways/remote_stripe_3ds_test.rb` | 3D Secure flow testing |

Sources: [test/unit/gateways/stripe_test.rb:1-4](), [test/unit/gateways/stripe_payment_intents_test.rb:1-4](), [test/remote/gateways/remote_stripe_test.rb:1-3](), [test/remote/gateways/remote_stripe_payment_intents_test.rb:1-3]()

### Security and Transcript Scrubbing

Both gateways implement comprehensive transcript scrubbing to prevent sensitive data leakage:

```mermaid
flowchart LR
    Transcript["HTTP Transcript"] --> Scrubber["scrub() method"]
    
    Scrubber --> FilterAuth["Filter Authorization Headers"]
    Scrubber --> FilterCards["Filter Card Numbers"]
    Scrubber --> FilterCVC["Filter CVC Codes"]
    Scrubber --> FilterCrypto["Filter Cryptograms"]
    Scrubber --> FilterTokens["Filter Network Tokens"]
    
    FilterAuth --> CleanTranscript["Sanitized Transcript"]
    FilterCards --> CleanTranscript
    FilterCVC --> CleanTranscript
    FilterCrypto --> CleanTranscript
    FilterTokens --> CleanTranscript
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:247-268](), [lib/active_merchant/billing/gateways/stripe.rb:251-267]()

---

# Page: Adyen

# Adyen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing.rb](lib/active_merchant/billing.rb)
- [lib/active_merchant/billing/gateway.rb](lib/active_merchant/billing/gateway.rb)
- [lib/active_merchant/billing/gateways/adyen.rb](lib/active_merchant/billing/gateways/adyen.rb)
- [lib/active_merchant/billing/gateways/braintree_blue.rb](lib/active_merchant/billing/gateways/braintree_blue.rb)
- [lib/active_merchant/billing/gateways/global_collect.rb](lib/active_merchant/billing/gateways/global_collect.rb)
- [lib/active_merchant/versionable.rb](lib/active_merchant/versionable.rb)
- [test/remote/gateways/remote_adyen_test.rb](test/remote/gateways/remote_adyen_test.rb)
- [test/remote/gateways/remote_braintree_blue_test.rb](test/remote/gateways/remote_braintree_blue_test.rb)
- [test/remote/gateways/remote_global_collect_test.rb](test/remote/gateways/remote_global_collect_test.rb)
- [test/unit/gateways/adyen_test.rb](test/unit/gateways/adyen_test.rb)
- [test/unit/gateways/braintree_blue_test.rb](test/unit/gateways/braintree_blue_test.rb)
- [test/unit/gateways/global_collect_test.rb](test/unit/gateways/global_collect_test.rb)
- [test/unit/versionable_test.rb](test/unit/versionable_test.rb)

</details>



This document covers the Adyen payment gateway implementation within Active Merchant, including its configuration, core functionality, advanced features, and testing infrastructure. The Adyen gateway provides comprehensive payment processing capabilities with support for 3D Secure authentication, network tokenization, and various payment methods.

For information about other major payment gateways, see [Stripe](#4.1), [Braintree](#4.3), and [CyberSource](#4.5).

## Gateway Configuration and Setup

The `AdyenGateway` class requires three essential credentials for initialization: `username`, `password`, and `merchant_account`. The gateway supports both test and production environments with distinct API endpoints.

```mermaid
graph TB
    subgraph "Adyen Gateway Configuration"
        Init["AdyenGateway.new(options)"]
        Creds["Required Credentials"]
        Endpoints["API Endpoints"]
        
        Creds --> Username["username: 'ws@adyenmerchant.com'"]
        Creds --> Password["password: 'password'"]
        Creds --> MerchantAccount["merchant_account: 'merchantAccount'"]
        
        Endpoints --> TestURL["test_url: 'https://pal-test.adyen.com/pal/servlet/'"]
        Endpoints --> LiveURL["live_url: 'https://pal-live.adyen.com/pal/servlet/'"]
        
        Init --> Creds
        Init --> Endpoints
    end
```

The gateway supports 39 countries and handles multiple currencies with special formatting rules for currencies without fractions (e.g., JPY, KRW) and those with three decimal places (e.g., BHD, KWD).

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:38-42](), [lib/active_merchant/billing/gateways/adyen.rb:6-7](), [lib/active_merchant/billing/gateways/adyen.rb:9-13]()

## Core Architecture and Class Structure

The `AdyenGateway` inherits from the base `Gateway` class and implements the standard Active Merchant payment interface. It uses API version v68 across multiple service endpoints.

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
        +store(credit_card, options)
        +supports_scrubbing()
        +supports_network_tokenization()
    }
    
    class AdyenGateway {
        +test_url: String
        +live_url: String
        +supported_countries: Array
        +supported_cardtypes: Array
        +money_format: Symbol
        +version: "v68"
        +initialize(options)
        +commit(action, parameters, options)
        +scrub(transcript)
        -add_payment(post, payment, options)
        -add_3ds(post, options)
        -add_network_tokenization_card(post, payment, options)
    }
    
    Gateway <|-- AdyenGateway
    
    note for AdyenGateway "Supports 13+ card types including\nvisa, master, american_express,\napple_pay, google_pay, unionpay"
```

The gateway implements comprehensive error mapping and response handling, with standardized error codes that map to Active Merchant's common error types.

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:3](), [lib/active_merchant/billing/gateways/adyen.rb:20-22](), [lib/active_merchant/billing/gateways/adyen.rb:24-36]()

## Payment Operations Flow

The Adyen gateway supports all standard payment operations with specific handling for 3D Secure scenarios and network tokenization.

```mermaid
graph TB
    subgraph "Payment Operations"
        Purchase["purchase()"]
        Authorize["authorize()"]
        Capture["capture()"]
        Refund["refund()"]
        Void["void()"]
        Store["store()"]
        Verify["verify()"]
    end
    
    subgraph "Request Building"
        InitPost["init_post(options)"]
        AddInvoice["add_invoice(post, money, options)"]
        AddPayment["add_payment(post, payment, options)"]
        AddAddress["add_address(post, options)"]
        Add3DS["add_3ds(post, options)"]
        AddNetworkToken["add_network_tokenization_card()"]
    end
    
    subgraph "API Communication"
        Commit["commit(action, post, options)"]
        SSLPost["ssl_post(url, data, headers)"]
        ParseResponse["parse(response_body)"]
        HandleResponse["handle_response(response)"]
    end
    
    Purchase --> Authorize
    Purchase --> Capture
    Authorize --> InitPost
    InitPost --> AddInvoice
    InitPost --> AddPayment
    InitPost --> AddAddress
    InitPost --> Add3DS
    AddPayment --> AddNetworkToken
    
    Authorize --> Commit
    Commit --> SSLPost
    SSLPost --> ParseResponse
    ParseResponse --> HandleResponse
```

The `purchase` method implements a dual-phase approach, automatically performing both authorization and capture unless 3D Secure is triggered, in which case it returns the authorization response for further processing.

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:44-53](), [lib/active_merchant/billing/gateways/adyen.rb:55-80](), [lib/active_merchant/billing/gateways/adyen.rb:850-871]()

## 3D Secure Implementation

Adyen gateway provides comprehensive 3D Secure support for both version 1.0 and 2.0, with automatic detection and appropriate response handling.

```mermaid
graph TB
    subgraph "3D Secure v1.0"
        v1Data["add_3ds1_authenticated_data()"]
        v1Fields["cavv, cavv_algorithm, eci, xid"]
        v1Response["directoryResponse, authenticationResponse"]
    end
    
    subgraph "3D Secure v2.0"
        v2Data["add_3ds2_authenticated_data()"]
        v2Fields["threeDSVersion, eci, cavv, dsTransID"]
        v2Browser["Browser Info: userAgent, acceptHeader"]
        v2Device["Device Channel: browser/app"]
    end
    
    subgraph "3DS Processing"
        DetectVersion["Detect 3DS Version"]
        ExecuteThreeD["options[:execute_threed]"]
        DynamicThreeD["options[:threed_dynamic]"]
        ScaExemption["options[:sca_exemption]"]
    end
    
    DetectVersion --> v1Data
    DetectVersion --> v2Data
    ExecuteThreeD --> v1Data
    ExecuteThreeD --> v2Data
    DynamicThreeD --> v2Browser
    ScaExemption --> v2Device
```

The implementation handles both frictionless and challenge flows, with specific logic for exemption handling and browser information collection for 3DS v2.0.

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:727-748](), [lib/active_merchant/billing/gateways/adyen.rb:750-786](), [lib/active_merchant/billing/gateways/adyen.rb:64]()

## Network Tokenization and Mobile Wallets

The gateway supports Apple Pay, Google Pay, and network tokens with comprehensive cryptogram handling and payment source detection.

```mermaid
graph LR
    subgraph "Payment Methods"
        CC["CreditCard"]
        NT["NetworkTokenizationCreditCard"]
        AP["Apple Pay"]
        GP["Google Pay"]
        Check["Bank Account (Check)"]
    end
    
    subgraph "Token Processing"
        DetectSource["network_tokenization_payment?()"]
        AddNetworkCard["add_network_tokenization_card()"]
        SetBrand["NETWORK_TOKENIZATION_CARD_SOURCE"]
        SetMPI["mpiData with cryptogram"]
    end
    
    subgraph "Brand Mapping"
        AppleBrand["apple_pay -> applepay"]
        GoogleBrand["android_pay/google_pay -> googlepay"]
        TokenService["VISA -> VISATOKENSERVICE"]
        TokenServiceMC["MASTER -> MCTOKENSERVICE"]
    end
    
    NT --> DetectSource
    AP --> DetectSource
    GP --> DetectSource
    DetectSource --> AddNetworkCard
    AddNetworkCard --> SetBrand
    AddNetworkCard --> SetMPI
    SetBrand --> AppleBrand
    SetBrand --> GoogleBrand
    SetMPI --> TokenService
    SetMPI --> TokenServiceMC
```

Network tokens automatically set up recurring contracts with appropriate token services based on the card brand.

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:585-587](), [lib/active_merchant/billing/gateways/adyen.rb:655-674](), [lib/active_merchant/billing/gateways/adyen.rb:249-253](), [lib/active_merchant/billing/gateways/adyen.rb:676-693]()

## Advanced Features and Data Enhancement

### Level 2/3 Processing Data

The gateway supports enhanced transaction data for B2B and corporate card processing:

| Feature | Method | Purpose |
|---------|--------|---------|
| Level 2 Data | `add_level_2_data()` | Tax amount, customer reference |
| Level 3 Data | `add_level_3_data()` | Line items, freight, duty amounts |
| Airline Data | `add_data_airline()` | Flight information, passenger details |
| Lodging Data | `add_data_lodging()` | Hotel stay information |

### Stored Credentials Framework

```mermaid
graph TB
    subgraph "Stored Credentials"
        InitiatorType["Initiator: cardholder/merchant"]
        ReasonType["Reason: recurring/unscheduled"]
        ProcessingModel["Recurring Processing Model"]
    end
    
    subgraph "Processing Models"
        Subscription["Subscription"]
        CardOnFile["CardOnFile"]
        UnscheduledCOF["UnscheduledCardOnFile"]
    end
    
    subgraph "Shopper Interaction"
        Ecommerce["Ecommerce (CIT)"]
        ContAuth["ContAuth (MIT)"]
    end
    
    InitiatorType --> Ecommerce
    InitiatorType --> ContAuth
    ReasonType --> Subscription
    ReasonType --> CardOnFile
    ReasonType --> UnscheduledCOF
```

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:298-331](), [lib/active_merchant/billing/gateways/adyen.rb:333-403](), [lib/active_merchant/billing/gateways/adyen.rb:479-516]()

## Response Handling and Error Mapping

The gateway implements comprehensive response parsing with standardized error code mapping and detailed transaction information extraction.

```mermaid
graph TB
    subgraph "Response Processing"
        ParseJSON["parse(body)"]
        AddHeaders["add_header_fields()"]
        ExtractAuth["authorization_from()"]
        ExtractMessage["message_from()"]
    end
    
    subgraph "Error Mapping"
        StandardCodes["STANDARD_ERROR_CODE_MAPPING"]
        AVSMapping["AVS_MAPPING (26 codes)"]
        CVCMapping["CVC_MAPPING (7 codes)"]
    end
    
    subgraph "Transaction Data"
        NetworkTxID["network_transaction_id_from()"]
        AVSResult["AVSResult.new()"]
        CVVResult["CVVResult.new()"]
    end
    
    ParseJSON --> AddHeaders
    AddHeaders --> ExtractAuth
    ExtractAuth --> ExtractMessage
    ExtractMessage --> StandardCodes
    StandardCodes --> AVSMapping
    AVSMapping --> CVCMapping
    CVCMapping --> NetworkTxID
    NetworkTxID --> AVSResult
    AVSResult --> CVVResult
```

**Sources:** [lib/active_merchant/billing/gateways/adyen.rb:830-836](), [lib/active_merchant/billing/gateways/adyen.rb:209-237](), [lib/active_merchant/billing/gateways/adyen.rb:239-247](), [lib/active_merchant/billing/gateways/adyen.rb:860-871]()

## Testing Infrastructure

The Adyen gateway includes comprehensive testing with both unit and remote integration tests, supporting various payment scenarios and edge cases.

```mermaid
graph TB
    subgraph "Test Structure"
        UnitTests["AdyenTest"]
        RemoteTests["RemoteAdyenTest"]
        Fixtures["fixtures(:adyen)"]
    end
    
    subgraph "Test Coverage"
        BasicOps["Basic Operations"]
        ThreeDSTests["3D Secure Testing"]
        NetworkTokenTests["Network Token Testing"]
        ErrorTests["Error Handling"]
        AdvancedFeatures["Advanced Features"]
    end
    
    subgraph "Card Types"
        StandardCards["Visa, Master, AMEX"]
        RegionalCards["Elo, Cabal, UnionPay"]
        DeclinedCards["Test Decline Scenarios"]
        NetworkTokenCards["Apple Pay, Google Pay"]
    end
    
    UnitTests --> BasicOps
    UnitTests --> ThreeDSTests
    RemoteTests --> NetworkTokenTests
    RemoteTests --> ErrorTests
    Fixtures --> StandardCards
    Fixtures --> RegionalCards
```

The test suite validates functionality across multiple card brands, 3D Secure flows, network tokenization scenarios, and comprehensive error handling.

**Sources:** [test/unit/gateways/adyen_test.rb:6-11](), [test/remote/gateways/remote_adyen_test.rb:4-5](), [test/unit/gateways/adyen_test.rb:154-156](), [test/remote/gateways/remote_adyen_test.rb:17-133]()

---

# Page: Braintree

# Braintree

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruby-ci.yml](.github/workflows/ruby-ci.yml)
- [.rubocop.yml](.rubocop.yml)
- [circle.yml](circle.yml)
- [gemfiles/Gemfile.rails_master](gemfiles/Gemfile.rails_master)
- [lib/active_merchant/billing.rb](lib/active_merchant/billing.rb)
- [lib/active_merchant/billing/gateway.rb](lib/active_merchant/billing/gateway.rb)
- [lib/active_merchant/billing/gateways/adyen.rb](lib/active_merchant/billing/gateways/adyen.rb)
- [lib/active_merchant/billing/gateways/braintree/token_nonce.rb](lib/active_merchant/billing/gateways/braintree/token_nonce.rb)
- [lib/active_merchant/billing/gateways/braintree_blue.rb](lib/active_merchant/billing/gateways/braintree_blue.rb)
- [lib/active_merchant/billing/gateways/global_collect.rb](lib/active_merchant/billing/gateways/global_collect.rb)
- [lib/active_merchant/billing/gateways/rapyd.rb](lib/active_merchant/billing/gateways/rapyd.rb)
- [lib/active_merchant/billing/gateways/versa_pay.rb](lib/active_merchant/billing/gateways/versa_pay.rb)
- [lib/active_merchant/versionable.rb](lib/active_merchant/versionable.rb)
- [test/remote/gateways/remote_adyen_test.rb](test/remote/gateways/remote_adyen_test.rb)
- [test/remote/gateways/remote_braintree_blue_test.rb](test/remote/gateways/remote_braintree_blue_test.rb)
- [test/remote/gateways/remote_braintree_token_nonce_test.rb](test/remote/gateways/remote_braintree_token_nonce_test.rb)
- [test/remote/gateways/remote_global_collect_test.rb](test/remote/gateways/remote_global_collect_test.rb)
- [test/remote/gateways/remote_rapyd_test.rb](test/remote/gateways/remote_rapyd_test.rb)
- [test/remote/gateways/remote_versa_pay_test.rb](test/remote/gateways/remote_versa_pay_test.rb)
- [test/unit/gateways/adyen_test.rb](test/unit/gateways/adyen_test.rb)
- [test/unit/gateways/braintree_blue_test.rb](test/unit/gateways/braintree_blue_test.rb)
- [test/unit/gateways/braintree_token_nonce_test.rb](test/unit/gateways/braintree_token_nonce_test.rb)
- [test/unit/gateways/global_collect_test.rb](test/unit/gateways/global_collect_test.rb)
- [test/unit/gateways/rapyd_test.rb](test/unit/gateways/rapyd_test.rb)
- [test/unit/gateways/versa_pay_test.rb](test/unit/gateways/versa_pay_test.rb)
- [test/unit/versionable_test.rb](test/unit/versionable_test.rb)

</details>



## Purpose and Scope

This document covers the Braintree Blue platform integration in Active Merchant, which provides payment processing through Braintree's modern API using their official Ruby gem. The implementation supports credit card transactions, ACH/bank account payments, customer vaulting, network tokenization, and comprehensive transaction management.

For information about other major payment gateways, see [Major Payment Gateways](#4). For details on network tokenization features, see [Network Tokenization & Mobile Wallets](#6.1).

## Gateway Architecture

The Braintree implementation is built around the `BraintreeBlueGateway` class, which leverages the official Braintree Ruby gem to communicate with Braintree's servers. The gateway follows Active Merchant's standard interface while providing Braintree-specific features.

```mermaid
classDiagram
    class Gateway {
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
        +verify(payment, options)
    }
    
    class BraintreeBlueGateway {
        -@braintree_gateway: Braintree::Gateway
        -@configuration: Braintree::Configuration
        -@merchant_account_id: String
        +setup_purchase(options)
        +store(payment, options)
        +unstore(customer_vault_id, options)
        +update(vault_id, creditcard, options)
        +supports_network_tokenization()
        +verify_credentials()
    }
    
    class BraintreeCommon {
        +create_transaction_parameters()
        +transaction_hash()
        +customer_hash()
    }
    
    class TokenNonce {
        +generate_nonce_for_ach()
        +generate_nonce_for_credit_card()
        -build_nonce_request()
    }
    
    class "Braintree::Gateway" {
        +transaction: TransactionGateway
        +customer: CustomerGateway
        +client_token: ClientTokenGateway
        +verification: CreditCardVerificationGateway
    }
    
    Gateway <|-- BraintreeBlueGateway
    BraintreeBlueGateway --> BraintreeCommon
    BraintreeBlueGateway --> TokenNonce
    BraintreeBlueGateway --> "Braintree::Gateway"
```

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:40-79](), [lib/active_merchant/billing/gateway.rb:55-184]()

## Core Transaction Operations

The gateway implements the standard Active Merchant transaction methods, with special handling for Braintree's two-step authorization and settlement process.

```mermaid
flowchart TD
    A["purchase(money, payment, options)"] --> B{Payment Type?}
    B -->|Check/ACH| C["Return Error: DIRECT_BANK_ERROR"]
    B -->|Credit Card/Token| D["authorize(money, payment, options.merge(submit_for_settlement: true))"]
    
    D --> E["create_transaction(:sale, money, payment, options)"]
    E --> F["create_transaction_parameters()"]
    F --> G["@braintree_gateway.transaction.sale(params)"]
    G --> H["response_from_result()"]
    
    I["authorize(money, payment, options)"] --> E2["create_transaction(:sale, money, payment, options)"]
    E2 --> F2["create_transaction_parameters()"]
    F2 --> G2["@braintree_gateway.transaction.sale(params)"]
    G2 --> H2["response_from_result()"]
    
    J["capture(money, authorization, options)"] --> K{Partial Capture?}
    K -->|Yes| L["@braintree_gateway.transaction.submit_for_partial_settlement()"]
    K -->|No| M["@braintree_gateway.transaction.submit_for_settlement()"]
    L --> N["response_from_result()"]
    M --> N
```

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:90-143](), [lib/active_merchant/billing/gateways/braintree_blue.rb:565-574]()

### Transaction Parameters

The gateway builds comprehensive transaction parameters including customer data, billing information, and Braintree-specific options:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `amount` | `localized_amount(money, currency)` | Transaction amount in Braintree format |
| `merchant_account_id` | Gateway config or options | Merchant account for processing |
| `customer_id` | Payment method or options | Customer vault ID |
| `payment_method_token` | Options flag | Use stored payment method |
| `payment_method_nonce` | Options flag | Use payment method nonce |
| `submit_for_settlement` | Purchase vs authorize | Auto-capture flag |

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:565-597]()

## Customer Vault and Stored Payment Methods

Braintree's customer vault allows storing payment methods for recurring transactions. The implementation handles both creating new customers and adding payment methods to existing customers.

```mermaid
flowchart TD
    A["store(payment, options)"] --> B["MultiResponse.run()"]
    B --> C["check_customer_exists(options[:customer])"]
    C --> D{Customer Exists?}
    
    D -->|No| E["add_customer_with_credit_card()"]
    D -->|Yes| F{Payment Type?}
    
    F -->|Credit Card| G["add_credit_card_to_customer()"]
    F -->|Bank Account| H["store_bank_account()"]
    
    E --> I["@braintree_gateway.customer.create()"]
    G --> J["@braintree_gateway.credit_card.create()"]
    H --> K["TokenNonce.generate_nonce_for_ach()"]
    
    I --> L["customer_hash() + authorization"]
    J --> L
    K --> M["@braintree_gateway.payment_method.create()"]
    M --> L
```

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:186-194](), [lib/active_merchant/billing/gateways/braintree_blue.rb:271-307](), [lib/active_merchant/billing/gateways/braintree_blue.rb:309-337]()

### Customer Management Operations

| Operation | Method | Braintree API Call |
|-----------|--------|-------------------|
| Store payment method | `store(payment, options)` | `customer.create()` or `credit_card.create()` |
| Update customer | `update(vault_id, creditcard, options)` | `customer.update()` |
| Remove customer | `unstore(customer_vault_id, options)` | `customer.delete()` |
| Remove payment method | `unstore(nil, credit_card_token: token)` | `credit_card.delete()` |

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:196-241]()

## Network Tokenization Support

The gateway supports network tokenization for secure payment processing, including Apple Pay, Google Pay, and network tokens from card networks.

```mermaid
graph TD
    A["NetworkTokenizationCreditCard"] --> B["supports_network_tokenization?"]
    B --> C{Token Source?}
    
    C -->|Apple Pay| D["Process with payment_cryptogram"]
    C -->|Google Pay| E["Process with payment_cryptogram"]
    C -->|Network Token| F["Process with network token data"]
    
    D --> G["create_transaction() with token data"]
    E --> G
    F --> G
    
    G --> H["Transaction includes:"]
    H --> I["• ECI value"]
    H --> J["• Payment cryptogram"]
    H --> K["• Source identifier"]
```

The implementation automatically detects network tokenization cards and processes them with appropriate security data.

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:242-244]()

## Bank Account and ACH Processing

Braintree requires bank accounts to be stored before processing transactions. The implementation includes a `TokenNonce` class to handle the nonce generation process for ACH payments.

```mermaid
flowchart TD
    A["ACH Payment Request"] --> B{Direct Bank Account?}
    B -->|Yes| C["Return Error: DIRECT_BANK_ERROR"]
    B -->|No| D["Check if bank account is stored"]
    
    D --> E["TokenNonce.generate_nonce_for_ach()"]
    E --> F["Build GraphQL request"]
    F --> G["POST to Braintree API"]
    G --> H["Extract payment method nonce"]
    H --> I["Store bank account with nonce"]
    I --> J["Process transaction with vault ID"]
```

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:53](), [lib/active_merchant/billing/gateways/braintree/token_nonce.rb:1-141]()

### ACH Mandate Requirements

Bank account transactions require specific mandate text and billing address information:

| Field | Requirement | Purpose |
|-------|-------------|---------|
| `ach_mandate` | Required | Legal authorization text |
| `billing_address` | Required | Account holder verification |
| `account_number` | Required | Bank account number |
| `routing_number` | Required | Bank routing number |

**Sources:** [test/remote/gateways/remote_braintree_blue_test.rb:20-33]()

## Configuration and Initialization

The gateway requires Braintree-specific credentials and supports both sandbox and production environments with comprehensive logging configuration.

```mermaid
graph TD
    A["BraintreeBlueGateway.new(options)"] --> B["requires! merchant_id, public_key, private_key"]
    B --> C{Debug Mode?}
    
    C -->|wiredump_device present| D["Logger.new(wiredump_device)"]
    C -->|No debug| E["Braintree::Configuration.logger.clone"]
    
    D --> F["Set log level to DEBUG"]
    E --> G["Set log level to WARN"]
    
    F --> H["Create Braintree::Configuration"]
    G --> H
    
    H --> I["environment: :sandbox or :production"]
    H --> J["custom_user_agent: ActiveMerchant version"]
    H --> K["credentials: merchant_id, keys"]
    
    I --> L["@braintree_gateway = Braintree::Gateway.new()"]
    J --> L
    K --> L
```

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:55-78]()

### Required Configuration Options

| Option | Type | Description |
|--------|------|-------------|
| `merchant_id` | String | Braintree merchant identifier |
| `public_key` | String | API public key |
| `private_key` | String | API private key |
| `merchant_account_id` | String (Optional) | Default merchant account |
| `environment` | Symbol (Optional) | `:sandbox` or `:production` |

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:55-57]()

## Error Handling and Response Processing

The gateway provides comprehensive error handling with detailed response objects that include Braintree-specific transaction data.

```mermaid
flowchart TD
    A["Braintree API Response"] --> B{Success?}
    
    B -->|Yes| C["Extract transaction data"]
    B -->|No| D["Extract error information"]
    
    C --> E["Build response hash with:"]
    E --> F["• braintree_transaction"]
    E --> G["• customer_vault_id"]
    E --> H["• authorization"]
    
    D --> I["Extract error details:"]
    I --> J["• Processor response code"]
    I --> K["• Gateway rejection reason"]
    I --> L["• Validation errors"]
    
    F --> M["Response.new(success, message, response_hash, options)"]
    G --> M
    H --> M
    J --> M
    K --> M
    L --> M
```

### Response Data Structure

The gateway returns detailed transaction information in the response:

| Field | Source | Contains |
|-------|--------|----------|
| `authorization` | `result.transaction.id` | Transaction ID for captures/refunds |
| `braintree_transaction` | `transaction_hash(result)` | Complete transaction details |
| `customer_vault_id` | `result.transaction.customer_details.id` | Customer vault identifier |
| `avs_result` | `avs_code_from(transaction)` | Address verification results |
| `cvv_result` | `transaction.cvv_response_code` | CVV verification results |

**Sources:** [lib/active_merchant/billing/gateways/braintree_blue.rb:415-425](), [lib/active_merchant/billing/gateways/braintree_blue.rb:624-737]()

---

# Page: PayPal Gateways

# PayPal Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/payflow.rb](lib/active_merchant/billing/gateways/payflow.rb)
- [lib/active_merchant/billing/gateways/payflow/payflow_common_api.rb](lib/active_merchant/billing/gateways/payflow/payflow_common_api.rb)
- [lib/active_merchant/billing/gateways/payflow/payflow_express_response.rb](lib/active_merchant/billing/gateways/payflow/payflow_express_response.rb)
- [lib/active_merchant/billing/gateways/payflow_express.rb](lib/active_merchant/billing/gateways/payflow_express.rb)
- [lib/active_merchant/billing/gateways/paypal.rb](lib/active_merchant/billing/gateways/paypal.rb)
- [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb](lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb)
- [lib/active_merchant/billing/gateways/paypal/paypal_express_response.rb](lib/active_merchant/billing/gateways/paypal/paypal_express_response.rb)
- [lib/active_merchant/billing/gateways/paypal_express.rb](lib/active_merchant/billing/gateways/paypal_express.rb)
- [test/remote/gateways/remote_payflow_express_test.rb](test/remote/gateways/remote_payflow_express_test.rb)
- [test/remote/gateways/remote_payflow_test.rb](test/remote/gateways/remote_payflow_test.rb)
- [test/remote/gateways/remote_paypal_express_test.rb](test/remote/gateways/remote_paypal_express_test.rb)
- [test/remote/gateways/remote_paypal_test.rb](test/remote/gateways/remote_paypal_test.rb)
- [test/unit/gateways/payflow_express_test.rb](test/unit/gateways/payflow_express_test.rb)
- [test/unit/gateways/payflow_express_uk_test.rb](test/unit/gateways/payflow_express_uk_test.rb)
- [test/unit/gateways/payflow_test.rb](test/unit/gateways/payflow_test.rb)
- [test/unit/gateways/paypal/paypal_common_api_test.rb](test/unit/gateways/paypal/paypal_common_api_test.rb)
- [test/unit/gateways/paypal_express_test.rb](test/unit/gateways/paypal_express_test.rb)
- [test/unit/gateways/paypal_test.rb](test/unit/gateways/paypal_test.rb)

</details>



This document covers the PayPal payment gateway implementations in Active Merchant, including PayPal Payments Pro, PayPal Express Checkout, and PayFlow Pro gateways. These gateways provide different integration approaches for processing PayPal payments, from direct credit card processing to redirect-based checkout flows.

For general gateway architecture and base functionality, see [Gateway Base Class](#3.1). For other major payment gateways, see [Major Payment Gateways](#4).

## Gateway Types and Architecture

Active Merchant provides four main PayPal gateway implementations, each serving different use cases and PayPal product offerings:

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase()
        +authorize()
        +capture()
        +refund()
        +void()
    }
    
    class PaypalCommonAPI {
        <<module>>
        +API_VERSION
        +transfer()
        +transaction_details()
        +reference_transaction()
        +balance()
    }
    
    class PaypalGateway {
        +authorize(money, credit_card, options)
        +purchase(money, credit_card, options)
        +verify(credit_card, options)
        +express()
    }
    
    class PaypalExpressGateway {
        +setup_authorization(money, options)
        +setup_purchase(money, options)
        +details_for(token)
        +authorize(money, options)
        +purchase(money, options)
    }
    
    class PayflowGateway {
        +authorize(money, credit_card, options)
        +purchase(money, funding_source, options)
        +recurring(money, credit_card, options)
        +express()
    }
    
    class PayflowExpressGateway {
        +setup_authorization(money, options)
        +setup_purchase(money, options)
        +authorize(money, options)
        +purchase(money, options)
    }
    
    Gateway <|-- PaypalGateway
    Gateway <|-- PaypalExpressGateway
    Gateway <|-- PayflowGateway
    Gateway <|-- PayflowExpressGateway
    
    PaypalGateway ..|> PaypalCommonAPI
    PaypalExpressGateway ..|> PaypalCommonAPI
    
    PayflowGateway --> PayflowExpressGateway : express()
    PaypalGateway --> PaypalExpressGateway : express()
```

**Sources:** [lib/active_merchant/billing/gateways/paypal.rb:7-39](), [lib/active_merchant/billing/gateways/paypal_express.rb:8-11](), [lib/active_merchant/billing/gateways/payflow.rb:8-9](), [lib/active_merchant/billing/gateways/payflow_express.rb:61-63]()

| Gateway | Purpose | Authentication | Use Case |
|---------|---------|----------------|----------|
| `PaypalGateway` | Direct credit card processing | API Certificate or Signature | Server-to-server payments |
| `PaypalExpressGateway` | Redirect-based checkout | API Certificate or Signature | Buyer redirect workflow |
| `PayflowGateway` | PayFlow Pro processing | Login/Password | Alternative PayPal processing platform |
| `PayflowExpressGateway` | PayFlow Express checkout | Login/Password | PayFlow-based redirect workflow |

## PayPal Direct Payment Gateway

The `PaypalGateway` class provides direct credit card processing through PayPal's DoDirectPayment API, allowing server-to-server transactions without buyer redirection.

### Core Transaction Methods

```mermaid
flowchart TD
    PaypalGateway["PaypalGateway"]
    
    PaypalGateway --> authorize["authorize(money, credit_card, options)"]
    PaypalGateway --> purchase["purchase(money, credit_card, options)"]
    PaypalGateway --> verify["verify(credit_card, options)"]
    
    authorize --> DoDirectPayment["DoDirectPayment API"]
    purchase --> DoDirectPayment
    verify --> DoDirectPayment
    
    authorize --> capture["capture() later"]
    purchase --> immediate["Immediate settlement"]
    
    DoDirectPayment --> requires_ip["Requires :ip option"]
    DoDirectPayment --> supports_3ds["Supports 3D Secure"]
    DoDirectPayment --> reference_tx["Reference transactions"]
```

**Sources:** [lib/active_merchant/billing/gateways/paypal.rb:16-35]()

### Configuration and Authentication

The gateway supports two authentication methods:

```ruby
# API Certificate
gateway = PaypalGateway.new(
  login: 'api_username',
  password: 'api_password', 
  pem: 'certificate_content'
)

# API Signature  
gateway = PaypalGateway.new(
  login: 'api_username',
  password: 'api_password',
  signature: 'api_signature'
)
```

**Sources:** [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:81-97]()

### 3D Secure Support

The gateway supports both 3D Secure v1 and v2 for enhanced security:

```mermaid
graph LR
    credit_card["Credit Card"] --> three_d_secure["3D Secure Options"]
    three_d_secure --> version_check{"Version Check"}
    
    version_check -->|"v1"| v1_fields["trans_status, eci, cavv, xid"]
    version_check -->|"v2"| v2_fields["authentication_response_status, ds_transaction_id, version"]
    
    v1_fields --> api_v124["API Version 124"]
    v2_fields --> api_v214["API Version 214.0"] 
    
    api_v124 --> request["DoDirectPayment Request"]
    api_v214 --> request
```

**Sources:** [lib/active_merchant/billing/gateways/paypal.rb:76-80](), [lib/active_merchant/billing/gateways/paypal.rb:109-120]()

## PayPal Express Checkout Gateway

The `PaypalExpressGateway` implements PayPal's Express Checkout flow, which redirects buyers to PayPal for payment authorization before completing the transaction.

### Express Checkout Workflow

```mermaid
sequenceDiagram
    participant Merchant
    participant PaypalExpressGateway
    participant PayPal
    participant Buyer
    
    Merchant->>PaypalExpressGateway: setup_authorization(money, options)
    PaypalExpressGateway->>PayPal: SetExpressCheckout
    PayPal-->>PaypalExpressGateway: token
    PaypalExpressGateway-->>Merchant: token + redirect_url
    
    Merchant->>Buyer: redirect to PayPal
    Buyer->>PayPal: authenticate & approve
    PayPal->>Merchant: redirect with token + payer_id
    
    Merchant->>PaypalExpressGateway: details_for(token)
    PaypalExpressGateway->>PayPal: GetExpressCheckoutDetails
    PayPal-->>PaypalExpressGateway: buyer details
    
    Merchant->>PaypalExpressGateway: authorize(money, token: token, payer_id: payer_id)
    PaypalExpressGateway->>PayPal: DoExpressCheckoutPayment
    PayPal-->>PaypalExpressGateway: authorization
```

**Sources:** [lib/active_merchant/billing/gateways/paypal_express.rb:35-61](), [lib/active_merchant/billing/gateways/paypal_express.rb:47-49]()

### Setup Methods and Options

The gateway provides separate setup methods for different payment actions:

| Method | Purpose | PayPal API |
|--------|---------|------------|
| `setup_authorization` | Creates auth for later capture | SetExpressCheckout (Authorization) |
| `setup_purchase` | Creates immediate sale | SetExpressCheckout (Sale) |
| `details_for` | Retrieves buyer information | GetExpressCheckoutDetails |
| `authorize` | Completes authorization | DoExpressCheckoutPayment |
| `purchase` | Completes sale | DoExpressCheckoutPayment |

**Sources:** [lib/active_merchant/billing/gateways/paypal_express.rb:35-61]()

### Billing Agreements and Reference Transactions

Express Checkout supports billing agreements for recurring payments and reference transactions:

```mermaid
flowchart TD
    setup["setup_purchase with billing_agreement"]
    setup --> approval["Buyer approval at PayPal"]
    approval --> store["store(token)"]
    store --> billing_agreement_id["Billing Agreement ID"]
    
    billing_agreement_id --> reference_tx["reference_transaction(money, reference_id)"]
    billing_agreement_id --> agreement_details["agreement_details(reference_id)"]
    billing_agreement_id --> unstore["unstore(reference_id)"]
```

**Sources:** [lib/active_merchant/billing/gateways/paypal_express.rb:63-85](), [lib/active_merchant/billing/gateways/paypal_express.rb:156-162]()

## PayFlow Gateways

PayFlow gateways provide an alternative processing platform with different API structures and capabilities.

### PayFlow vs PayPal API Differences

```mermaid
graph TD
    subgraph "PayPal APIs"
        paypal_soap["SOAP/NVP APIs"]
        paypal_auth["Certificate/Signature Auth"]
        paypal_urls["api.paypal.com endpoints"]
    end
    
    subgraph "PayFlow APIs" 
        payflow_xml["XMLPay APIs"]
        payflow_auth["Login/Password Auth"]
        payflow_urls["payflowpro.paypal.com endpoints"]
    end
    
    PaypalGateway --> paypal_soap
    PaypalExpressGateway --> paypal_soap
    
    PayflowGateway --> payflow_xml
    PayflowExpressGateway --> payflow_xml
```

**Sources:** [lib/active_merchant/billing/gateways/payflow/payflow_common_api.rb:18-19](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:10-15]()

### PayFlow Pro Features

The `PayflowGateway` supports additional features not available in standard PayPal gateways:

- **ACH/eCheck Processing**: Direct bank account debits
- **Level 2/3 Processing**: Enhanced commercial card data
- **Recurring Billing**: Built-in subscription management (deprecated)
- **3D Secure via MPI**: Merchant Plug-In integration

**Sources:** [lib/active_merchant/billing/gateways/payflow.rb:34-42](), [lib/active_merchant/billing/gateways/payflow.rb:80-103]()

### PayFlow Express Integration

PayFlow Express provides Express Checkout functionality within the PayFlow platform:

```ruby
# Access PayFlow Express through PayFlow Pro
payflow = PayflowGateway.new(login: 'login', password: 'password')
express = payflow.express

# Setup Express Checkout
response = express.setup_authorization(1000, 
  return_url: 'http://example.com/return',
  cancel_return_url: 'http://example.com/cancel'
)
```

**Sources:** [lib/active_merchant/billing/gateways/payflow.rb:105-107](), [lib/active_merchant/billing/gateways/payflow_express.rb:91-96]()

## Common Features and APIs

### PaypalCommonAPI Module

The `PaypalCommonAPI` module provides shared functionality across PayPal gateways:

```mermaid
classDiagram
    class PaypalCommonAPI {
        +API_VERSION : "124"
        +API_VERSION_3DS2 : "214.0"
        +transfer(money, recipients, options)
        +transaction_details(transaction_id)
        +transaction_search(options)
        +balance(return_all_currencies)
        +reference_transaction(money, options)
        +reauthorize(money, authorization, options)
        +capture(money, authorization, options)
        +refund(money, identification, options)
        +void(authorization, options)
    }
    
    class PaypalGateway {
        <<includes PaypalCommonAPI>>
    }
    
    class PaypalExpressGateway {
        <<includes PaypalCommonAPI>>
    }
    
    PaypalCommonAPI <|.. PaypalGateway
    PaypalCommonAPI <|.. PaypalExpressGateway
```

**Sources:** [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:7-8](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:117-144]()

### Mass Payments and Transfers

PayPal gateways support mass payments for transferring money to multiple recipients:

```ruby
# Single transfer
gateway.transfer(1000, 'recipient@example.com', 
  subject: 'Payment', note: 'Thanks!')

# Multiple transfers  
gateway.transfer(
  [1000, 'recipient1@example.com'],
  [2000, 'recipient2@example.com', note: 'Special note'],
  subject: 'Batch Payment'
)
```

**Sources:** [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:107-119](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:378-409]()

### Transaction Search and Reporting

The common API provides transaction search capabilities:

| Parameter | Description | Values |
|-----------|-------------|---------|
| `:start_date` | Required start date | Date/Time object |
| `:end_date` | Optional end date | Date/Time object |
| `:transaction_class` | Payment type filter | 'All', 'Sent', 'Received', etc. |
| `:status` | Transaction status | 'Pending', 'Success', 'Denied', etc. |
| `:amount` | Transaction amount | Money amount |

**Sources:** [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:235-238](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:438-451]()

## Authentication and Configuration

### Credential Management

PayPal gateways support multiple authentication approaches:

```mermaid
graph TD
    subgraph "PayPal Authentication"
        api_cert["API Certificate (.pem file)"]
        api_sig["API Signature (3-token)"]
        third_party["Third-party Auth Headers"]
    end
    
    subgraph "PayFlow Authentication"
        login_pass["Login/Password"]
        partner["Partner ID"]
        user["User (optional)"]
    end
    
    PaypalGateway --> api_cert
    PaypalGateway --> api_sig
    PaypalGateway --> third_party
    
    PayflowGateway --> login_pass
    PayflowGateway --> partner
    PayflowGateway --> user
```

**Sources:** [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:66-97](), [lib/active_merchant/billing/gateways/payflow/payflow_common_api.rb:63-68]()

### Environment Configuration

Gateways automatically select endpoints based on test/live mode:

| Gateway Type | Test URL | Live URL |
|--------------|----------|----------|
| PayPal Certificate | api.sandbox.paypal.com | api.paypal.com |  
| PayPal Signature | api-3t.sandbox.paypal.com | api-3t.paypal.com |
| PayFlow | pilot-payflowpro.paypal.com | payflowpro.paypal.com |

**Sources:** [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:10-15](), [lib/active_merchant/billing/gateways/payflow/payflow_common_api.rb:18-19]()

## Advanced Features

### Stored Credentials and Network Tokenization

PayFlow gateways support stored credential frameworks for compliance with card network requirements:

```ruby
# Initial transaction
gateway.purchase(1000, credit_card, 
  stored_credential: {
    initial_transaction: true,
    reason_type: 'recurring',
    initiator: 'cardholder'
  }
)

# Subsequent transaction  
gateway.purchase(1000, credit_card,
  stored_credential: {
    initial_transaction: false,
    reason_type: 'recurring', 
    initiator: 'merchant',
    network_transaction_id: 'previous_transaction_id'
  }
)
```

**Sources:** [lib/active_merchant/billing/gateways/payflow.rb:310-339]()

### Level 2/3 Processing

PayFlow supports enhanced commercial card data for better interchange rates:

```ruby
# Level 2 fields
gateway.purchase(1000, credit_card,
  level_two_fields: JSON.generate({
    "Invoice" => {
      "CustomerCode" => "CUST123",
      "Date" => "20240115"
    }
  })
)

# Level 3 fields
gateway.purchase(1000, credit_card, 
  level_three_fields: JSON.generate({
    "Invoice" => {
      "Items" => "<Item>...</Item>"
    }
  })
)
```

**Sources:** [lib/active_merchant/billing/gateways/payflow.rb:230-265]()

### Fraud Management Integration

PayPal gateways provide fraud detection integration:

```mermaid
graph LR
    transaction["Transaction"] --> fraud_check["Fraud Management Filters"]
    fraud_check --> approved["Approved (0)"]
    fraud_check --> review["Under Review (126)"] 
    fraud_check --> declined["Declined"]
    
    review --> manage_pending["manage_pending_transaction(id, 'Accept/Deny')"]
```

**Sources:** [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:42](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:274-276](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:689-691]()

---

# Page: CyberSource

# CyberSource

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/cyber_source.rb](lib/active_merchant/billing/gateways/cyber_source.rb)
- [lib/active_merchant/billing/gateways/cyber_source/cyber_source_common.rb](lib/active_merchant/billing/gateways/cyber_source/cyber_source_common.rb)
- [lib/active_merchant/billing/gateways/cyber_source_rest.rb](lib/active_merchant/billing/gateways/cyber_source_rest.rb)
- [test/remote/gateways/remote_cyber_source_rest_test.rb](test/remote/gateways/remote_cyber_source_rest_test.rb)
- [test/remote/gateways/remote_cyber_source_test.rb](test/remote/gateways/remote_cyber_source_test.rb)
- [test/schema/cyber_source/CyberSourceTransaction_1.198.xsd](test/schema/cyber_source/CyberSourceTransaction_1.198.xsd)
- [test/unit/gateways/cyber_source_rest_test.rb](test/unit/gateways/cyber_source_rest_test.rb)
- [test/unit/gateways/cyber_source_test.rb](test/unit/gateways/cyber_source_test.rb)

</details>



This document covers the CyberSource payment gateway implementations in Active Merchant, including both SOAP and REST API integrations. CyberSource is a comprehensive payment processing platform that supports credit cards, digital wallets, bank transfers, tax calculation, fraud management, and subscription services.

For information about other major payment gateways, see [Major Payment Gateways](#4). For details on network tokenization features, see [Network Tokenization & Mobile Wallets](#6.1).

## Gateway Implementations Overview

Active Merchant provides two distinct CyberSource gateway implementations that can be used independently based on integration requirements:

| Gateway | API Type | Class | Authentication |
|---------|----------|-------|----------------|
| CyberSource SOAP | XML/SOAP | `CyberSourceGateway` | Username/Password or Certificate |
| CyberSource REST | JSON/REST | `CyberSourceRestGateway` | HTTP Signature with Public/Private Keys |

```mermaid
graph TB
    subgraph "Active Merchant CyberSource"
        Common["CyberSourceCommon<br/>Module"]
        SOAP["CyberSourceGateway<br/>(SOAP/XML)"]
        REST["CyberSourceRestGateway<br/>(REST/JSON)"]
    end
    
    subgraph "CyberSource APIs"
        SOAPEndpoint["SOAP Transaction<br/>Processor API"]
        RESTEndpoint["REST Payments API<br/>(v2)"]
    end
    
    subgraph "Authentication Methods"
        UserPass["Username/Password"]
        Cert["Certificate-based"]
        HTTPSig["HTTP Signature"]
    end
    
    Common --> SOAP
    Common --> REST
    
    SOAP --> SOAPEndpoint
    REST --> RESTEndpoint
    
    SOAP --> UserPass
    SOAP --> Cert  
    REST --> HTTPSig
    
    classDef gateway fill:#e1f5fe
    classDef api fill:#f3e5f5
    classDef auth fill:#e8f5e8
    
    class SOAP,REST gateway
    class SOAPEndpoint,RESTEndpoint api
    class UserPass,Cert,HTTPSig auth
```

Sources: [lib/active_merchant/billing/gateways/cyber_source.rb:1-950](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:1-524](), [lib/active_merchant/billing/gateways/cyber_source/cyber_source_common.rb:1-37]()

## Core Architecture and Shared Functionality

Both gateways inherit from the base `Gateway` class and include the `CyberSourceCommon` module for shared utility functions:

```mermaid
classDiagram
    class Gateway {
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +purchase(money, payment, options)
        +void(authorization, options)
        +refund(money, authorization, options)
        +verify(payment, options)
    }
    
    class CyberSourceCommon {
        +address_names(address_name, payment_method)
        +lookup_country_code(country_field)
        +eligible_for_zero_auth?(payment_method, options)
        +check_billing_field_value(default, submitted)
    }
    
    class CyberSourceGateway {
        +test_url: String
        +live_url: String
        +supported_cardtypes: Array
        +supported_countries: Array
        +calculate_tax(creditcard, options)
        +store(payment_method, options)
        +unstore(reference, options)
        +adjust(money, authorization, options)
    }
    
    class CyberSourceRestGateway {
        +test_url: String
        +live_url: String
        +supported_cardtypes: Array
        +credit(money, payment, options)
    }
    
    Gateway <|-- CyberSourceGateway
    Gateway <|-- CyberSourceRestGateway
    CyberSourceCommon <|-- CyberSourceRestGateway
    
    CyberSourceGateway --> "uses" CyberSourceCommon
```

### Shared Constants and Configuration

Both gateways share common configuration for supported card types, countries, and currencies:

| Configuration | SOAP Gateway | REST Gateway |
|---------------|--------------|--------------|
| **Supported Countries** | 18 countries including US, CA, GB, DE, JP | Same as SOAP |
| **Default Currency** | USD | USD |
| **Currencies Without Fractions** | JPY | JPY |
| **Test Mode** | Separate test/live URLs | Separate test/live URLs |

Sources: [lib/active_merchant/billing/gateways/cyber_source.rb:60-67](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:11-18](), [lib/active_merchant/billing/gateways/cyber_source/cyber_source_common.rb:1-37]()

## SOAP Gateway Implementation

The `CyberSourceGateway` class implements CyberSource's XML-based SOAP API and provides the most comprehensive feature set.

### Authentication and Initialization

The SOAP gateway supports two authentication methods:

```ruby
# Username/Password authentication
gateway = CyberSourceGateway.new(
  login: 'your_username',
  password: 'your_transaction_key'
)

# Certificate-based authentication  
gateway = CyberSourceGateway.new(
  login: 'your_username',
  public_key: public_key_pem,
  private_key: private_key_pem
)
```

### Core Transaction Flow

```mermaid
flowchart TD
    Start["Transaction Request"] --> Validate["validate_payment_method?"]
    Validate -->|Valid| BuildReq["build_*_request()"]
    Validate -->|Invalid| Error["Return Error Response"]
    
    BuildReq --> AddData["Add Transaction Data:<br/>- add_payment_method_or_subscription<br/>- add_address<br/>- add_business_rules_data<br/>- add_merchant_data"]
    
    AddData --> Commit["commit(xml_request, action, money, options)"]
    Commit --> SSLPost["ssl_post(url, xml, headers)"]
    SSLPost --> Parse["parse(response_xml)"]
    Parse --> Response["Response.new(success, message, params)"]
    
    Response --> End["Return Response Object"]
    Error --> End
```

### Supported Card Types and Payment Methods

The SOAP gateway supports an extensive range of payment methods:

```ruby
# Supported card types from cyber_source.rb:69-80
CREDIT_CARD_CODES = {
  visa: '001',
  master: '002', 
  american_express: '003',
  discover: '004',
  diners_club: '005',
  jcb: '007',
  dankort: '034',
  maestro: '042',
  elo: '054',
  carnet: '002'
}
```

### Advanced SOAP Features

The SOAP implementation provides several unique capabilities:

| Feature | Method | Description |
|---------|--------|-------------|
| **Tax Calculation** | `calculate_tax()` | Calculate taxes for line items |
| **Subscription Management** | `store()`, `update()`, `unstore()`, `retrieve()` | Customer profile management |
| **Incremental Authorization** | `adjust()` | Increase authorization amount |
| **Decision Manager** | Options hash | Fraud screening integration |
| **Level 2/3 Data** | Line items support | B2B transaction processing |

Sources: [lib/active_merchant/billing/gateways/cyber_source.rb:22-342](), [lib/active_merchant/billing/gateways/cyber_source.rb:380-600]()

## REST Gateway Implementation

The `CyberSourceRestGateway` class implements CyberSource's modern JSON-based REST API with HTTP signature authentication.

### Authentication and HTTP Signatures

The REST gateway uses HTTP signature authentication with HMAC-SHA256:

```mermaid
sequenceDiagram
    participant Client as "CyberSourceRestGateway"
    participant CS as "CyberSource REST API"
    
    Client->>Client: "Generate request payload"
    Client->>Client: "Calculate SHA-256 digest"
    Client->>Client: "Create signature string:<br/>host + date + request-target + digest + merchant-id"
    Client->>Client: "Sign with private key (HMAC-SHA256)"
    Client->>CS: "POST with Authorization header"
    CS->>CS: "Verify signature with public key"
    CS->>Client: "JSON response"
```

### REST API Request Structure

The REST gateway builds JSON requests with a consistent structure:

```json
{
  "clientReferenceInformation": {
    "code": "order_id",
    "reconciliationId": "reconciliation_id"
  },
  "paymentInformation": {
    "card": { "number": "...", "expirationMonth": "...", "expirationYear": "..." },
    "tokenizedCard": { "..." }
  },
  "orderInformation": {
    "amountDetails": { "totalAmount": "10.00", "currency": "USD" },
    "billTo": { "firstName": "...", "lastName": "..." },
    "shipTo": { "..." }
  },
  "processingInformation": {
    "capture": true,
    "commerceIndicator": "internet"
  }
}
```

### REST-Specific Features

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Level 2/3 Data** | `add_level_2_data()`, `add_level_3_data()` | Enhanced B2B transaction data |
| **3D Secure 2.0** | `add_three_ds()` | Modern authentication protocol |
| **Stored Credentials** | `add_stored_credentials()` | MIT/CIT transaction classification |
| **Network Tokenization** | `add_network_tokenization_card()` | Token-based payments |

Sources: [lib/active_merchant/billing/gateways/cyber_source_rest.rb:45-521](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:158-382]()

## Payment Methods Support

Both gateways support multiple payment methods with varying levels of functionality:

### Credit Cards and Network Tokens

```mermaid
graph LR
    subgraph "Payment Types"
        CC["Credit Cards"]
        NT["Network Tokens"]
        AP["Apple Pay"]
        GP["Google Pay"]
        BA["Bank Accounts"]
    end
    
    subgraph "Card Brands"
        Visa["Visa<br/>001"]
        Master["Mastercard<br/>002"]
        Amex["Amex<br/>003"]
        Discover["Discover<br/>004"]
        Others["JCB, Diners, etc."]
    end
    
    subgraph "Token Sources"
        NetworkToken["Network Token<br/>Source: :network_token"]
        ApplePayToken["Apple Pay<br/>Source: :apple_pay"]
        GooglePayToken["Google Pay<br/>Source: :google_pay"]
    end
    
    CC --> Visa
    CC --> Master
    CC --> Amex
    CC --> Discover
    CC --> Others
    
    NT --> NetworkToken
    AP --> ApplePayToken
    GP --> GooglePayToken
```

### Payment Method Validation

Both gateways include validation for supported payment methods:

```ruby
# From cyber_source.rb:345-351
def valid_payment_method?(payment_method, options)
  return true unless payment_method.is_a?(NetworkTokenizationCreditCard)
  
  brands = %w(visa master american_express)
  brands << 'discover' if options[:enable_cybs_discover_apple_pay]
  brands.include?(card_brand(payment_method))
end
```

Sources: [lib/active_merchant/billing/gateways/cyber_source.rb:345-351](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:237-281]()

## Advanced Features

### 3D Secure Authentication

Both gateways support 3D Secure 1.0 and 2.0 with brand-specific implementations:

| Card Brand | SOAP Implementation | REST Implementation |
|------------|-------------------|-------------------|
| **Visa** | `cavv` + `xid` | `cavv` + `xid` |
| **Mastercard** | `ucafAuthenticationData` + `ucafCollectionIndicator` | `ucafAuthenticationData` + `ucafCollectionIndicator` |
| **Other Brands** | Standard `cavv` implementation | Standard `cavv` implementation |

### Stored Credential Framework

The gateways implement the stored credential framework for recurring and installment payments:

```mermaid
graph TD
    Initial["Initial Transaction<br/>(CIT - Customer Initiated)"]
    Initial --> Store["Store Network Transaction ID"]
    Store --> Subsequent["Subsequent Transaction<br/>(MIT - Merchant Initiated)"]
    
    Subsequent --> Recurring["recurring"]
    Subsequent --> Installment["installment"] 
    Subsequent --> Unscheduled["unscheduled"]
    
    subgraph "Commerce Indicators"
        Recurring --> RecurringInd["commerceIndicator: 'recurring'"]
        Installment --> InstallmentInd["commerceIndicator: 'install'"]
        Unscheduled --> UnscheduledInd["commerceIndicator: 'internet'"]
    end
```

### Tax Calculation (SOAP Only)

The SOAP gateway provides comprehensive tax calculation capabilities:

```ruby
# Line items structure for tax calculation
line_items: [
  {
    declared_value: '100',
    quantity: '2', 
    code: 'default',
    description: 'Product Name',
    sku: 'SKU123',
    tax_amount: '10',
    national_tax: '5'
  }
]
```

Sources: [lib/active_merchant/billing/gateways/cyber_source.rb:283-313](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:127-149](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:344-382]()

## Configuration and Authentication

### Environment URLs

| Environment | SOAP Gateway | REST Gateway |
|-------------|--------------|--------------|
| **Test** | `https://ics2wstesta.ic3.com/commerce/1.x/transactionProcessor` | `https://apitest.cybersource.com` |
| **Production** | `https://ics2wsa.ic3.com/commerce/1.x/transactionProcessor` | `https://api.cybersource.com` |

### Required Configuration Options

```ruby
# SOAP Gateway options
{
  login: 'merchant_id',
  password: 'transaction_key',
  # OR for certificate auth:
  public_key: 'public_key_pem',
  private_key: 'private_key_pem',
  
  # Optional settings
  nexus: 'NC CA', # Tax nexus states
  ignore_avs: true,
  ignore_cvv: true,
  vat_reg_number: 'VAT123'
}

# REST Gateway options  
{
  merchant_id: 'merchant_id',
  public_key: 'key_id', 
  private_key: 'base64_encoded_secret'
}
```

Sources: [lib/active_merchant/billing/gateways/cyber_source.rb:168-195](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:45-48]()

## Testing Infrastructure

The CyberSource gateways include comprehensive test coverage with both unit and remote integration tests:

### Test Structure

```mermaid
graph TB
    subgraph "Unit Tests"
        SOAPUnit["CyberSourceTest<br/>(test/unit/gateways/)"]
        RESTUnit["CyberSourceRestTest<br/>(test/unit/gateways/)"]
    end
    
    subgraph "Remote Tests"  
        SOAPRemote["RemoteCyberSourceTest<br/>(test/remote/gateways/)"]
        RESTRemote["RemoteCyberSourceRestTest<br/>(test/remote/gateways/)"]
    end
    
    subgraph "Test Utilities"
        Fixtures["fixtures(:cyber_source)"]
        CommStub["CommStub Module"]
        TestCards["Test Credit Cards"]
    end
    
    SOAPUnit --> CommStub
    RESTUnit --> CommStub
    SOAPRemote --> Fixtures
    RESTRemote --> Fixtures
    
    SOAPUnit --> TestCards
    RESTUnit --> TestCards
```

### Test Coverage Areas

| Test Category | SOAP Tests | REST Tests |
|---------------|------------|------------|
| **Basic Transactions** | authorize, capture, purchase, void, refund | authorize, capture, purchase, void, refund |
| **Payment Methods** | Credit cards, network tokens, bank accounts | Credit cards, network tokens, Apple Pay, Google Pay |
| **Advanced Features** | Tax calculation, subscriptions, 3DS | Stored credentials, Level 2/3 data, 3DS |
| **Error Handling** | Response parsing, validation | HTTP errors, authentication failures |
| **Security** | Transcript scrubbing | Transcript scrubbing, signature verification |

Sources: [test/unit/gateways/cyber_source_test.rb:1-100](), [test/unit/gateways/cyber_source_rest_test.rb:1-100](), [test/remote/gateways/remote_cyber_source_test.rb:1-100](), [test/remote/gateways/remote_cyber_source_rest_test.rb:1-100]()

---

# Page: Authorize.Net

# Authorize.Net

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/apple_pay_payment_token.rb](lib/active_merchant/billing/apple_pay_payment_token.rb)
- [lib/active_merchant/billing/gateways/authorize_net.rb](lib/active_merchant/billing/gateways/authorize_net.rb)
- [lib/active_merchant/billing/gateways/nmi.rb](lib/active_merchant/billing/gateways/nmi.rb)
- [lib/active_merchant/billing/gateways/secure_pay.rb](lib/active_merchant/billing/gateways/secure_pay.rb)
- [lib/active_merchant/billing/payment_token.rb](lib/active_merchant/billing/payment_token.rb)
- [test/remote/gateways/remote_authorize_net_test.rb](test/remote/gateways/remote_authorize_net_test.rb)
- [test/remote/gateways/remote_nmi_test.rb](test/remote/gateways/remote_nmi_test.rb)
- [test/remote/gateways/remote_secure_pay_test.rb](test/remote/gateways/remote_secure_pay_test.rb)
- [test/unit/apple_pay_payment_token_test.rb](test/unit/apple_pay_payment_token_test.rb)
- [test/unit/gateways/authorize_net_test.rb](test/unit/gateways/authorize_net_test.rb)
- [test/unit/gateways/nmi_test.rb](test/unit/gateways/nmi_test.rb)
- [test/unit/gateways/secure_pay_test.rb](test/unit/gateways/secure_pay_test.rb)

</details>



## Purpose and Scope

This document covers the Authorize.Net gateway implementation in Active Merchant, providing comprehensive support for payment processing through Authorize.Net's API services. The implementation includes standard transaction processing, Customer Information Manager (CIM) functionality, network tokenization, and advanced features like stored credentials and 3D Secure authentication.

For information about other major payment gateways, see [Major Payment Gateways](#4). For network tokenization concepts across all gateways, see [Network Tokenization & Mobile Wallets](#6.1).

## Gateway Overview

The `AuthorizeNetGateway` class serves as the primary interface to Authorize.Net's payment processing services, supporting both traditional XML API transactions and CIM-based operations for stored payment methods.

### Gateway Configuration

| Property | Value | Description |
|----------|-------|-------------|
| **Test URL** | `https://apitest.authorize.net/xml/v1/request.api` | Sandbox environment endpoint |
| **Live URL** | `https://api2.authorize.net/xml/v1/request.api` | Production environment endpoint |
| **Supported Countries** | US, CA, AU | Geographic coverage |
| **Default Currency** | USD | Primary currency format |
| **Money Format** | `:dollars` | Decimal currency representation |

**Supported Card Types:**
- Visa, MasterCard, American Express
- Discover, Diners Club, JCB, Maestro

### Gateway Architecture

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(amount, payment, options)
        +authorize(amount, payment, options)
        +capture(amount, authorization, options)
        +refund(amount, authorization, options)
        +void(authorization, options)
    }
    
    class AuthorizeNetGateway {
        -@options: Hash
        +initialize(options)
        +purchase(amount, payment, options)
        +authorize(amount, payment, options)
        +capture(amount, authorization, options)
        +refund(amount, authorization, options)
        +void(authorization, options)
        +credit(amount, payment, options)
        +verify(payment_method, options)
        +store(credit_card, options)
        +unstore(authorization)
        +supports_network_tokenization?()
        +supports_scrubbing?()
        +scrub(transcript)
    }
    
    class Response {
        +success: Boolean
        +message: String
        +authorization: String
        +test: Boolean
        +avs_result: Hash
        +cvv_result: Hash
    }
    
    Gateway <|-- AuthorizeNetGateway
    AuthorizeNetGateway --> Response : returns
    
    note for AuthorizeNetGateway "Supports both normal transactions\nand CIM-based operations"
```

Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:5-18]()

## Core Transaction Methods

The gateway supports dual-mode operation: standard credit card transactions and CIM-based transactions using stored payment profiles.

### Transaction Flow Architecture

```mermaid
flowchart TD
    subgraph "Payment Method Detection"
        A["payment_method"] --> B{"is_a?(String)"}
        B -->|Yes| C["CIM Transaction"]
        B -->|No| D["Direct Transaction"]
    end
    
    subgraph "Direct Transactions"
        D --> D1["add_auth_purchase()"]
        D1 --> D2["XML: createTransactionRequest"]
        D2 --> D3["SSL POST to Authorize.Net"]
    end
    
    subgraph "CIM Transactions"
        C --> C1["add_cim_auth_purchase()"]
        C1 --> C2["XML: createCustomerProfileTransactionRequest"]
        C2 --> C3["SSL POST to Authorize.Net"]
    end
    
    subgraph "Response Processing"
        D3 --> E["parse_normal()"]
        C3 --> F["parse_cim()"]
        E --> G["Response Object"]
        F --> G
    end
```

### Primary Transaction Methods

| Method | Direct Transaction Type | CIM Transaction Type | Description |
|--------|------------------------|---------------------|-------------|
| `purchase()` | `authCaptureTransaction` | `profileTransAuthCapture` | Single-step payment processing |
| `authorize()` | `authOnlyTransaction` | `profileTransAuthOnly` | Authorization without capture |
| `capture()` | `priorAuthCaptureTransaction` | `profileTransPriorAuthCapture` | Capture previously authorized amount |
| `refund()` | `refundTransaction` | `profileTransRefund` | Return funds to customer |
| `void()` | `voidTransaction` | `profileTransVoid` | Cancel pending transaction |

### Payment Method Support

The gateway handles multiple payment method types through unified interfaces:

```mermaid
graph LR
    subgraph "Payment Methods"
        A["CreditCard"] --> E["add_credit_card()"]
        B["NetworkTokenizationCreditCard"] --> F["add_network_token()"]
        C["Check"] --> G["add_check()"]
        D["String (CIM Token)"] --> H["add_token_payment_method()"]
    end
    
    subgraph "Processing Logic"
        E --> I["Traditional XML Fields"]
        F --> J["Network Token Fields + Cryptogram"]
        G --> K["ACH/eCheck Fields"]
        H --> L["CIM Profile References"]
    end
```

Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:100-156](), [lib/active_merchant/billing/gateways/authorize_net.rb:411-426]()

## Customer Information Manager (CIM)

CIM provides secure storage and management of customer payment information on Authorize.Net's servers, enabling tokenized transactions without storing sensitive data locally.

### CIM Operation Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Gateway as "AuthorizeNetGateway"
    participant AuthNet as "Authorize.Net CIM API"
    
    Note over App,AuthNet: Customer Profile Creation
    App->>Gateway: store(credit_card, options)
    Gateway->>AuthNet: createCustomerProfileRequest
    AuthNet-->>Gateway: customerProfileId + paymentProfileId
    Gateway-->>App: authorization token
    
    Note over App,AuthNet: Subsequent Transactions
    App->>Gateway: purchase(amount, token, options)
    Gateway->>AuthNet: createCustomerProfileTransactionRequest
    AuthNet-->>Gateway: transaction response
    Gateway-->>App: Response object
```

### CIM Methods and XML Structures

| Operation | Method | XML Root Element | Purpose |
|-----------|--------|------------------|---------|
| **Create Profile** | `store()` | `createCustomerProfileRequest` | Initial customer/payment storage |
| **Add Payment Method** | `store()` with `customer_profile_id` | `createCustomerPaymentProfileRequest` | Add card to existing profile |
| **Delete Profile** | `unstore()` | `deleteCustomerProfileRequest` | Remove stored customer data |
| **Process Transaction** | `purchase()`, `authorize()` | `createCustomerProfileTransactionRequest` | Use stored payment data |

### CIM Authorization Format

CIM transactions return composite authorization strings containing multiple identifiers:

```
Format: "customerProfileId#customerPaymentProfileId#transactionType"
Example: "12345678#87654321#cim_purchase"
```

The `auth_was_for_cim?()` method detects CIM transactions by checking for the `#cim_` suffix in authorization strings.

Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:202-214](), [lib/active_merchant/billing/gateways/authorize_net.rb:772-796](), [lib/active_merchant/billing/gateways/authorize_net.rb:1140-1144]()

## Network Tokenization & Mobile Wallets

The gateway provides comprehensive support for network tokenization, including Apple Pay, Google Pay, and card network tokens with cryptographic validation.

### Network Token Detection and Processing

```mermaid
flowchart TD
    A["Payment Method"] --> B{"network_token?(payment_method, options, action)"}
    B -->|True| C["add_network_token()"]
    B -->|False| D["add_credit_card()"]
    
    C --> E["Set isPaymentToken: true"]
    E --> F["Add cryptogram field"]
    F --> G["Standard card fields (number, expiry)"]
    
    D --> H["Traditional card processing"]
    
    subgraph "Network Token Validation"
        I["payment_method.instance_of?(NetworkTokenizationCreditCard)"]
        J["action != :credit"]
        I --> K["AND"]
        J --> K
        K --> B
    end
```

### Mobile Wallet Support

The gateway automatically detects and processes mobile wallet payments through network tokenization:

| Payment Source | Token Type | Cryptogram Field | Additional Requirements |
|----------------|------------|------------------|------------------------|
| **Apple Pay** | `NetworkTokenizationCreditCard` | `payment_cryptogram` | ECI value, source identification |
| **Google Pay** | `NetworkTokenizationCreditCard` | `payment_cryptogram` | ECI value, source identification |
| **Network Tokens** | `NetworkTokenizationCreditCard` | `payment_cryptogram` | Card brand validation |

### Network Tokenization XML Structure

```xml
<payment>
  <creditCard>
    <cardNumber>4111111111111111</cardNumber>
    <expirationDate>12/2024</expirationDate>
    <isPaymentToken>true</isPaymentToken>
    <cryptogram>dGVzdGNyeXB0b2dyYW1YWFhYWFhYWFhYWFg9PQ==</cryptogram>
  </creditCard>
</payment>
```

Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:428-430](), [lib/active_merchant/billing/gateways/authorize_net.rb:536-545](), [lib/active_merchant/billing/gateways/authorize_net.rb:238-255]()

## Advanced Features

### Stored Credentials Framework

The gateway implements comprehensive stored credential indicators to comply with card network mandates for recurring and merchant-initiated transactions.

#### Stored Credential Processing Logic

```mermaid
graph TD
    A["stored_credential options"] --> B{"initial_transaction?"}
    
    B -->|True| C{"reason_type == 'recurring'?"}
    B -->|False| D{"initiator == 'cardholder'?"}
    
    C -->|True| E["isFirstRecurringPayment: true"]
    C -->|False| F["isFirstSubsequentAuth: true"]
    
    D -->|True| G["isStoredCredentials: true"]
    D -->|False| H["isSubsequentAuth: true"]
    
    H --> I["Add originalNetworkTransId"]
    
    subgraph "XML Elements"
        E --> J["processingOptions"]
        F --> J
        G --> J
        H --> J
        I --> K["subsequentAuthInformation"]
    end
```

#### Stored Credential Options

| Parameter | Values | Purpose |
|-----------|--------|---------|
| `initial_transaction` | `true/false` | First use of stored credential |
| `reason_type` | `recurring`, `installment`, `unscheduled` | Transaction categorization |
| `initiator` | `cardholder`, `merchant` | Who initiated the transaction |
| `network_transaction_id` | String | Original transaction network ID |

### 3D Secure Authentication

The gateway supports both 3D Secure 1.0 and 2.0 authentication through cardholder authentication fields:

```xml
<cardholderAuthentication>
  <authenticationIndicator>05</authenticationIndicator>
  <cardholderAuthenticationValue>dGVzdGNhdnZkYXRh</cardholderAuthenticationValue>
</cardholderAuthentication>
```

### Level 2/3 Processing

Support for enhanced commercial card processing with detailed transaction data:

| Feature | XML Element | Purpose |
|---------|-------------|---------|
| **Tax Information** | `<tax>` | Tax amount and description |
| **Duty Information** | `<duty>` | Import duty details |
| **Shipping** | `<shipping>` | Shipping cost breakdown |
| **Line Items** | `<lineItems>` | Item-level transaction data |
| **Purchase Order** | `<poNumber>` | Corporate purchase order reference |

Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:747-770](), [lib/active_merchant/billing/gateways/authorize_net.rb:597-607](), [lib/active_merchant/billing/gateways/authorize_net.rb:692-741]()

## Error Handling and Response Processing

### AVS and CVV Result Mapping

The gateway provides standardized result code mapping for Address Verification System (AVS) and Card Verification Value (CVV) responses:

```mermaid
graph LR
    subgraph "Authorize.Net Codes"
        A1["A - Address Match"] --> B1["AM Standard: A"]
        A2["Y - Full Match"] --> B2["AM Standard: Y"] 
        A3["N - No Match"] --> B3["AM Standard: N"]
        A4["E - AVS Error"] --> B4["AM Standard: E"]
    end
    
    subgraph "Active Merchant Standard"
        B1 --> C["AVSResult Object"]
        B2 --> C
        B3 --> C
        B4 --> C
    end
```

### Error Code Standardization

The gateway maps Authorize.Net-specific error codes to Active Merchant standard error codes:

| Authorize.Net Code | Standard Error Code | Description |
|--------------------|-------------------|-------------|
| `22`, `23` | `card_declined` | Card declined by issuer |
| `2315` | `invalid_number` | Invalid card number |
| `2316`, `37` | `invalid_expiry_date` | Invalid expiration date |
| `2317`, `38` | `expired_card` | Card has expired |
| `244`, `378` | `incorrect_cvc` | CVV verification failed |

### Response Parsing Architecture

```mermaid
flowchart TD
    A["Raw XML Response"] --> B{"cim_action?(action)"}
    B -->|True| C["parse_cim()"]
    B -->|False| D["parse_normal()"]
    
    C --> E["Extract CIM-specific fields"]
    D --> F["Extract transaction fields"]
    
    E --> G["Build Response Hash"]
    F --> G
    
    G --> H["Create Response Object"]
    H --> I["Set AVS/CVV Results"]
    H --> J["Map Error Codes"]
    H --> K["Return to Application"]
```

Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:22-58](), [lib/active_merchant/billing/gateways/authorize_net.rb:834-863](), [lib/active_merchant/billing/gateways/authorize_net.rb:902-972]()

## Testing Infrastructure

### Test Coverage Structure

The Authorize.Net gateway includes comprehensive testing across multiple dimensions:

| Test Type | File Location | Coverage |
|-----------|---------------|----------|
| **Unit Tests** | `test/unit/gateways/authorize_net_test.rb` | Mocked API responses, request validation |
| **Remote Tests** | `test/remote/gateways/remote_authorize_net_test.rb` | Live API integration testing |
| **Feature Tests** | Individual test methods | Network tokens, CIM, stored credentials |

### Key Test Scenarios

```mermaid
graph TD
    subgraph "Payment Method Tests"
        A["Credit Card Transactions"]
        B["Apple Pay / Google Pay"]
        C["ACH / eCheck Processing"]
        D["Track Data (Card Present)"]
    end
    
    subgraph "CIM Functionality"
        E["Profile Creation"]
        F["Payment Profile Management"]
        G["Stored Payment Transactions"]
    end
    
    subgraph "Advanced Features"
        H["Stored Credentials"]
        I["3D Secure Authentication"]
        J["Level 2/3 Processing"]
        K["Market Type Detection"]
    end
    
    A --> L["Comprehensive Test Suite"]
    B --> L
    C --> L
    D --> L
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

### Test Configuration Requirements

The gateway supports testing with various credential types based on test environment needs:

- **Public Test Credentials**: Available for basic integration testing
- **Contact Required**: Some advanced features require merchant setup
- **IP Restrictions**: Certain test scenarios require whitelisted IP addresses

Sources: [test/unit/gateways/authorize_net_test.rb:10-34](), [test/remote/gateways/remote_authorize_net_test.rb:4-59]()

---

# Page: Worldpay

# Worldpay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/payment_express.rb](lib/active_merchant/billing/gateways/payment_express.rb)
- [lib/active_merchant/billing/gateways/trans_first_transaction_express.rb](lib/active_merchant/billing/gateways/trans_first_transaction_express.rb)
- [lib/active_merchant/billing/gateways/worldpay.rb](lib/active_merchant/billing/gateways/worldpay.rb)
- [test/comm_stub.rb](test/comm_stub.rb)
- [test/remote/gateways/remote_payment_express_test.rb](test/remote/gateways/remote_payment_express_test.rb)
- [test/remote/gateways/remote_trans_first_transaction_express_test.rb](test/remote/gateways/remote_trans_first_transaction_express_test.rb)
- [test/remote/gateways/remote_worldpay_test.rb](test/remote/gateways/remote_worldpay_test.rb)
- [test/unit/gateways/payment_express_test.rb](test/unit/gateways/payment_express_test.rb)
- [test/unit/gateways/trans_first_transaction_express_test.rb](test/unit/gateways/trans_first_transaction_express_test.rb)
- [test/unit/gateways/worldpay_test.rb](test/unit/gateways/worldpay_test.rb)

</details>



This document covers the Worldpay gateway implementation within Active Merchant, providing comprehensive transaction support and fraud management capabilities. The Worldpay gateway is one of the major Tier 1 payment processors supported by Active Merchant.

For information about other major payment gateways, see [Major Payment Gateways](#4). For details about the base Gateway architecture, see [Gateway Base Class](#3.1).

## Overview and Architecture

The `WorldpayGateway` class implements Worldpay's XML-based payment processing API, supporting a wide range of transaction types and advanced features including 3D Secure authentication, network tokenization, and comprehensive fraud management.

### Gateway Architecture

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +void(authorization, options)
        +refund(money, authorization, options)
    }
    
    class WorldpayGateway {
        +test_url: String
        +live_url: String
        +default_currency: "GBP"
        +supported_countries: Array
        +supported_cardtypes: Array
        +initialize(options)
        +purchase(money, payment_method, options)
        +authorize(money, payment_method, options)
        +capture(money, authorization, options)
        +void(authorization, options)
        +refund(money, authorization, options)
        +credit(money, payment_method, options)
        +verify(payment_method, options)
        +store(credit_card, options)
        +inquire(authorization, options)
        +supports_network_tokenization?()
        +supports_scrubbing()
        +scrub(transcript)
    }
    
    class MultiResponse {
        +run()
        +process()
        +success?()
        +responses: Array
    }
    
    Gateway <|-- WorldpayGateway
    WorldpayGateway --> MultiResponse : uses
    
    note for WorldpayGateway "Supports 100+ countries\nMultiple card types\nNetwork tokenization\n3D Secure 1.0/2.0\nAdvanced fraud features"
```

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:5-159]()

### Core Configuration and Constants

The gateway includes extensive configuration supporting global commerce requirements:

| Configuration | Details |
|---------------|---------|
| **Supported Countries** | 100+ countries including US, CA, GB, EU, APAC regions |
| **Supported Card Types** | visa, master, american_express, discover, jcb, maestro, elo, naranja, cabal, unionpay, patagonia_365, tarjeta_sol |
| **Default Currency** | GBP |
| **Currency Handling** | Special handling for currencies without fractions and three decimal places |
| **URLs** | Separate test and live endpoints for secure processing |

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:6-23]()

## Transaction Processing

### Core Transaction Methods

```mermaid
graph TD
    A["purchase(money, payment_method, options)"] --> B["MultiResponse.run"]
    B --> C["authorize(money, payment_method, options)"]
    B --> D["capture(money, authorization, options)"]
    
    E["authorize(money, payment_method, options)"] --> F["authorize_request"]
    F --> G["build_authorization_request"]
    G --> H["commit('authorize', xml_request)"]
    
    I["capture(money, authorization, options)"] --> J["MultiResponse.run"]
    J --> K["inquire_request (validation)"]
    J --> L["capture_request"]
    L --> M["build_capture_request"]
    
    N["void(authorization, options)"] --> O["MultiResponse.run"]
    O --> P["inquire_request (validation)"]
    O --> Q["cancel_request"]
    
    R["refund(money, authorization, options)"] --> S["MultiResponse.run"]
    S --> T["inquire_request (validation)"]
    S --> U["refund_request"]
```

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:56-104]()

### Advanced Transaction Features

The gateway supports several specialized transaction types:

**Credit Operations**
- Standard credit transactions
- Fast fund credits for immediate disbursements
- Account Funding Transactions (AFT) for money movement

**Verification and Storage**
- Card verification with $0 or $1 authorization
- Secure card storage with tokenization
- Transaction inquiry for status checking

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:110-141]()

## Payment Method Handling

### Payment Method Support Matrix

```mermaid
graph LR
    A["payment_details(payment_method, options)"] --> B{"Payment Method Type"}
    
    B --> C["Credit Card"]
    B --> D["Network Token"]
    B --> E["Encrypted Wallet"]
    B --> F["Stored Token"]
    B --> G["Pay As Order"]
    
    C --> C1["payment_type: :credit"]
    D --> D1["payment_type: :network_token"]
    E --> E1["payment_type: :encrypted_wallet"]
    F --> F1["payment_type: :token"]
    G --> G1["payment_type: :pay_as_order"]
    
    D1 --> D2["NETWORK_TOKEN_TYPE mapping"]
    D2 --> D3["APPLEPAY"]
    D2 --> D4["GOOGLEPAY"]
    D2 --> D5["NETWORKTOKEN"]
```

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:644-692]()

### Network Tokenization

The gateway provides comprehensive support for network tokenization including Apple Pay and Google Pay:

**Network Token Types**
```ruby
NETWORK_TOKEN_TYPE = {
  apple_pay: 'APPLEPAY',
  google_pay: 'GOOGLEPAY', 
  network_token: 'NETWORKTOKEN'
}
```

**ECI Handling**
- Automatic ECI value determination based on payment method
- Default ECI support for missing values
- Version-specific handling for different token types

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:25-29](), [lib/active_merchant/billing/gateways/worldpay.rb:162-168]()

## Advanced Features

### 3D Secure Authentication

The gateway supports both 3D Secure 1.0 and 2.0 protocols:

**3D Secure 2.0 Features**
- Additional authentication data support
- Browser information handling
- Challenge window size configuration
- Risk data integration

**Implementation**
- `add_additional_3ds_data` for 2.0 specific fields
- `add_3ds_exemption` for exemption handling
- `add_three_d_secure` for authentication results

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:519-528](), [lib/active_merchant/billing/gateways/worldpay.rb:769-782]()

### Stored Credentials and Recurring Payments

```mermaid
graph TD
    A["Stored Credential Options"] --> B["Gateway-Specific Fields"]
    A --> C["Normalized Fields"]
    
    B --> B1["stored_credential_usage: FIRST/USED"]
    B --> B2["stored_credential_initiated_reason"]
    B --> B3["stored_credential_transaction_id"]
    
    C --> C1["stored_credential.initiator"]
    C --> C2["stored_credential.reason_type"]
    C --> C3["stored_credential.initial_transaction"]
    C --> C4["stored_credential.network_transaction_id"]
    
    C1 --> D["merchant/cardholder"]
    C2 --> E["recurring/installment/unscheduled"]
```

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:799-832]()

### Level 2/3 Data Processing

The gateway supports enhanced B2B transaction data:

**Level 2 Data**
- Invoice reference numbers
- Customer references  
- Tax amounts and exemptions
- Shipping information

**Level 3 Data**
- Line item details
- Product codes and descriptions
- Quantity and unit costs
- Tax amounts per item

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:262-328]()

### Fraud Management and Risk Data

Comprehensive fraud prevention features include:

**Risk Data Types**
- Authentication risk data with timestamps
- Shopper account risk indicators
- Transaction risk assessments
- Custom fraud sight data

**Sub-Merchant Data**
- Platform facilitator information
- Sub-merchant identification
- Address and tax ID data

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:530-622]()

## XML Request Processing

### Request Building Architecture

```mermaid
graph TD
    A["build_request"] --> B["XML Builder with DTD"]
    B --> C["paymentService wrapper"]
    C --> D{"Request Type"}
    
    D --> E["Authorization Request"]
    D --> F["Capture Request"]
    D --> G["Inquiry Request"]
    D --> H["Store Request"]
    
    E --> E1["build_authorization_request"]
    F --> F1["build_capture_request"]
    G --> G1["build_order_inquiry_request"]
    H --> H1["build_store_request"]
    
    E1 --> I["add_payment_method"]
    E1 --> J["add_amount"]
    E1 --> K["add_shopper"]
    E1 --> L["add_fraud_sight_data"]
```

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:210-260]()

### Security and Data Protection

**Sensitive Data Scrubbing**
The gateway implements comprehensive data scrubbing for security compliance:

```ruby
def scrub(transcript)
  transcript.
    gsub(%r((Authorization: Basic )\w+), '\1[FILTERED]').
    gsub(%r((<cardNumber>)\d+(</cardNumber>)), '\1[FILTERED]\2').
    gsub(%r((<cvc>)[^<]+(</cvc>)), '\1[FILTERED]\2')
    # Additional patterns for tokens, cryptograms, account references
end
```

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:150-158]()

## Error Handling and Response Processing

### AVS and CVC Code Mapping

The gateway provides standardized result mapping:

| Worldpay Code | Standard Code | Description |
|---------------|---------------|-------------|
| A | M | Address matches |
| B | P | Postcode matches, address not verified |
| C | Z | Postcode matches, address does not match |

**CVC Result Mapping**
- A: CVV matches (M)
- B: Not provided (P)  
- C: Not checked (P)
- D: Does not match (N)

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:31-49]()

### MultiResponse Pattern

Complex operations use the `MultiResponse` pattern for transaction chains:

```mermaid
sequenceDiagram
    participant C as Client
    participant W as WorldpayGateway
    participant M as MultiResponse
    participant A as API
    
    C->>W: purchase(amount, card)
    W->>M: MultiResponse.run
    M->>W: authorize(amount, card)
    W->>A: Authorization Request
    A-->>W: Authorization Response
    W-->>M: Authorization Result
    M->>W: capture(amount, auth_id)
    W->>A: Capture Request
    A-->>W: Capture Response
    W-->>M: Capture Result
    M-->>C: Combined Response
```

Sources: [lib/active_merchant/billing/gateways/worldpay.rb:57-61](), [lib/active_merchant/billing/gateways/worldpay.rb:71-78]()

## Testing Infrastructure

The gateway includes comprehensive testing coverage:

**Unit Tests**
- Transaction method testing
- Payment method type detection
- Request building validation
- Response parsing verification

**Remote Tests**  
- Live API integration testing
- Network tokenization validation
- 3D Secure flow testing
- Stored credential workflows

Sources: [test/unit/gateways/worldpay_test.rb:1-50](), [test/remote/gateways/remote_worldpay_test.rb:1-100]()

---

# Page: Regional & Specialty Gateways

# Regional & Specialty Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/checkout_v2.rb](lib/active_merchant/billing/gateways/checkout_v2.rb)
- [lib/active_merchant/billing/gateways/d_local.rb](lib/active_merchant/billing/gateways/d_local.rb)
- [lib/active_merchant/billing/gateways/mercado_pago.rb](lib/active_merchant/billing/gateways/mercado_pago.rb)
- [lib/active_merchant/billing/gateways/orbital.rb](lib/active_merchant/billing/gateways/orbital.rb)
- [lib/active_merchant/billing/gateways/orbital/orbital_codes.rb](lib/active_merchant/billing/gateways/orbital/orbital_codes.rb)
- [lib/active_merchant/billing/gateways/xpay.rb](lib/active_merchant/billing/gateways/xpay.rb)
- [test/remote/gateways/remote_checkout_v2_test.rb](test/remote/gateways/remote_checkout_v2_test.rb)
- [test/remote/gateways/remote_d_local_test.rb](test/remote/gateways/remote_d_local_test.rb)
- [test/remote/gateways/remote_mercado_pago_test.rb](test/remote/gateways/remote_mercado_pago_test.rb)
- [test/remote/gateways/remote_orbital_test.rb](test/remote/gateways/remote_orbital_test.rb)
- [test/remote/gateways/remote_xpay_test.rb](test/remote/gateways/remote_xpay_test.rb)
- [test/unit/gateways/checkout_v2_test.rb](test/unit/gateways/checkout_v2_test.rb)
- [test/unit/gateways/d_local_test.rb](test/unit/gateways/d_local_test.rb)
- [test/unit/gateways/gateway_test.rb](test/unit/gateways/gateway_test.rb)
- [test/unit/gateways/mercado_pago_test.rb](test/unit/gateways/mercado_pago_test.rb)
- [test/unit/gateways/orbital_test.rb](test/unit/gateways/orbital_test.rb)
- [test/unit/gateways/xpay_test.rb](test/unit/gateways/xpay_test.rb)

</details>



This document covers payment gateways that serve specific geographic regions, emerging markets, or specialized payment use cases within the Active Merchant framework. These gateways typically target specific countries, regions, or market segments that are not fully served by the major global payment processors.

For information about the major global payment gateways like Stripe, Adyen, and Braintree, see [Major Payment Gateways](#4). For advanced payment features and security implementations, see [Advanced Features](#6).

## Gateway Classification and Architecture

Regional and specialty gateways in Active Merchant are organized into several categories based on their market focus and technical characteristics.

### Regional Gateway Categories

```mermaid
graph TB
    subgraph "Regional & Specialty Gateways"
        NA["North American Gateways"]
        EU["European Gateways"] 
        MR["Multi-Regional Gateways"]
        LG["Legacy Gateways"]
    end
    
    subgraph "North American Examples"
        NA --> Orbital["OrbitalGateway<br/>(Chase Paymentech)"]
        NA --> NMI["NMIGateway"]
        NA --> USAePay["UsaEPayGateway"]
    end
    
    subgraph "European Examples"
        EU --> CheckoutV2["CheckoutV2Gateway<br/>(Checkout.com)"]
        EU --> XPay["XpayGateway<br/>(Nexi Group)"]
        EU --> Credorax["CredoraxGateway"]
    end
    
    subgraph "Multi-Regional Examples"
        MR --> DLocal["DLocalGateway<br/>(Latin America + Asia)"]
        MR --> MercadoPago["MercadoPagoGateway<br/>(Latin America)"]
        MR --> Rapyd["RapydGateway"]
    end
    
    subgraph "Legacy Examples"
        LG --> Litle["LitleGateway<br/>(now Vantiv)"]
        LG --> PayeezyGateway["PayeezyGateway<br/>(First Data)"]
    end
```

**Regional Gateway Architecture Pattern**
```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
        +supports_scrubbing()
        +scrub(transcript)
    }
    
    class OrbitalGateway {
        +API_VERSION: "9.5"
        +supported_countries: ["US", "CA"]
        +supported_cardtypes: [visa, master, amex, discover, diners_club, jcb]
        +default_currency: "CAD"
        +add_customer_profile()
        +supports_network_tokenization()
    }
    
    class CheckoutV2Gateway {
        +supported_countries: ["AD", "AE", "AR", ...]
        +supported_cardtypes: [visa, master, amex, diners_club, maestro, discover, jcb, mada]
        +default_currency: "USD"
        +store(payment_method, options)
        +verify_payment(authorization, options)
    }
    
    class DLocalGateway {
        +supported_countries: ["AR", "BD", "BO", "BR", "CL", ...]
        +supported_cardtypes: [visa, master, amex, discover, jcb, diners_club, maestro, naranja, cabal, elo]
        +default_currency: "USD"
        +supports_network_tokenization()
        +inquire(authorization, options)
    }
    
    class MercadoPagoGateway {
        +supported_countries: ["AR", "BR", "CL", "CO", "MX", "PE", "UY"]
        +supported_cardtypes: [visa, master, amex, elo, cabal, naranja, creditel]
        +money_format: :dollars
        +verify(credit_card, options)
    }
    
    Gateway <|-- OrbitalGateway
    Gateway <|-- CheckoutV2Gateway
    Gateway <|-- DLocalGateway
    Gateway <|-- MercadoPagoGateway
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:31-86](), [lib/active_merchant/billing/gateways/checkout_v2.rb:3-14](), [lib/active_merchant/billing/gateways/d_local.rb:3-12](), [lib/active_merchant/billing/gateways/mercado_pago.rb:3-11]()

## API Architecture Patterns

Regional gateways implement diverse API patterns depending on their target markets and technical heritage.

### API Communication Patterns

```mermaid
graph TB
    subgraph "XML-Based APIs"
        Orbital["OrbitalGateway"] --> XMLReq["XML Request Building"]
        XMLReq --> XMLHeaders["Custom Headers<br/>MIME-Version: 1.1<br/>Content-Type: application/PTI95"]
        XMLHeaders --> XMLPost["SSL POST to<br/>Chase Paymentech"]
    end
    
    subgraph "REST JSON APIs"
        CheckoutV2["CheckoutV2Gateway"] --> JSONReq["JSON Request Building"]
        DLocal["DLocalGateway"] --> JSONReq
        MercadoPago["MercadoPagoGateway"] --> JSONReq
        
        JSONReq --> RESTHeaders["REST Headers<br/>Content-Type: application/json<br/>Authorization: Bearer/X-Api-Key"]
        RESTHeaders --> RESTPost["SSL POST to<br/>Modern API Endpoints"]
    end
    
    subgraph "Multi-Step APIs"
        XPay["XpayGateway"] --> ValidationStep["3DS Validation"]
        ValidationStep --> PaymentStep["Payment Processing"]
        PaymentStep --> MultiResponse["MultiResponse.run"]
    end
    
    subgraph "Tokenization Workflows"
        MercadoPago --> TokenFlow["Card Token Creation"]
        TokenFlow --> PaymentFlow["Payment with Token"]
        PaymentFlow --> MultiResponseMP["MultiResponse.run"]
    end
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:37-44](), [lib/active_merchant/billing/gateways/checkout_v2.rb:110-130](), [lib/active_merchant/billing/gateways/d_local.rb:296-309](), [lib/active_merchant/billing/gateways/mercado_pago.rb:18-24]()

## Geographic Coverage and Specializations

### Orbital Gateway - North American Enterprise

The `OrbitalGateway` represents a sophisticated North American payment processor with extensive enterprise features.

| Feature | Implementation | Geographic Focus |
|---------|----------------|------------------|
| **Countries** | `['US', 'CA']` | North America only |
| **Currency** | `default_currency = 'CAD'` | Multi-currency support |
| **Industries** | `ECOMMERCE_TRANSACTION`, `RECURRING_PAYMENT_TRANSACTION`, `MAIL_ORDER_TELEPHONE_ORDER_TRANSACTION` | Enterprise B2B/B2C |
| **Payment Methods** | Credit cards, ACH/eCheck, Network tokens | Traditional + modern |
| **Auth Types** | IP authentication, Username/Password | Enterprise security |

**Orbital-Specific Features:**
- Customer Profile Management with `CREATE`, `RETRIEVE`, `UPDATE`, `DELETE` actions
- Level 2/3 processing for B2B transactions  
- ECP (Electronic Check Processing) with multiple authorization methods
- Managed billing for recurring payments

Sources: [lib/active_merchant/billing/gateways/orbital.rb:78-86](), [lib/active_merchant/billing/gateways/orbital.rb:89-120](), [lib/active_merchant/billing/gateways/orbital.rb:266-288]()

### Checkout.com V2 - European Multi-Regional

The `CheckoutV2Gateway` exemplifies a modern European gateway with global reach.

```mermaid
graph LR
    subgraph "CheckoutV2Gateway Coverage"
        EU["European Core<br/>GB, FR, DE, IT, ES"]
        MENA["MENA Region<br/>AE, SA, QA, OM"]
        APAC["Asia Pacific<br/>AU, SG, MY, HK, JP"]
        LATAM["Latin America<br/>BR, CL, AR, CO, MX"]
    end
    
    subgraph "Authentication Methods"
        SecretKey["Secret Key Auth"]
        OAuth["OAuth2 Client Credentials"]
    end
    
    subgraph "Payment Methods"
        Cards["Traditional Cards"]
        NetworkTokens["Network Tokenization<br/>VTS, MDES, Apple Pay, Google Pay"]
        Regional["Regional Cards<br/>Mada (Saudi Arabia)"]
    end
    
    EU --> SecretKey
    MENA --> OAuth
    APAC --> SecretKey
    LATAM --> OAuth
    
    Cards --> CheckoutAPI["Checkout.com API"]
    NetworkTokens --> CheckoutAPI
    Regional --> CheckoutAPI
```

**Key Checkout.com Features:**
- OAuth2 authentication with automatic token refresh
- Network tokenization for Apple Pay, Google Pay, VTS, MDES
- 3D Secure 2.0 with challenge indicators and exemptions
- Multi-currency processing with automatic rate handling

Sources: [lib/active_merchant/billing/gateways/checkout_v2.rb:9-14](), [lib/active_merchant/billing/gateways/checkout_v2.rb:16-23](), [lib/active_merchant/billing/gateways/checkout_v2.rb:292-344]()

### DLocal - Emerging Markets Specialist

The `DLocalGateway` focuses on emerging markets across Latin America, Asia, and Africa.

| Region | Countries | Local Payment Methods | Currency Support |
|--------|-----------|----------------------|------------------|
| **Latin America** | AR, BO, BR, CL, CO, CR, DO, EC, GT, MX, PA, PY, PE, SV, UY | Local cards (Naranja, Cabal, Elo) | Local currencies |
| **Asia** | BD, CN, IN, ID, JP, MY, PH, TH, VN | Local payment networks | Multi-currency |
| **Africa** | CM, EG, GH, KE, MA, NG, SN, TZ, UG, ZA | Mobile payments, local cards | Local currencies |
| **Europe** | TR | Local card networks | EUR, TRY |

**DLocal-Specific Features:**
- Document number requirements for compliance: `post[:payer][:document] = options[:document]`
- Address parsing for local formats: `parse_street(address)`, `parse_house_number(address)`
- Network tokenization with stored credential types: `SUBSCRIPTION`, `UNSCHEDULED_CARD_ON_FILE`, `CARD_ON_FILE`
- 3D Secure validation with regional variations

Sources: [lib/active_merchant/billing/gateways/d_local.rb:7-9](), [lib/active_merchant/billing/gateways/d_local.rb:125-140](), [lib/active_merchant/billing/gateways/d_local.rb:154-166](), [lib/active_merchant/billing/gateways/d_local.rb:198-204]()

### Mercado Pago - Latin American Leader

The `MercadoPagoGateway` implements a tokenization-first approach common in Latin American markets.

```mermaid
sequenceDiagram
    participant Client
    participant MercadoPago
    participant CardTokens["Card Tokens API"]
    participant Payments["Payments API"]
    
    Client->>MercadoPago: purchase(money, card, options)
    MercadoPago->>CardTokens: POST /card_tokens
    Note over CardTokens: Tokenize card with<br/>cardholder identification
    CardTokens-->>MercadoPago: token + cardholder data
    MercadoPago->>Payments: POST /payments with token
    Note over Payments: Process payment using<br/>pre-validated token
    Payments-->>MercadoPago: payment result
    MercadoPago-->>Client: MultiResponse with authorization
```

**Mercado Pago Specializations:**
- Mandatory cardholder identification: `cardholder_identification_type`, `cardholder_identification_number`
- Regional card brands: Elo, Cabal, Naranja, Creditel, Patagonia 365, Tarjeta Sol
- Installment payments: `post[:installments] = options[:installments] ? options[:installments].to_i : 1`
- Tax handling for Brazilian/Colombian markets: `add_taxes(post, options)`

Sources: [lib/active_merchant/billing/gateways/mercado_pago.rb:18-24](), [lib/active_merchant/billing/gateways/mercado_pago.rb:82-96](), [lib/active_merchant/billing/gateways/mercado_pago.rb:225-235]()

## Implementation Patterns and Best Practices

### Error Handling and Response Processing

Regional gateways implement diverse success criteria and error handling patterns.

```mermaid
graph TB
    subgraph "Success Determination Patterns"
        OrbitalSuccess["Orbital: APPROVED codes<br/>['00', '08', '11', '24', ...]"]
        CheckoutSuccess["Checkout: HTTP 2xx + 'Succeeded'"]
        DLocalSuccess["DLocal: status_code in<br/>['100', '200', '400', '600', '700']"]
        MercadoSuccess["Mercado Pago: status 'accredited'"]
    end
    
    subgraph "Error Code Mapping"
        StandardError["Gateway::STANDARD_ERROR_CODE"]
        CustomError["Gateway-specific error codes"]
        RegionalError["Regional compliance errors"]
    end
    
    subgraph "Response Building"
        ResponseObj["Response.new()"]
        Authorization["authorization_from(response)"]
        NetworkTxId["network_transaction_id_from(response)"]
        ErrorCode["error_code_from(response)"]
    end
    
    OrbitalSuccess --> ResponseObj
    CheckoutSuccess --> ResponseObj
    DLocalSuccess --> ResponseObj
    MercadoSuccess --> ResponseObj
    
    StandardError --> ErrorCode
    CustomError --> ErrorCode
    RegionalError --> ErrorCode
    
    ResponseObj --> Authorization
    ResponseObj --> NetworkTxId
    ResponseObj --> ErrorCode
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:49-68](), [lib/active_merchant/billing/gateways/d_local.rb:244-252](), [lib/active_merchant/billing/gateways/mercado_pago.rb:313-329]()

### Security and Compliance Features

Regional gateways must handle diverse security requirements and compliance frameworks.

| Gateway | Scrubbing Implementation | Security Features | Compliance |
|---------|-------------------------|-------------------|------------|
| **Orbital** | XML field scrubbing: `<AccountNum>`, `<CardSecVal>`, `<MerchantID>` | IP authentication, Username/Password | PCI DSS |
| **Checkout.com** | JSON field scrubbing: `"number"`, `"cvv"`, `"cryptogram"` | OAuth2, API keys | PCI DSS, 3D Secure 2.0 |
| **DLocal** | Header/JSON scrubbing: `X-Trans-Key`, card fields | HMAC signatures | Regional KYC/AML |
| **Mercado Pago** | Access token and card field scrubbing | Bearer token authentication | Regional compliance |

**Example Scrubbing Implementation:**
```ruby
# Orbital XML scrubbing
transcript.gsub(%r((<AccountNum>).+(</AccountNum>)), '\1[FILTERED]\2')

# Checkout.com JSON scrubbing  
transcript.gsub(/("number\\":\\")\d+/, '\1[FILTERED]')

# DLocal header scrubbing
transcript.gsub(%r((X-Trans-Key: )\w+), '\1[FILTERED]')
```

Sources: [lib/active_merchant/billing/gateways/orbital.rb:298-312](), [lib/active_merchant/billing/gateways/checkout_v2.rb:98-107](), [lib/active_merchant/billing/gateways/d_local.rb:77-82]()

## Testing and Development Considerations

Regional gateways require specialized testing approaches due to their geographic and regulatory constraints.

### Test Infrastructure Patterns

```mermaid
graph TB
    subgraph "Test Data Requirements"
        OrbitalTest["Orbital: Salem vs Tampa MIDs<br/>IP whitelist requirements"]
        CheckoutTest["Checkout.com: Sandbox API<br/>OAuth test credentials"]
        DLocalTest["DLocal: Country-specific<br/>document requirements"]
        MercadoTest["Mercado Pago: Regional test cards<br/>Identification numbers"]
    end
    
    subgraph "Remote Test Challenges"
        IPRestriction["IP Restrictions"]
        RegionalCards["Regional Test Cards"]
        DocumentValidation["Document Validation"]
        CurrencyHandling["Multi-Currency Testing"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests with CommStub"]
        RemoteTests["Remote API Integration"]
        ComplianceTests["Regulatory Compliance"]
        CertificationTests["Gateway Certification"]
    end
    
    OrbitalTest --> IPRestriction
    CheckoutTest --> RegionalCards
    DLocalTest --> DocumentValidation
    MercadoTest --> CurrencyHandling
    
    IPRestriction --> RemoteTests
    RegionalCards --> RemoteTests
    DocumentValidation --> ComplianceTests
    CurrencyHandling --> CertificationTests
```

Sources: [test/remote/gateways/remote_orbital_test.rb:1-50](), [test/remote/gateways/remote_checkout_v2_test.rb:1-50](), [test/remote/gateways/remote_d_local_test.rb:1-50](), [test/remote/gateways/remote_mercado_pago_test.rb:1-50]()

Regional and specialty gateways provide essential coverage for markets not fully served by major global processors, implementing diverse API patterns, security requirements, and compliance frameworks tailored to their specific geographic and regulatory environments.

---

# Page: North American Gateways

# North American Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.rubocop_todo.yml](.rubocop_todo.yml)
- [lib/active_merchant/billing/gateways/d_local.rb](lib/active_merchant/billing/gateways/d_local.rb)
- [lib/active_merchant/billing/gateways/mercado_pago.rb](lib/active_merchant/billing/gateways/mercado_pago.rb)
- [lib/active_merchant/billing/gateways/orbital.rb](lib/active_merchant/billing/gateways/orbital.rb)
- [lib/active_merchant/billing/gateways/orbital/orbital_codes.rb](lib/active_merchant/billing/gateways/orbital/orbital_codes.rb)
- [lib/active_merchant/billing/gateways/usa_epay_advanced.rb](lib/active_merchant/billing/gateways/usa_epay_advanced.rb)
- [lib/active_merchant/billing/gateways/usa_epay_transaction.rb](lib/active_merchant/billing/gateways/usa_epay_transaction.rb)
- [test/remote/gateways/remote_d_local_test.rb](test/remote/gateways/remote_d_local_test.rb)
- [test/remote/gateways/remote_mercado_pago_test.rb](test/remote/gateways/remote_mercado_pago_test.rb)
- [test/remote/gateways/remote_orbital_test.rb](test/remote/gateways/remote_orbital_test.rb)
- [test/remote/gateways/remote_usa_epay_advanced_test.rb](test/remote/gateways/remote_usa_epay_advanced_test.rb)
- [test/remote/gateways/remote_usa_epay_transaction_test.rb](test/remote/gateways/remote_usa_epay_transaction_test.rb)
- [test/unit/gateways/d_local_test.rb](test/unit/gateways/d_local_test.rb)
- [test/unit/gateways/gateway_test.rb](test/unit/gateways/gateway_test.rb)
- [test/unit/gateways/mercado_pago_test.rb](test/unit/gateways/mercado_pago_test.rb)
- [test/unit/gateways/orbital_test.rb](test/unit/gateways/orbital_test.rb)
- [test/unit/gateways/usa_epay_advanced_test.rb](test/unit/gateways/usa_epay_advanced_test.rb)
- [test/unit/gateways/usa_epay_transaction_test.rb](test/unit/gateways/usa_epay_transaction_test.rb)

</details>



This document covers payment gateways primarily serving the United States and Canadian markets within Active Merchant. These gateways provide comprehensive payment processing capabilities including credit card transactions, ACH/check processing, and advanced features like 3D Secure authentication and network tokenization.

For information about European payment gateways, see [European Gateways](#5.2). For global and alternative payment methods, see [Multi-Regional & Alternative Payment Gateways](#5.3).

## Overview

North American payment gateways in Active Merchant focus on US and Canadian merchant accounts, supporting USD and CAD currencies along with region-specific payment methods and compliance requirements. These gateways typically offer robust feature sets including customer information management (CIM), recurring billing, and advanced fraud prevention tools.

```mermaid
graph TB
    subgraph "North American Gateway Ecosystem"
        OrbitalGateway["OrbitalGateway"]
        UsaEpayTransaction["UsaEpayTransactionGateway"]
        UsaEpayAdvanced["UsaEpayAdvancedGateway"]
        
        subgraph "Geographic Coverage"
            US["United States"]
            CA["Canada"]
        end
        
        subgraph "Core Features"
            CreditCards["Credit Card Processing"]
            ACH["ACH/Check Processing"]
            ThreeDS["3D Secure"]
            NetworkTokens["Network Tokenization"]
            CustomerProfiles["Customer Profiles"]
            RecurringBilling["Recurring Billing"]
        end
        
        OrbitalGateway --> US
        OrbitalGateway --> CA
        UsaEpayTransaction --> US
        UsaEpayAdvanced --> US
        
        OrbitalGateway --> CreditCards
        OrbitalGateway --> ACH
        OrbitalGateway --> ThreeDS
        OrbitalGateway --> NetworkTokens
        OrbitalGateway --> CustomerProfiles
        
        UsaEpayTransaction --> CreditCards
        UsaEpayTransaction --> ACH
        UsaEpayAdvanced --> CreditCards
        UsaEpayAdvanced --> ACH
        UsaEpayAdvanced --> CustomerProfiles
        UsaEpayAdvanced --> RecurringBilling
    end
```

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:78-86](), [lib/active_merchant/billing/gateways/usa_epay_transaction.rb:7-10](), [lib/active_merchant/billing/gateways/usa_epay_advanced.rb]()

## Orbital Gateway (Chase Paymentech)

The `OrbitalGateway` class represents Chase Paymentech's Orbital platform, one of the most comprehensive North American payment processors. It supports both US and Canadian merchants with extensive features for enterprise-level payment processing.

### Gateway Configuration and Endpoints

```mermaid
classDiagram
    class OrbitalGateway {
        +String test_url
        +String secondary_test_url
        +String live_url
        +String secondary_live_url
        +Array supported_countries
        +String default_currency
        +Array supported_cardtypes
        
        +initialize(options)
        +authorize(money, payment_source, options)
        +purchase(money, payment_source, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
        +verify(credit_card, options)
        +store(creditcard, options)
        +supports_network_tokenization()
        +supports_scrubbing()
    }
    
    class OrbitalCodes {
        <<module>>
        +CURRENCY_CODES
        +CURRENCY_EXPONENTS
        +AVS_CODES
    }
    
    class OrbitalSoftDescriptors {
        +merchant_name
        +product_description
        +merchant_city
        +merchant_phone
        +merchant_url
        +merchant_email
    }
    
    OrbitalGateway --|> Gateway
    OrbitalGateway ..> OrbitalCodes
    OrbitalGateway ..> OrbitalSoftDescriptors
```

The Orbital gateway uses dual endpoint configuration for redundancy:

- **Test URLs**: `orbitalvar1.chasepaymentech.com` and `orbitalvar2.chasepaymentech.com`
- **Live URLs**: `orbital1.chasepaymentech.com` and `orbital2.chasepaymentech.com`
- **API Version**: 9.5 with custom content type `application/PTI95`

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:72-86](), [lib/active_merchant/billing/gateways/orbital.rb:35-44]()

### Payment Method Support

Orbital supports comprehensive payment methods including traditional credit cards, network tokens, and ACH processing:

| Payment Method | Support Level | Notes |
|---|---|---|
| Visa, MasterCard, Amex | Full | Including network tokenization |
| Discover, Diners Club, JCB | Full | All transaction types |
| ACH/eCheck | Full | Multiple authorization methods |
| Network Tokens | Full | Apple Pay, Google Pay, etc. |
| Stored Credentials | Full | SCA compliance support |

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:80](), [lib/active_merchant/billing/gateways/orbital.rb:575-625]()

### Advanced Features

#### Customer Profile Management

The Orbital gateway provides comprehensive customer profile functionality through dedicated methods:

```ruby
# Customer profile operations
add_customer_profile(credit_card, options)
update_customer_profile(credit_card, options) 
retrieve_customer_profile(customer_ref_num)
delete_customer_profile(customer_ref_num)
```

Profile management includes customer reference number mapping and order data integration through the `CustomerProfileOrderOverrideInd` parameter.

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:266-288](), [lib/active_merchant/billing/gateways/orbital.rb:128-145]()

#### Level 2/3 Processing

Orbital supports detailed Level 2 and Level 3 processing for B2B transactions with comprehensive tax and line item handling:

```mermaid
graph LR
    subgraph "Level 2 Data"
        Tax["Tax Information"]
        PO["Purchase Orders"]
        Address["Destination Address"]
        AmexAddon["AMEX Addendums"]
    end
    
    subgraph "Level 3 Data"
        Freight["Freight Amount"]
        Duty["Duty Amount"]
        LineItems["Line Item Array"]
        VATFields["VAT Fields"]
    end
    
    subgraph "Processing Methods"
        add_level2_tax["add_level2_tax()"]
        add_level3_tax["add_level3_tax()"]
        add_line_items["add_line_items()"]
        add_level2_purchase["add_level2_purchase()"]
        add_level3_purchase["add_level3_purchase()"]
    end
    
    Tax --> add_level2_tax
    PO --> add_level2_purchase
    Freight --> add_level3_purchase
    LineItems --> add_line_items
```

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:395-488](), [lib/active_merchant/billing/gateways/orbital.rb:442-459]()

#### 3D Secure and Network Tokenization

Orbital implements comprehensive 3D Secure authentication with brand-specific handling:

- **Visa**: CAVV and XID parameters
- **MasterCard**: AAV, program protocol, and directory transaction ID
- **American Express**: AEVV with ASK program code
- **Discover**: Digital token cryptogram with DPB program code

Network tokenization support includes DPAN indication and cryptogram processing for all major mobile wallet providers.

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:653-796](), [lib/active_merchant/billing/gateways/orbital.rb:290-292]()

## USA ePay Gateways

Active Merchant provides two USA ePay gateway implementations serving different use cases and API preferences.

### USA ePay Transaction Gateway

The `UsaEpayTransactionGateway` implements USA ePay's simple transaction API using POST parameters:

```mermaid
flowchart TB
    subgraph "Transaction Types"
        AuthOnly["cc:authonly"]
        Sale["cc:sale"]
        Capture["cc:capture"]
        Refund["cc:refund"]
        Void["cc:void"]
        CheckSale["check:sale"]
        Store["cc:save"]
    end
    
    subgraph "Payment Methods"
        CreditCard["Credit Card"]
        TrackData["Track Data"]
        ACHCheck["ACH Check"]
        Token["Stored Token"]
    end
    
    subgraph "Features"
        SplitPayments["Split Payments"]
        RecurringFields["Recurring Fields"]
        CustomFields["Custom Fields"]
        LineItems["Line Items"]
    end
    
    CreditCard --> AuthOnly
    CreditCard --> Sale
    ACHCheck --> CheckSale
    Token --> Sale
    
    Sale --> SplitPayments
    Sale --> RecurringFields
    Sale --> CustomFields
    Sale --> LineItems
```

**Sources:** [lib/active_merchant/billing/gateways/usa_epay_transaction.rb:12-21](), [lib/active_merchant/billing/gateways/usa_epay_transaction.rb:208-232]()

### USA ePay Advanced Gateway

The `UsaEpayAdvancedGateway` implements USA ePay's SOAP-based Advanced interface for complex merchant requirements:

#### Customer Information Management

```ruby
# Customer operations
add_customer(customer_data, options)
update_customer(customer_number, customer_data, options)
delete_customer(customer_number, options)
search_customers(options)

# Payment method management
add_customer_payment_method(customer_number, payment_method, options)
update_customer_payment_method(customer_number, method_id, payment_method, options)
delete_customer_payment_method(customer_number, method_id, options)
get_customer_payment_method(customer_number, method_id, options)
```

The Advanced gateway supports comprehensive customer profiles with multiple payment methods, billing schedules, and detailed transaction history.

**Sources:** [lib/active_merchant/billing/gateways/usa_epay_advanced.rb]()

## Common Integration Patterns

### Error Handling and Response Processing

North American gateways implement standardized error code mapping for consistent merchant integration:

```mermaid
graph TD
    subgraph "Standard Error Codes"
        IncorrectNumber["STANDARD_ERROR_CODE[:incorrect_number]"]
        InvalidExpiry["STANDARD_ERROR_CODE[:invalid_expiry_date]"]
        ExpiredCard["STANDARD_ERROR_CODE[:expired_card]"]
        IncorrectCVC["STANDARD_ERROR_CODE[:incorrect_cvc]"]
        CardDeclined["STANDARD_ERROR_CODE[:card_declined]"]
    end
    
    subgraph "Gateway-Specific Codes"
        Orbital00011["'00011'"]
        Orbital00015["'00015'"]
        Orbital00017["'00017'"]
        UsaEpay10116["'10116'"]
        UsaEpay10127["'10127'"]
    end
    
    Orbital00011 --> IncorrectNumber
    Orbital00015 --> InvalidExpiry
    Orbital00017 --> ExpiredCard
    UsaEpay10116 --> IncorrectCVC
    UsaEpay10127 --> CardDeclined
```

**Sources:** [lib/active_merchant/billing/gateways/usa_epay_transaction.rb:23-40]()

### Testing Infrastructure

North American gateways benefit from comprehensive test coverage including both unit and remote integration tests:

| Test Type | Orbital | USA ePay Transaction | USA ePay Advanced |
|---|---|---|---|
| Unit Tests | ✓ | ✓ | ✓ |
| Remote Tests | ✓ | ✓ | ✓ |
| 3D Secure Tests | ✓ | ✗ | ✗ |
| Network Token Tests | ✓ | ✗ | ✗ |
| Customer Profile Tests | ✓ | ✗ | ✓ |

**Sources:** [test/unit/gateways/orbital_test.rb](), [test/remote/gateways/remote_orbital_test.rb](), [test/unit/gateways/usa_epay_transaction_test.rb](), [test/remote/gateways/remote_usa_epay_transaction_test.rb]()

### Transaction Flow Architecture

```mermaid
sequenceDiagram
    participant M as "Merchant Application"
    participant AM as "ActiveMerchant Gateway"
    participant G as "Gateway API"
    participant P as "Payment Processor"
    
    M->>AM: purchase(money, payment, options)
    AM->>AM: build_request_xml()
    AM->>AM: add_payment_source()
    AM->>AM: add_address()
    AM->>AM: add_stored_credentials()
    AM->>G: ssl_post(url, post_data, headers)
    G->>P: Process Transaction
    P-->>G: Transaction Result
    G-->>AM: XML/JSON Response
    AM->>AM: parse_response()
    AM-->>M: Response Object
```

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:174-176](), [lib/active_merchant/billing/gateways/orbital.rb:967-1066]()

## Security and Compliance Features

### Data Scrubbing

All North American gateways implement transaction scrubbing to remove sensitive data from logs:

```ruby
# Orbital gateway scrubbing
def scrub(transcript)
  transcript.
    gsub(%r((<OrbitalConnectionUsername>).+(</OrbitalConnectionUsername>)), '\1[FILTERED]\2').
    gsub(%r((<AccountNum>).+(</AccountNum>)), '\1[FILTERED]\2').
    gsub(%r((<CardSecVal>).+(</CardSecVal>)), '\1[FILTERED]\2')
end
```

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:298-312](), [lib/active_merchant/billing/gateways/usa_epay_transaction.rb:126-133]()

### PCI DSS Compliance

North American gateways support PCI DSS compliance through:

- Tokenization services (Orbital SafeTech, USA ePay customer vaults)
- Network tokenization for mobile payments
- Sensitive data field identification and filtering
- Secure credential storage on gateway servers

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:146](), [lib/active_merchant/billing/gateways/orbital.rb:218-223]()

---

# Page: European Gateways

# European Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/airwallex.rb](lib/active_merchant/billing/gateways/airwallex.rb)
- [lib/active_merchant/billing/gateways/checkout_v2.rb](lib/active_merchant/billing/gateways/checkout_v2.rb)
- [lib/active_merchant/billing/gateways/credorax.rb](lib/active_merchant/billing/gateways/credorax.rb)
- [lib/active_merchant/billing/gateways/pay_trace.rb](lib/active_merchant/billing/gateways/pay_trace.rb)
- [lib/active_merchant/billing/gateways/xpay.rb](lib/active_merchant/billing/gateways/xpay.rb)
- [lib/active_merchant/errors.rb](lib/active_merchant/errors.rb)
- [test/remote/gateways/remote_airwallex_test.rb](test/remote/gateways/remote_airwallex_test.rb)
- [test/remote/gateways/remote_checkout_v2_test.rb](test/remote/gateways/remote_checkout_v2_test.rb)
- [test/remote/gateways/remote_credorax_test.rb](test/remote/gateways/remote_credorax_test.rb)
- [test/remote/gateways/remote_pay_trace_test.rb](test/remote/gateways/remote_pay_trace_test.rb)
- [test/remote/gateways/remote_xpay_test.rb](test/remote/gateways/remote_xpay_test.rb)
- [test/unit/gateways/airwallex_test.rb](test/unit/gateways/airwallex_test.rb)
- [test/unit/gateways/checkout_v2_test.rb](test/unit/gateways/checkout_v2_test.rb)
- [test/unit/gateways/credorax_test.rb](test/unit/gateways/credorax_test.rb)
- [test/unit/gateways/pay_trace_test.rb](test/unit/gateways/pay_trace_test.rb)
- [test/unit/gateways/xpay_test.rb](test/unit/gateways/xpay_test.rb)

</details>



This document covers European payment gateways implemented in Active Merchant, including their specific features, regional requirements, and implementation patterns. European gateways often have unique requirements such as Strong Customer Authentication (SCA), SEPA compliance, and multi-currency support across the EU.

For information about North American gateways, see [North American Gateways](#5.1). For multi-regional and alternative payment methods, see [Multi-Regional & Alternative Payment Gateways](#5.3).

## Overview

Active Merchant supports several major European payment processors, each with region-specific features and compliance requirements. These gateways handle European banking regulations, currency requirements, and authentication standards like 3D Secure 2.0.

## European Gateway Architecture

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +supports_scrubbing()
    }
    
    class CheckoutV2Gateway {
        +live_url: "api.checkout.com"
        +supported_countries: AD,AT,BE,BG,CY,CZ,DE,DK,EE,ES,FI,FR,GB...
        +default_currency: "USD"
        +oauth_authentication()
        +add_3ds(post, options)
        +add_network_token(post, payment_method)
    }
    
    class CredoraxGateway {
        +live_url: "assigned-subdomain.credorax.net"
        +supported_countries: AD,AT,BE,BG,HR,CY,CZ,DK,EE,FR,DE...
        +default_currency: "EUR"
        +add_3d_secure_1_data(post, options)
        +add_3ds_2_optional_fields(post, options)
    }
    
    class AirwallexGateway {
        +live_url: "pci-api.airwallex.com"
        +supported_countries: AT,AU,BE,BG,CY,CZ,DE,DK,EE,GR,ES,FI,FR,GB...
        +default_currency: "AUD"
        +setup_access_token()
        +add_stored_credential(post, options)
    }
    
    class XpayGateway {
        +live_url: "xpay.nexigroup.com"
        +supported_countries: AT,BE,CY,EE,FI,FR,DE,GR,IE,IT...
        +default_currency: "EUR"
        +validation(options)
        +complete_order_request(action, amount, credit_card, options)
    }
    
    Gateway <|-- CheckoutV2Gateway
    Gateway <|-- CredoraxGateway
    Gateway <|-- AirwallexGateway
    Gateway <|-- XpayGateway
```

**Sources:** [lib/active_merchant/billing/gateways/checkout_v2.rb:1-831](), [lib/active_merchant/billing/gateways/credorax.rb:1-615](), [lib/active_merchant/billing/gateways/airwallex.rb:1-394](), [lib/active_merchant/billing/gateways/xpay.rb:1-233]()

## Major European Gateways

### Checkout.com Unified Payments (CheckoutV2Gateway)

Checkout.com is a UK-based payment processor providing comprehensive European coverage with advanced features including OAuth authentication, network tokenization, and 3D Secure support.

#### Key Features

| Feature | Implementation |
|---------|----------------|
| OAuth Authentication | `setup_access_token()` method with token refresh |
| 3D Secure 2.0 | `add_3ds(post, options)` with challenge indicators |
| Network Tokenization | Support for Apple Pay, Google Pay, VTS, MDES |
| Multi-currency | 54+ countries including full European coverage |
| Level 2/3 Data | `add_level_two_three_data(post, options)` |

#### Authentication Methods

```mermaid
flowchart TD
    CheckoutInit["CheckoutV2Gateway.new(options)"] --> AuthCheck{"options[:secret_key]?"}
    AuthCheck -->|Yes| SecretAuth["Use Secret Key Authentication"]
    AuthCheck -->|No| OAuthFlow["OAuth Flow"]
    OAuthFlow --> TokenSetup["setup_access_token()"]
    TokenSetup --> TokenValid{"access_token_valid?()"}
    TokenValid -->|No| RefreshToken["Refresh OAuth Token"]
    TokenValid -->|Yes| ProcessRequest["Process Payment Request"]
    RefreshToken --> ProcessRequest
    SecretAuth --> ProcessRequest
```

**Sources:** [lib/active_merchant/billing/gateways/checkout_v2.rb:19-23](), [lib/active_merchant/billing/gateways/checkout_v2.rb:615-633](), [lib/active_merchant/billing/gateways/checkout_v2.rb:653-658]()

#### Network Tokenization Support

The `CheckoutV2Gateway` provides comprehensive support for network tokens and mobile wallets:

```mermaid
graph LR
    PaymentMethod["Payment Method"] --> NetworkToken{"NetworkTokenizationCreditCard?"}
    NetworkToken -->|Yes| TokenType["token_type_from(payment_method)"]
    TokenType --> VTS["VTS (Visa)"]
    TokenType --> MDES["MDES (Mastercard)"]
    TokenType --> ApplePay["Apple Pay"]
    TokenType --> GooglePay["Google Pay"]
    
    VTS --> ECI05["Default ECI: '05'"]
    MDES --> ECICustom["Custom ECI"]
    ApplePay --> TokenSource["source: :apple_pay"]
    GooglePay --> TokenSource2["source: :google_pay"]
```

**Sources:** [lib/active_merchant/billing/gateways/checkout_v2.rb:289-344](), [lib/active_merchant/billing/gateways/checkout_v2.rb:808-817]()

### Credorax Gateway

Credorax is a European payment processor specializing in high-risk and international transactions, with strong 3D Secure implementation and comprehensive fraud management.

#### Configuration

| Property | Value | Description |
|----------|-------|-------------|
| Default Currency | `EUR` | European focus |
| Supported Countries | 22 European countries | Full EU coverage |
| Test URL | `intconsole.credorax.com` | Sandbox environment |
| Live URL | Merchant-specific subdomain | Custom per merchant |

#### 3D Secure Implementation

Credorax provides dual support for 3D Secure 1.0 and 2.0 with comprehensive browser information collection:

```mermaid
flowchart TD
    ThreeDSCheck["3D Secure Options"] --> Version{"Version Check"}
    Version -->|"1.x"| ThreeDS1["add_3d_secure_1_data()"]
    Version -->|"2.x"| ThreeDS2["add_normalized_3d_secure_2_data()"]
    Version -->|"execute_threed + three_ds_2"| Browser["Browser Data Collection"]
    
    ThreeDS1 --> BuildI8["build_i8(eci, cavv, xid)"]
    ThreeDS2 --> BuildI8_2["build_i8(eci, cavv)"]
    Browser --> BrowserInfo["User Agent, Timezone, Screen Dimensions"]
    BrowserInfo --> RedirectURL["3DS Redirect URL Setup"]
```

**Sources:** [lib/active_merchant/billing/gateways/credorax.rb:412-452](), [lib/active_merchant/billing/gateways/credorax.rb:465-478](), [lib/active_merchant/billing/gateways/credorax.rb:415-437]()

### Airwallex Gateway

Airwallex provides European payment processing with focus on cross-border transactions and multi-currency support.

#### European Market Features

- **Supported Countries**: 28 European markets including major EU economies
- **Currency Support**: Multi-currency with automatic conversion
- **Authentication**: OAuth-based API access with token management
- **Mobile Payments**: 3D Secure integration for mobile wallet support

```mermaid
sequenceDiagram
    participant Client
    participant AirwallexGW as "AirwallexGateway"
    participant AuthAPI as "Authentication API"
    participant PaymentAPI as "Payment API"
    
    Client->>AirwallexGW: purchase(money, card, options)
    AirwallexGW->>AirwallexGW: create_payment_intent(money, options)
    AirwallexGW->>PaymentAPI: POST /payment_intents/create
    PaymentAPI-->>AirwallexGW: payment_intent_id
    AirwallexGW->>PaymentAPI: POST /payment_intents/{id}/confirm
    PaymentAPI-->>AirwallexGW: payment_response
    AirwallexGW-->>Client: Response
```

**Sources:** [lib/active_merchant/billing/gateways/airwallex.rb:38-52](), [lib/active_merchant/billing/gateways/airwallex.rb:163-177](), [lib/active_merchant/billing/gateways/airwallex.rb:130-150]()

### XPay Gateway (Nexi Group)

XPay is an Italian payment gateway by Nexi Group, serving European markets with a focus on Italian and broader European compliance.

#### Three-Step Payment Flow

XPay implements a unique three-step payment process:

1. **Validation**: `orders/3steps/validation`
2. **Payment Intent**: `orders/3steps/init` (preauth)
3. **Payment Execution**: `orders/3steps/payment`

```mermaid
stateDiagram-v2
    [*] --> Validation: validation(options)
    Validation --> OrderRequest: order_request(action, amount, post, credit_card, options)
    OrderRequest --> Preauth: action = :preauth
    OrderRequest --> Payment: action = :purchase/:authorize
    Preauth --> [*]
    Payment --> [*]
    
    note right of Validation: 3DS validation parameters
    note right of OrderRequest: Add invoice, card, customer data
```

**Sources:** [lib/active_merchant/billing/gateways/xpay.rb:75-86](), [lib/active_merchant/billing/gateways/xpay.rb:88-98](), [lib/active_merchant/billing/gateways/xpay.rb:16-24]()

## European-Specific Features

### Strong Customer Authentication (SCA)

European gateways must comply with PSD2 SCA requirements. Implementation patterns include:

| Gateway | SCA Implementation | Method |
|---------|------------------|---------|
| Checkout.com | 3DS challenge indicators | `add_3ds(post, options)` with `challenge_indicator` |
| Credorax | 3DS 2.0 browser data | `add_3ds_2_optional_fields(post, options)` |
| Airwallex | 3DS version formatting | `format_three_ds_version(three_d_secure)` |
| XPay | Validation step | `validation(options)` with 3DS parameters |

### Multi-Currency Support

European gateways handle multiple currencies with specific formatting:

```mermaid
graph TD
    CurrencyCheck["Currency Detection"] --> WithoutFractions{"currencies_without_fractions?"}
    WithoutFractions -->|Yes| NoDecimal["Amount / 100"]
    WithoutFractions -->|No| ThreeDecimal{"currencies_with_three_decimal_places?"}
    ThreeDecimal -->|Yes| ThreePlace["Amount / 1000"]
    ThreeDecimal -->|No| Standard["Amount / 100 (standard)"]
    
    Standard --> LocalizedAmount["localized_amount(money, currency)"]
    NoDecimal --> LocalizedAmount
    ThreePlace --> LocalizedAmount
```

**Sources:** [lib/active_merchant/billing/gateways/checkout_v2.rb:13-14](), [lib/active_merchant/billing/gateways/credorax.rb:25-26](), [lib/active_merchant/billing/gateways/xpay.rb:12]()

### Network Tokenization

European gateways support network tokenization for PCI compliance:

| Gateway | VTS Support | MDES Support | Apple Pay | Google Pay |
|---------|-------------|--------------|-----------|------------|
| Checkout.com | ✓ | ✓ | ✓ | ✓ |
| Credorax | ✓ | ✓ | ✓ | ✓ |
| Airwallex | ✓ | ✓ | ✓ | ✓ |
| XPay | Limited | Limited | ✗ | ✗ |

## Testing and Certification

### Remote Testing Requirements

European gateways often require specific testing procedures:

**Credorax**: IP whitelisting required for test environment access
```ruby
# NOTE: the IP address you run the remote tests from will need to be
# whitelisted by Credorax; contact support@credorax.com as necessary to
# request your IP address be added to the whitelist for your test account.
```

**Checkout.com**: Comprehensive OAuth and transaction testing
```ruby
def test_failed_access_token
  assert_raises(ActiveMerchant::OAuthResponseError) do
    gateway = CheckoutV2Gateway.new({ client_id: 'YOUR_CLIENT_ID', client_secret: 'YOUR_CLIENT_SECRET' })
    gateway.send :setup_access_token
  end
end
```

**Sources:** [lib/active_merchant/billing/gateways/credorax.rb:9-12](), [test/remote/gateways/remote_checkout_v2_test.rb:168-173]()

### Error Handling Patterns

European gateways implement standardized error mapping:

```mermaid
classDiagram
    class StandardErrorMapping {
        +STANDARD_ERROR_CODE[:invalid_number]
        +STANDARD_ERROR_CODE[:invalid_expiry_date]
        +STANDARD_ERROR_CODE[:expired_card]
        +STANDARD_ERROR_CODE[:incorrect_cvc]
        +STANDARD_ERROR_CODE[:card_declined]
        +error_code_from(succeeded, response, options)
    }
    
    class CheckoutV2ErrorMapping {
        +"20014": invalid_number
        +"20100": invalid_expiry_date
        +"20054": expired_card
        +"40104": incorrect_cvc
        +"20005": card_declined
    }
    
    class CredoraxErrorMapping {
        +"00": "Approved or completed successfully"
        +"05": "Do not Honour"
        +"14": "Invalid card number"
        +"51": "Insufficient funds"
        +"54": "Expired card"
    }
    
    StandardErrorMapping <|-- CheckoutV2ErrorMapping
    StandardErrorMapping <|-- CredoraxErrorMapping
```

**Sources:** [lib/active_merchant/billing/gateways/checkout_v2.rb:777-805](), [lib/active_merchant/billing/gateways/credorax.rb:37-134]()

---

# Page: Multi-Regional & Alternative Payment Gateways

# Multi-Regional & Alternative Payment Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruby-ci.yml](.github/workflows/ruby-ci.yml)
- [.rubocop.yml](.rubocop.yml)
- [circle.yml](circle.yml)
- [gemfiles/Gemfile.rails_master](gemfiles/Gemfile.rails_master)
- [lib/active_merchant/billing/gateways/braintree/token_nonce.rb](lib/active_merchant/billing/gateways/braintree/token_nonce.rb)
- [lib/active_merchant/billing/gateways/payeezy.rb](lib/active_merchant/billing/gateways/payeezy.rb)
- [lib/active_merchant/billing/gateways/paymentez.rb](lib/active_merchant/billing/gateways/paymentez.rb)
- [lib/active_merchant/billing/gateways/paymill.rb](lib/active_merchant/billing/gateways/paymill.rb)
- [lib/active_merchant/billing/gateways/rapyd.rb](lib/active_merchant/billing/gateways/rapyd.rb)
- [lib/active_merchant/billing/gateways/versa_pay.rb](lib/active_merchant/billing/gateways/versa_pay.rb)
- [test/remote/gateways/remote_braintree_token_nonce_test.rb](test/remote/gateways/remote_braintree_token_nonce_test.rb)
- [test/remote/gateways/remote_payeezy_test.rb](test/remote/gateways/remote_payeezy_test.rb)
- [test/remote/gateways/remote_paymentez_test.rb](test/remote/gateways/remote_paymentez_test.rb)
- [test/remote/gateways/remote_paymill_test.rb](test/remote/gateways/remote_paymill_test.rb)
- [test/remote/gateways/remote_rapyd_test.rb](test/remote/gateways/remote_rapyd_test.rb)
- [test/remote/gateways/remote_versa_pay_test.rb](test/remote/gateways/remote_versa_pay_test.rb)
- [test/unit/gateways/braintree_token_nonce_test.rb](test/unit/gateways/braintree_token_nonce_test.rb)
- [test/unit/gateways/payeezy_test.rb](test/unit/gateways/payeezy_test.rb)
- [test/unit/gateways/paymentez_test.rb](test/unit/gateways/paymentez_test.rb)
- [test/unit/gateways/paymill_test.rb](test/unit/gateways/paymill_test.rb)
- [test/unit/gateways/rapyd_test.rb](test/unit/gateways/rapyd_test.rb)
- [test/unit/gateways/versa_pay_test.rb](test/unit/gateways/versa_pay_test.rb)

</details>



This document covers payment gateways in Active Merchant that either support multiple geographic regions or provide alternative payment processing capabilities beyond the major tier-1 processors. These gateways enable merchants to accept payments in specific regional markets or through specialized payment networks.

For information about major global gateways like Stripe and Adyen, see [Major Payment Gateways](#4). For region-specific gateways limited to single countries, see [North American Gateways](#5.1) and [European Gateways](#5.2).

## Gateway Classification Overview

Active Merchant's multi-regional and alternative gateways can be categorized by their geographic scope and specialization:

```mermaid
graph TB
    subgraph "Multi-Regional Gateways"
        Rapyd["RapydGateway<br/>Global Coverage"]
        Paymill["PaymillGateway<br/>European Focus"]
    end
    
    subgraph "Regional Specialists"
        Paymentez["PaymentezGateway<br/>Latin America"]
        Payeezy["PayeezyGateway<br/>North America"]
    end
    
    subgraph "Alternative Processors"
        VersaPay["VersaPayGateway<br/>US Alternative"]
    end
    
    subgraph "Payment Method Types"
        Cards["Credit/Debit Cards"]
        ACH["ACH/Bank Transfers"] 
        Regional["Regional Methods"]
        Mobile["Mobile Wallets"]
    end
    
    Rapyd --> Cards
    Rapyd --> ACH
    Rapyd --> Regional
    Rapyd --> Mobile
    
    Paymentez --> Cards
    Paymentez --> Regional
    
    Payeezy --> Cards
    Payeezy --> ACH
    Payeezy --> Mobile
    
    Paymill --> Cards
    VersaPay --> Cards
```

Sources: [lib/active_merchant/billing/gateways/rapyd.rb:12-14](), [lib/active_merchant/billing/gateways/paymentez.rb:12-14](), [lib/active_merchant/billing/gateways/payeezy.rb:14-16](), [lib/active_merchant/billing/gateways/paymill.rb:6-10](), [lib/active_merchant/billing/gateways/versa_pay.rb:7-10]()

## Rapyd Gateway - Global Multi-Regional Platform

`RapydGateway` provides the most comprehensive multi-regional coverage in Active Merchant, supporting over 40 countries across multiple continents:

```mermaid
graph LR
    subgraph "RapydGateway Architecture"
        Gateway["RapydGateway"]
        
        subgraph "API Endpoints"
            MainAPI["api.rapyd.net/v1/"]
            RedirectAPI["payment-redirect.rapyd.net/v1/"]
        end
        
        subgraph "Payment Methods"
            CreditCards["Credit Cards<br/>pm_type variations"]
            ACHPayments["ACH Bank Transfers<br/>us_ach_bank"]
            LocalMethods["Local Payment Methods<br/>Regional variants"]
        end
        
        subgraph "Advanced Features"
            ThreeDS["3D Secure 1.0/2.0"]
            StoredCreds["Stored Credentials"]
            NetworkTokens["Network Tokenization"]
            FXSupport["Multi-Currency FX"]
        end
    end
    
    Gateway --> MainAPI
    Gateway --> RedirectAPI
    Gateway --> CreditCards
    Gateway --> ACHPayments
    Gateway --> LocalMethods
    Gateway --> ThreeDS
    Gateway --> StoredCreds
    Gateway --> NetworkTokens
    Gateway --> FXSupport
```

### Key Rapyd Features

The Rapyd implementation demonstrates several advanced multi-regional patterns:

**Geographic Coverage**: Supports 40+ countries including North America, Europe, Asia-Pacific, and others as defined in `supported_countries`.

**Payment Method Flexibility**: Uses a `pm_type` parameter to specify region-specific payment methods, such as:
- `us_debit_visa_card` for US market
- `gb_visa_card` for UK market  
- `mx_visa_card` for Mexico market

**Dual URL Architecture**: Implements both standard API and payment redirect flows through separate endpoint configurations.

**Advanced Authentication**: Uses HMAC-SHA256 signature generation for secure API communication.

Sources: [lib/active_merchant/billing/gateways/rapyd.rb:12](), [lib/active_merchant/billing/gateways/rapyd.rb:19](), [lib/active_merchant/billing/gateways/rapyd.rb:329-335](), [lib/active_merchant/billing/gateways/rapyd.rb:386-389]()

## Regional Payment Method Support Matrix

Different gateways support varying payment methods based on their regional focus:

| Gateway | Credit Cards | ACH/Bank | Regional Methods | Mobile Wallets | 3D Secure |
|---------|-------------|----------|------------------|----------------|-----------|
| `RapydGateway` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `PaymentezGateway` | ✓ | ✗ | ✓ (Elo, etc.) | ✗ | ✓ |
| `PayeezyGateway` | ✓ | ✓ | ✗ | ✓ (Apple Pay) | ✓ |
| `PaymillGateway` | ✓ | ✗ | ✗ | ✗ | ✓ |
| `VersaPayGateway` | ✓ | ✗ | ✗ | ✗ | ✗ |

Sources: [lib/active_merchant/billing/gateways/rapyd.rb:14](), [lib/active_merchant/billing/gateways/paymentez.rb:14](), [lib/active_merchant/billing/gateways/payeezy.rb:16](), [lib/active_merchant/billing/gateways/paymill.rb:10](), [lib/active_merchant/billing/gateways/versa_pay.rb:10]()

## Paymentez Gateway - Latin American Specialist

`PaymentezGateway` focuses on Latin American markets with support for regional card brands and local banking systems:

```mermaid
graph TD
    subgraph "PaymentezGateway Structure"
        Gateway["PaymentezGateway"]
        
        subgraph "Supported Regions"
            Mexico["MX - Mexico"]
            Ecuador["EC - Ecuador"] 
            Colombia["CO - Colombia"]
            Brazil["BR - Brazil"]
            Chile["CL - Chile"]
            Peru["PE - Peru"]
        end
        
        subgraph "Regional Card Support"
            Visa["Visa"]
            Master["Mastercard"]
            Amex["American Express"]
            Elo["Elo (Brazil)"]
            Olimpica["Olimpica"]
            Sodexo["Sodexo"]
            Carnet["Carnet"]
        end
        
        subgraph "Special Features"
            OTP["OTP Verification Flow"]
            ThreeDSv1["3D Secure v1"]
            ThreeDSv2["3D Secure v2"]
            MPI["External MPI Support"]
        end
    end
    
    Gateway --> Mexico
    Gateway --> Ecuador
    Gateway --> Colombia
    Gateway --> Brazil
    Gateway --> Chile
    Gateway --> Peru
    
    Gateway --> Visa
    Gateway --> Master
    Gateway --> Amex
    Gateway --> Elo
    Gateway --> Olimpica
    Gateway --> Sodexo
    Gateway --> Carnet
    
    Gateway --> OTP
    Gateway --> ThreeDSv1
    Gateway --> ThreeDSv2
    Gateway --> MPI
```

### Paymentez Regional Adaptations

**Card Brand Mapping**: Implements region-specific card brand codes through the `CARD_MAPPING` constant.

**OTP Flow Support**: Provides One-Time Password verification for certain markets through the `capture` method with verify flow options.

**3D Secure Integration**: Supports both v1 and v2 3D Secure through external MPI (Merchant Plug-In) data integration.

Sources: [lib/active_merchant/billing/gateways/paymentez.rb:12](), [lib/active_merchant/billing/gateways/paymentez.rb:41-54](), [lib/active_merchant/billing/gateways/paymentez.rb:86-101](), [lib/active_merchant/billing/gateways/paymentez.rb:214-230]()

## Payeezy Gateway - North American Enterprise

`PayeezyGateway` serves as an enterprise-focused solution for North American markets with advanced features:

```mermaid
graph TB
    subgraph "PayeezyGateway Enterprise Features"
        Gateway["PayeezyGateway"]
        
        subgraph "Market Coverage"
            US["United States"]
            CA["Canada"]
        end
        
        subgraph "Payment Methods"
            CC["Credit Cards"]
            Checks["Electronic Checks"]
            Tokens["FDTokens"]
            ApplePay["Apple Pay/Network Tokens"]
        end
        
        subgraph "Enterprise Features"
            StoredCreds["Stored Credentials Framework"]
            Level2["Level 2 Processing"]
            SoftDesc["Soft Descriptors"] 
            ThreeDS["3D Secure Integration"]
        end
        
        subgraph "API Environments"
            Test["Test Environment"]
            Integration["Integration (CAT)"]
            Production["Production"]
        end
    end
    
    Gateway --> US
    Gateway --> CA
    Gateway --> CC
    Gateway --> Checks
    Gateway --> Tokens
    Gateway --> ApplePay
    Gateway --> StoredCreds
    Gateway --> Level2
    Gateway --> SoftDesc
    Gateway --> ThreeDS
    Gateway --> Test
    Gateway --> Integration
    Gateway --> Production
```

### Payeezy Advanced Capabilities

**Multi-Environment Support**: Provides test, integration (CAT), and production environments through configurable base URLs.

**Network Tokenization**: Full support for Apple Pay and other network tokenization through the `NetworkTokenizationCreditCard` class integration.

**Stored Credentials**: Implements both legacy and standardized stored credential frameworks for recurring payments and merchant-initiated transactions.

**Enterprise Data**: Supports Level 2 processing data and comprehensive soft descriptor customization for statement management.

Sources: [lib/active_merchant/billing/gateways/payeezy.rb:8-10](), [lib/active_merchant/billing/gateways/payeezy.rb:279-293](), [lib/active_merchant/billing/gateways/payeezy.rb:340-366](), [lib/active_merchant/billing/gateways/payeezy.rb:396-404]()

## Common Multi-Regional Patterns

Several architectural patterns emerge across these multi-regional gateways:

```mermaid
graph TD
    subgraph "Multi-Regional Architecture Patterns"
        
        subgraph "Geographic Adaptation"
            CountryList["supported_countries Array"]
            CurrencyHandling["Multi-Currency Support"]
            LocalMethods["Region-Specific Payment Methods"]
        end
        
        subgraph "Authentication Patterns"
            TokenAuth["Token-Based Auth"]
            HMACAuth["HMAC Signature Auth"]
            BasicAuth["Basic Authentication"]
        end
        
        subgraph "Payment Method Handling"
            TypeMapping["Payment Type Mapping"]
            RegionalCards["Regional Card Brands"]
            LocalFormats["Local Data Formats"]
        end
        
        subgraph "Advanced Features"
            StoredPayments["Stored Payment Methods"]
            FraudPrevention["3D Secure/Fraud Tools"]
            Webhooks["Webhook/Callback Support"]
        end
    end
    
    CountryList --> TypeMapping
    CurrencyHandling --> LocalFormats
    LocalMethods --> RegionalCards
    
    TokenAuth --> StoredPayments
    HMACAuth --> FraudPrevention
    BasicAuth --> Webhooks
```

### Implementation Consistency

**Gateway Base Class Compliance**: All gateways inherit from the `Gateway` base class and implement standard transaction methods (`purchase`, `authorize`, `capture`, `refund`, `void`).

**Response Standardization**: Return standardized `Response` objects with consistent authorization, message, and parameter structures.

**Error Handling**: Implement gateway-specific error code mapping while maintaining consistent error reporting interfaces.

**Security Standards**: Provide transcript scrubbing capabilities to protect sensitive payment data in logs and debugging output.

Sources: [lib/active_merchant/billing/gateways/rapyd.rb:88-99](), [lib/active_merchant/billing/gateways/paymentez.rb:146-155](), [lib/active_merchant/billing/gateways/payeezy.rb:126-147](), [lib/active_merchant/billing/gateways/paymill.rb:61-70]()

## Integration Considerations

When implementing multi-regional and alternative gateways, several key considerations apply:

**Configuration Management**: These gateways often require region-specific configuration parameters beyond standard API credentials.

**Payment Method Selection**: Applications must handle region-specific payment method availability and routing logic.

**Currency and Localization**: Multi-regional gateways require careful currency handling and may support local formatting requirements.

**Compliance Requirements**: Different regions have varying PCI DSS, data protection, and financial regulatory requirements that affect implementation.

**Testing Strategies**: Multi-regional gateways often provide region-specific test environments and test data sets for comprehensive integration testing.

Sources: [test/remote/gateways/remote_rapyd_test.rb:1-531](), [test/remote/gateways/remote_paymentez_test.rb:1-336](), [test/remote/gateways/remote_payeezy_test.rb:1-400](), [test/remote/gateways/remote_paymill_test.rb:1-140]()

---

# Page: Legacy & Transitioning Gateways

# Legacy & Transitioning Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/elavon.rb](lib/active_merchant/billing/gateways/elavon.rb)
- [lib/active_merchant/billing/gateways/litle.rb](lib/active_merchant/billing/gateways/litle.rb)
- [lib/active_merchant/billing/gateways/viaklix.rb](lib/active_merchant/billing/gateways/viaklix.rb)
- [lib/active_merchant/billing/network_tokenization_credit_card.rb](lib/active_merchant/billing/network_tokenization_credit_card.rb)
- [test/remote/gateways/remote_elavon_test.rb](test/remote/gateways/remote_elavon_test.rb)
- [test/remote/gateways/remote_litle_certification_test.rb](test/remote/gateways/remote_litle_certification_test.rb)
- [test/remote/gateways/remote_litle_test.rb](test/remote/gateways/remote_litle_test.rb)
- [test/remote/gateways/remote_viaklix_test.rb](test/remote/gateways/remote_viaklix_test.rb)
- [test/unit/gateways/elavon_test.rb](test/unit/gateways/elavon_test.rb)
- [test/unit/gateways/litle_test.rb](test/unit/gateways/litle_test.rb)
- [test/unit/gateways/viaklix_test.rb](test/unit/gateways/viaklix_test.rb)
- [test/unit/network_tokenization_credit_card_test.rb](test/unit/network_tokenization_credit_card_test.rb)

</details>



This document covers payment gateways that are either legacy implementations with limited modern features or gateways undergoing transitions due to acquisitions, rebrandings, or technology migrations. These gateways require special consideration for implementation, maintenance, and migration planning.

For information about current major payment gateways, see [Major Payment Gateways](#4). For regional and specialty gateways that are actively maintained, see [Regional & Specialty Gateways](#5.1), [European Gateways](#5.2), and [Multi-Regional & Alternative Payment Gateways](#5.3).

## Gateway Transition Patterns

Legacy and transitioning gateways in Active Merchant typically fall into several categories based on their current status and feature support.

```mermaid
graph TB
    subgraph "Legacy Gateway Categories"
        Legacy["Legacy Gateways"]
        Transitioning["Transitioning Gateways"]
        Limited["Limited Feature Gateways"]
    end
    
    subgraph "Legacy Examples"
        ViaKLIX["ViaklixGateway"]
        OldAPI["Basic API Support"]
        MinFeatures["Minimal Features"]
    end
    
    subgraph "Transitioning Examples"
        Litle["LitleGateway"]
        Vantiv["Vantiv URLs"]
        BrandChange["Brand Transitions"]
    end
    
    subgraph "Modern Support Gaps"
        NoTokens["No Network Tokens"]
        NoMobile["No Mobile Wallets"]
        No3DS["Limited 3DS Support"]
        OldStandards["Legacy Standards"]
    end
    
    Legacy --> ViaKLIX
    Legacy --> OldAPI
    Legacy --> MinFeatures
    
    Transitioning --> Litle
    Transitioning --> Vantiv
    Transitioning --> BrandChange
    
    Limited --> NoTokens
    Limited --> NoMobile
    Limited --> No3DS
    Limited --> OldStandards
    
    ViaKLIX --> MinFeatures
    Litle --> Vantiv
```

**Sources:** [lib/active_merchant/billing/gateways/litle.rb:1-627](), [lib/active_merchant/billing/gateways/viaklix.rb:1-176](), [lib/active_merchant/billing/gateways/elavon.rb:1-508]()

## Litle to Vantiv Transition

The `LitleGateway` represents a classic example of a transitioning gateway where the company was acquired and rebranded from Litle to Vantiv, then to Worldpay/FIS.

### URL Evolution and Environment Support

```mermaid
graph LR
    subgraph "LitleGateway URL Structure"
        TestURL["test_url<br/>testvantivcnp.com"]
        PreliveURL["prelive_url<br/>vantivprelive.com"] 
        PostliveURL["postlive_url<br/>vantivpostlive.com"]
        LiveURL["live_url<br/>vantivcnp.com"]
    end
    
    subgraph "Environment Selection"
        URLOverride["url_override option"]
        TestMode["test? method"]
        EnvSelection["url() method"]
    end
    
    URLOverride --> PreliveURL
    URLOverride --> PostliveURL
    TestMode --> TestURL
    TestMode --> LiveURL
    
    EnvSelection --> TestURL
    EnvSelection --> PreliveURL
    EnvSelection --> PostliveURL
    EnvSelection --> LiveURL
```

The gateway maintains multiple environment URLs to support the transition:

```ruby
self.test_url = 'https://www.testvantivcnp.com/sandbox/communicator/online'
self.prelive_url = 'https://payments.vantivprelive.com/vap/communicator/online'
self.postlive_url = 'https://payments.vantivpostlive.com/vap/communicator/online'
self.live_url = 'https://payments.vantivcnp.com/vap/communicator/online'
```

**Sources:** [lib/active_merchant/billing/gateways/litle.rb:10-13]()

### Advanced Feature Support

Despite being a transitioning gateway, `LitleGateway` supports modern payment features including network tokenization, stored credentials, and Level 2/3 processing data.

```mermaid
graph TB
    subgraph "LitleGateway Features"
        NetworkTokens["NetworkTokenizationCreditCard<br/>Support"]
        StoredCreds["Stored Credential<br/>Framework"]
        Level23["Level 2/3<br/>Processing Data"]
        MobileWallets["Apple Pay /<br/>Android Pay"]
        ThreeDS["3D Secure<br/>Authentication"]
    end
    
    subgraph "Payment Methods"
        CreditCards["Credit Cards"]
        ECheck["eCheck/ACH"]
        Tokens["Gateway Tokens"]
        ApplePay["Apple Pay"]
        AndroidPay["Android Pay"]
    end
    
    subgraph "Transaction Types"
        Purchase["purchase()"]
        Authorize["authorize()"]
        Capture["capture()"]
        Refund["refund()"]
        Void["void()"]
        Store["store()"]
        Verify["verify()"]
    end
    
    NetworkTokens --> ApplePay
    NetworkTokens --> AndroidPay
    StoredCreds --> Purchase
    StoredCreds --> Authorize
    Level23 --> Purchase
    Level23 --> Authorize
    
    CreditCards --> Purchase
    ECheck --> Purchase
    Tokens --> Purchase
```

**Sources:** [lib/active_merchant/billing/gateways/litle.rb:27-231](), [lib/active_merchant/billing/gateways/litle.rb:408-418](), [lib/active_merchant/billing/gateways/litle.rb:421-441]()

### Stored Credential Implementation

The `LitleGateway` implements comprehensive stored credential support for recurring, installment, and unscheduled transactions:

**Sources:** [lib/active_merchant/billing/gateways/litle.rb:315-332](), [lib/active_merchant/billing/gateways/litle.rb:421-452]()

## ViaKLIX Legacy Gateway

The `ViaklixGateway` represents a traditional legacy gateway with basic functionality and limited modern feature support.

### Basic Architecture

```mermaid
graph TB
    subgraph "ViaklixGateway Structure"
        BaseClass["Gateway"]
        ViaklixClass["ViaklixGateway"]
        Actions["actions hash"]
        URLs["test_url / live_url"]
    end
    
    subgraph "Supported Operations"
        Purchase["purchase()"]
        Credit["credit()"]
        NoAuthorize["No authorize()"]
        NoCapture["No capture()"]
        NoStore["No store()"]
    end
    
    subgraph "Payment Methods"
        CreditCardsOnly["Credit Cards Only"]
        NoECheck["No eCheck"]
        NoTokens["No Tokens"]
        NoMobile["No Mobile Wallets"]
    end
    
    BaseClass --> ViaklixClass
    ViaklixClass --> Actions
    ViaklixClass --> URLs
    
    ViaklixClass --> Purchase
    ViaklixClass --> Credit
    
    CreditCardsOnly --> Purchase
    CreditCardsOnly --> Credit
```

The `ViaklixGateway` demonstrates legacy gateway characteristics:

```ruby
self.actions = {
  purchase: 'SALE',
  credit: 'CREDIT'
}
```

**Sources:** [lib/active_merchant/billing/gateways/viaklix.rb:10-13](), [lib/active_merchant/billing/gateways/viaklix.rb:38-61]()

### Limited Feature Set

Legacy gateways typically support only basic transaction types and payment methods:

**Sources:** [lib/active_merchant/billing/gateways/viaklix.rb:17-20](), [lib/active_merchant/billing/gateways/viaklix.rb:39-47](), [lib/active_merchant/billing/gateways/viaklix.rb:51-61]()

## Elavon MyVirtualMerchant

The `ElavonGateway` represents a mature gateway with comprehensive features but showing signs of architectural complexity that suggests transitional status.

### Comprehensive Feature Matrix

```mermaid
graph TB
    subgraph "ElavonGateway Capabilities"
        FullAPI["Complete Transaction API"]
        TokenSupport["Tokenization Support"]
        StoredCreds["Stored Credentials"]
        NetworkTokens["Network Tokenization"]
        Level3["Level 3 Processing"]
        MultiCurrency["Multi-Currency"]
    end
    
    subgraph "Transaction Types"
        Purchase["purchase()"]
        Authorize["authorize()"]
        Capture["capture()"]
        Refund["refund()"]
        Void["void()"]
        Credit["credit()"]
        Store["store()"]
        Update["update()"]
        Verify["verify()"]
    end
    
    subgraph "Payment Methods"
        Cards["Credit Cards"]
        Tokens["Gateway Tokens"]
        ApplePay["Apple Pay"]
        GooglePay["Google Pay"]
        ManualTokens["Manual Tokens"]
    end
    
    FullAPI --> Purchase
    FullAPI --> Authorize
    FullAPI --> Capture
    TokenSupport --> Store
    TokenSupport --> Update
    NetworkTokens --> ApplePay
    NetworkTokens --> GooglePay
```

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:22-33](), [lib/active_merchant/billing/gateways/elavon.rb:40-183]()

### Complex Stored Credential Handling

The `ElavonGateway` implements sophisticated stored credential logic with multiple network transaction ID formats:

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:367-387](), [lib/active_merchant/billing/gateways/elavon.rb:389-411](), [lib/active_merchant/billing/gateways/elavon.rb:446-448]()

## Migration Considerations

### Feature Gap Analysis

When working with legacy and transitioning gateways, developers should assess feature support gaps:

| Feature | LitleGateway | ElavonGateway | ViaklixGateway |
|---------|-------------|---------------|----------------|
| Network Tokenization | ✅ | ✅ | ❌ |
| Mobile Wallets | ✅ | ✅ | ❌ |
| Stored Credentials | ✅ | ✅ | ❌ |
| 3D Secure | ✅ | ❌ | ❌ |
| Level 2/3 Data | ✅ | ✅ | ❌ |
| Multi-Currency | ❌ | ✅ | ❌ |
| eCheck/ACH | ✅ | ❌ | ❌ |
| Authorization/Capture | ✅ | ✅ | ❌ |
| Tokenization | ✅ | ✅ | ❌ |

**Sources:** [lib/active_merchant/billing/gateways/litle.rb:17](), [lib/active_merchant/billing/gateways/elavon.rb:16](), [lib/active_merchant/billing/gateways/viaklix.rb:17]()

### Transition Planning

```mermaid
graph LR
    subgraph "Assessment Phase"
        CurrentGW["Current Gateway<br/>Assessment"]
        FeatureAudit["Feature Audit"]
        VolumeAnalysis["Transaction Volume<br/>Analysis"]
    end
    
    subgraph "Migration Phase"
        NewGWSelect["New Gateway<br/>Selection"]
        ParallelTesting["Parallel Testing"]
        GradualMigration["Gradual Migration"]
    end
    
    subgraph "Completion Phase"
        FullMigration["Full Migration"]
        LegacyDecommission["Legacy Decommission"]
        Monitoring["Ongoing Monitoring"]
    end
    
    CurrentGW --> FeatureAudit
    FeatureAudit --> VolumeAnalysis
    VolumeAnalysis --> NewGWSelect
    NewGWSelect --> ParallelTesting
    ParallelTesting --> GradualMigration
    GradualMigration --> FullMigration
    FullMigration --> LegacyDecommission
    LegacyDecommission --> Monitoring
```

**Sources:** [test/remote/gateways/remote_litle_test.rb:1-896](), [test/remote/gateways/remote_elavon_test.rb:1-532]()

### Testing Legacy Gateways

Legacy and transitioning gateways require comprehensive testing due to their evolving nature:

**Sources:** [test/unit/gateways/litle_test.rb:1-1925](), [test/unit/gateways/elavon_test.rb:1-1168](), [test/unit/gateways/viaklix_test.rb:1-78]()

## Support and Maintenance

### Documentation Gaps

Legacy gateways often have incomplete or outdated documentation. Key areas to verify:
- API endpoint changes
- Parameter deprecations  
- Feature availability
- Certification requirements

### Testing Requirements

Extensive testing is crucial for legacy gateways:
- Remote integration tests
- Certification test suites
- Feature compatibility tests
- Error handling validation

**Sources:** [test/remote/gateways/remote_litle_certification_test.rb:1-900](), [test/remote/gateways/remote_elavon_test.rb:210-326]()

---

# Page: Advanced Features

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

# Page: Network Tokenization & Mobile Wallets

# Network Tokenization & Mobile Wallets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/apple_pay_payment_token.rb](lib/active_merchant/billing/apple_pay_payment_token.rb)
- [lib/active_merchant/billing/gateways/authorize_net.rb](lib/active_merchant/billing/gateways/authorize_net.rb)
- [lib/active_merchant/billing/gateways/elavon.rb](lib/active_merchant/billing/gateways/elavon.rb)
- [lib/active_merchant/billing/gateways/nmi.rb](lib/active_merchant/billing/gateways/nmi.rb)
- [lib/active_merchant/billing/gateways/secure_pay.rb](lib/active_merchant/billing/gateways/secure_pay.rb)
- [lib/active_merchant/billing/gateways/viaklix.rb](lib/active_merchant/billing/gateways/viaklix.rb)
- [lib/active_merchant/billing/network_tokenization_credit_card.rb](lib/active_merchant/billing/network_tokenization_credit_card.rb)
- [lib/active_merchant/billing/payment_token.rb](lib/active_merchant/billing/payment_token.rb)
- [test/remote/gateways/remote_authorize_net_test.rb](test/remote/gateways/remote_authorize_net_test.rb)
- [test/remote/gateways/remote_elavon_test.rb](test/remote/gateways/remote_elavon_test.rb)
- [test/remote/gateways/remote_nmi_test.rb](test/remote/gateways/remote_nmi_test.rb)
- [test/remote/gateways/remote_secure_pay_test.rb](test/remote/gateways/remote_secure_pay_test.rb)
- [test/remote/gateways/remote_viaklix_test.rb](test/remote/gateways/remote_viaklix_test.rb)
- [test/unit/apple_pay_payment_token_test.rb](test/unit/apple_pay_payment_token_test.rb)
- [test/unit/gateways/authorize_net_test.rb](test/unit/gateways/authorize_net_test.rb)
- [test/unit/gateways/elavon_test.rb](test/unit/gateways/elavon_test.rb)
- [test/unit/gateways/nmi_test.rb](test/unit/gateways/nmi_test.rb)
- [test/unit/gateways/secure_pay_test.rb](test/unit/gateways/secure_pay_test.rb)
- [test/unit/gateways/viaklix_test.rb](test/unit/gateways/viaklix_test.rb)
- [test/unit/network_tokenization_credit_card_test.rb](test/unit/network_tokenization_credit_card_test.rb)

</details>



This document covers Active Merchant's support for network tokenization and mobile wallet payments, including Apple Pay, Google Pay, and EMV network tokens. For information about 3D Secure authentication, see [3D Secure Authentication](#6.2). For stored credentials and recurring payments, see [Stored Credentials & Recurring Payments](#6.3).

## Overview

Network tokenization and mobile wallets provide enhanced security for payment processing by replacing sensitive card data with cryptographic tokens. Active Merchant supports two main categories:

- **Mobile Wallets**: Apple Pay, Google Pay (formerly Android Pay) that use device-specific tokenization
- **Network Tokens**: EMV network tokenization specification tokens issued directly by card networks

## Core Architecture

### NetworkTokenizationCreditCard Class

The `NetworkTokenizationCreditCard` class extends the standard `CreditCard` class to handle tokenized payment methods.

```mermaid
classDiagram
    class CreditCard {
        +number: String
        +month: Integer
        +year: Integer
        +verification_value: String
        +brand: String
        +first_name: String
        +last_name: String
    }
    
    class NetworkTokenizationCreditCard {
        +payment_cryptogram: String
        +eci: String
        +transaction_id: String
        +metadata: Hash
        +payment_data: Hash
        +source: Symbol
        +mobile_wallet?(): Boolean
        +network_token?(): Boolean
        +encrypted_wallet?(): Boolean
    }
    
    CreditCard <|-- NetworkTokenizationCreditCard
```

**Key Differences from Standard Credit Cards:**
- `require_verification_value = false` - CVV not required for tokenized payments
- `require_name = false` - Cardholder name not required  
- Additional cryptographic fields for validation

**Sources: [lib/active_merchant/billing/network_tokenization_credit_card.rb:1-51]()**

### Payment Source Detection

Gateways determine payment method type and apply appropriate processing logic:

```mermaid
flowchart TD
    PaymentMethod["Payment Method Input"] --> IsString{"Is String?"}
    IsString -->|Yes| StoredCard["Stored Card Token"]
    IsString -->|No| IsNetworkToken{"Is NetworkTokenizationCreditCard?"}
    
    IsNetworkToken -->|Yes| CheckSource{"Check source field"}
    IsNetworkToken -->|No| RegularCard["Regular Credit Card"]
    
    CheckSource --> ApplePay[":apple_pay"]
    CheckSource --> GooglePay[":google_pay"] 
    CheckSource --> NetworkToken[":network_token"]
    CheckSource --> AndroidPay[":android_pay"]
    
    ApplePay --> MobileWallet["Mobile Wallet Processing"]
    GooglePay --> MobileWallet
    AndroidPay --> MobileWallet
    NetworkToken --> NetworkTokenProc["Network Token Processing"]
    
    StoredCard --> TokenProcessing["Token Processing"]
    RegularCard --> StandardProcessing["Standard Card Processing"]
    MobileWallet --> CryptogramValidation["Payment Cryptogram + ECI"]
    NetworkTokenProc --> TokenCryptogram["Token Cryptogram Processing"]
```

**Sources: [lib/active_merchant/billing/network_tokenization_credit_card.rb:20-40](), [lib/active_merchant/billing/gateways/authorize_net.rb:414-430](), [lib/active_merchant/billing/gateways/elavon.rb:197-205]()**

## Gateway Support Matrix

Different gateways provide varying levels of support for network tokenization:

| Gateway | Apple Pay | Google Pay | Network Tokens | Method |
|---------|-----------|------------|----------------|---------|
| Authorize.Net | ✅ | ✅ | ✅ | `supports_network_tokenization?` |
| Elavon | ✅ | ✅ | ❌ | `add_network_token` |
| NMI | ✅ | ✅ | ✅ | `supports_network_tokenization?` |

### Authorize.Net Implementation

Authorize.Net provides comprehensive network tokenization support:

```mermaid
flowchart TD
    AuthNetGateway["AuthorizeNetGateway"] --> CheckPayment{"network_token?(payment_method)"}
    CheckPayment -->|Yes| AddNetworkToken["add_network_token(xml, payment_method)"]
    CheckPayment -->|No| AddCreditCard["add_credit_card(xml, payment_method)"]
    
    AddNetworkToken --> SetFields["Set Fields:<br/>• cardNumber<br/>• expirationDate<br/>• isPaymentToken: true<br/>• cryptogram"]
    
    SetFields --> MarketType{"Add market_type?"}
    MarketType -->|Skip for Network Tokens| SkipRetail["Skip retail fields"]
```

**Key Implementation Details:**
- Uses `isPaymentToken: true` field to indicate tokenized payment
- Excludes market type and device type fields for network tokens
- Supports both payment cryptograms and network transaction validation

**Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:536-545](), [lib/active_merchant/billing/gateways/authorize_net.rb:428-430](), [lib/active_merchant/billing/gateways/authorize_net.rb:547-567]()**

### Elavon Implementation

Elavon handles mobile wallets through specialized payload encoding:

```mermaid
flowchart TD
    ElavonGateway["ElavonGateway"] --> AddPayment["add_payment(xml, payment_method)"]
    AddPayment --> CheckType{"Is NetworkTokenizationCreditCard?"}
    CheckType -->|Yes| AddNetworkToken["add_network_token(xml, payment_method)"]
    CheckType -->|No| AddCreditCard["add_creditcard(xml, payment_method)"]
    
    AddNetworkToken --> CheckSource{"payment_method.source"}
    CheckSource -->|:apple_pay| ApplePayField["ssl_applepay_web:<br/>URL encoded payment_data"]
    CheckSource -->|:google_pay| GooglePayField["ssl_google_pay:<br/>URL encoded payment_data"]
```

**Key Implementation Details:**
- URL encodes the entire `payment_data` hash
- Uses gateway-specific field names (`ssl_applepay_web`, `ssl_google_pay`)
- Requires `payment_data` field to be populated with wallet-specific payload

**Sources: [lib/active_merchant/billing/gateways/elavon.rb:220-228](), [lib/active_merchant/billing/gateways/elavon.rb:197-205]()**

### NMI Implementation

NMI provides flexible network tokenization with different field mappings:

```mermaid
flowchart TD
    NMIGateway["NMIGateway"] --> AddPaymentMethod["add_payment_method(post, payment_method)"]
    AddPaymentMethod --> CheckType{"Is NetworkTokenizationCreditCard?"}
    CheckType -->|Yes| AddNetworkTokenFields["add_network_token_fields(post, payment_method)"]
    
    AddNetworkTokenFields --> CheckSource{"payment_method.source"}
    CheckSource -->|:apple_pay| ApplePayFields["• cavv: payment_cryptogram<br/>• eci: eci<br/>• decrypted_applepay_data: 1"]
    CheckSource -->|:google_pay| GooglePayFields["• cavv: payment_cryptogram<br/>• eci: eci<br/>• decrypted_googlepay_data: 1"]
    CheckSource -->|Other| TokenFields["• token_cryptogram: payment_cryptogram"]
```

**Key Implementation Details:**
- Uses CAVV (Cardholder Authentication Verification Value) field for mobile wallets
- Sets specific flags to indicate decrypted wallet data
- Falls back to `token_cryptogram` for other network tokens

**Sources: [lib/active_merchant/billing/gateways/nmi.rb:195-204](), [lib/active_merchant/billing/gateways/nmi.rb:167-193]()**

## Payment Data Structure

### Apple Pay Token Structure

Apple Pay tokens contain nested cryptographic data:

```mermaid
graph TD
    ApplePayToken["Apple Pay Token"] --> PaymentData["payment_data"]
    PaymentData --> Version["version: 'EC_v1'"]
    PaymentData --> Data["data: (encrypted payload)"]
    PaymentData --> Signature["signature: (cryptographic signature)"]
    PaymentData --> Header["header"]
    
    Header --> EphemeralPublicKey["ephemeralPublicKey"]
    Header --> TransactionId["transactionId"] 
    Header --> PublicKeyHash["publicKeyHash"]
    
    ApplePayToken --> PaymentCryptogram["payment_cryptogram"]
    ApplePayToken --> ECI["eci"]
    ApplePayToken --> TransactionIdField["transaction_id"]
    ApplePayToken --> Metadata["metadata"]
```

**Sources: [test/unit/network_tokenization_credit_card_test.rb:10-17](), [lib/active_merchant/billing/network_tokenization_credit_card.rb:17-18]()**

### Google Pay Token Structure

Google Pay uses similar but distinct field structures:

```mermaid
graph TD
    GooglePayToken["Google Pay Token"] --> PaymentDataGP["payment_data"]
    PaymentDataGP --> VersionGP["version: 'EC_v1'"]
    PaymentDataGP --> DataGP["data: (encrypted payload)"]
    
    GooglePayToken --> PaymentCryptogramGP["payment_cryptogram"]
    GooglePayToken --> ECIGP["eci"]
    GooglePayToken --> SourceGP["source: :google_pay"]
```

## Usage Patterns

### Creating Network Tokenization Credit Cards

```ruby
# Apple Pay example from tests
apple_pay = network_tokenization_credit_card(
  '4111111111111111',
  brand: 'visa',
  eci: '05',
  month: '02', 
  year: '2035',
  source: :apple_pay,
  payment_cryptogram: 'EHuWW9PiBkWvqE5juRwDzAUFBAk=',
  transaction_id: '13456789'
)

# Google Pay example 
google_pay = network_tokenization_credit_card(
  '4111111111111111',
  brand: 'visa',
  eci: '05', 
  source: :google_pay,
  payment_cryptogram: 'EHuWW9PiBkWvqE5juRwDzAUFBAk='
)
```

**Sources: [test/unit/gateways/nmi_test.rb:33-53](), [test/remote/gateways/remote_nmi_test.rb:13-31]()**

### Gateway Processing

All supported gateways use the same interface for network tokenized payments:

```ruby
# Same interface regardless of gateway
response = gateway.purchase(amount, apple_pay_token, options)
response = gateway.authorize(amount, google_pay_token, options) 
```

**Sources: [test/remote/gateways/remote_authorize_net_test.rb:70-88](), [test/remote/gateways/remote_nmi_test.rb:172-197]()**

## Gateway Capability Detection

Gateways expose network tokenization support through the `supports_network_tokenization?` method:

```mermaid
flowchart TD
    Gateway["Gateway Instance"] --> SupportsMethod{"supports_network_tokenization?"}
    SupportsMethod -->|Authorize.Net| TestTransaction["Create test transaction<br/>with sample network token"]
    SupportsMethod -->|NMI| ReturnTrue["return true"]
    SupportsMethod -->|Others| ReturnFalse["return false (default)"]
    
    TestTransaction --> CheckResponse{"Response code != '155'?"}
    CheckResponse -->|Yes| Supported["Network tokenization supported"]
    CheckResponse -->|No| NotSupported["Payment method not supported"]
```

**Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:238-255](), [lib/active_merchant/billing/gateways/nmi.rb:144-146]()**

## Error Handling

Network tokenization failures typically manifest as specific error codes:

- **Authorize.Net**: Error code `155` indicates "Payment method not supported"
- **General**: Invalid cryptogram or ECI values result in transaction decline
- **Mobile Wallets**: Missing or malformed `payment_data` causes processing errors

**Sources: [lib/active_merchant/billing/gateways/authorize_net.rb:92-93](), [lib/active_merchant/billing/gateways/authorize_net.rb:254]()**

---

# Page: 3D Secure Authentication

# 3D Secure Authentication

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

This document covers 3D Secure (3DS) authentication implementation across Active Merchant gateways. 3D Secure provides an additional layer of authentication for card-not-present transactions by redirecting cardholders to their issuing bank for verification. This page documents how Active Merchant handles both 3DS 1.0 and 2.0 protocols across different payment gateways.

For network tokenization and mobile wallet processing, see [Network Tokenization & Mobile Wallets](#6.1). For stored credential handling, see [Stored Credentials & Recurring Payments](#6.3).

## 3D Secure Authentication Overview

3D Secure authentication in Active Merchant operates through two main approaches: gateway-managed authentication flows and standalone authentication data submission. The system supports both 3DS 1.0 and 2.0 protocols with gateway-specific implementations.

### 3DS Flow Architecture

```mermaid
flowchart TD
    Merchant["Merchant Application"] --> Gateway["Active Merchant Gateway"]
    Gateway --> Decision{"3DS Required?"}
    
    Decision -->|Yes| InitiateAuth["Initiate 3DS Authentication"]
    Decision -->|No| DirectAuth["Direct Authorization"]
    
    InitiateAuth --> GatewayFlow{"Gateway Flow Type"}
    
    GatewayFlow -->|Managed| RedirectFlow["Gateway-Managed Redirect"]
    GatewayFlow -->|Standalone| StandaloneFlow["Standalone Auth Data"]
    
    RedirectFlow --> IssuerAuth["Issuer Authentication Page"]
    StandaloneFlow --> ProcessAuth["Process with Auth Data"]
    
    IssuerAuth --> AuthResult["Authentication Result"]
    AuthResult --> ProcessAuth
    
    ProcessAuth --> FinalAuth["Final Authorization"]
    DirectAuth --> FinalAuth
    
    FinalAuth --> Response["Transaction Response"]
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:727-794](), [lib/active_merchant/billing/gateways/stripe.rb:300-305]()

## Gateway Implementation Patterns

Active Merchant implements 3DS authentication through several distinct patterns across different gateways:

### Gateway-Managed 3DS Flow

```mermaid
classDiagram
    class Gateway {
        +authorize(money, payment, options)
        +add_3ds(post, options)
        +add_3ds_authenticated_data(post, options)
    }
    
    class AdyenGateway {
        +execute_threed: boolean
        +threed_dynamic: boolean
        +three_ds_2: hash
        +add_browser_info()
        +add_3ds_request_data()
    }
    
    class StripeGateway {
        +create_source(type: "three_d_secure")
        +callback_url: string
        +redirect_url: string
    }
    
    class StripePaymentIntentsGateway {
        +request_three_d_secure()
        +add_external_three_d_secure_auth_data()
        +confirmation_method: "manual"
    }
    
    Gateway <|-- AdyenGateway
    Gateway <|-- StripeGateway
    Gateway <|-- StripePaymentIntentsGateway
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:44-79](), [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:55]()

### Standalone Authentication Data Submission

For transactions where 3DS authentication has been completed externally, Active Merchant accepts pre-authenticated data:

| 3DS Version | Required Fields | Optional Fields |
|-------------|----------------|-----------------|
| 3DS 1.0 | `eci`, `cavv`, `xid` | `cavv_algorithm`, `enrolled`, `authentication_response_status` |
| 3DS 2.0 | `version`, `eci`, `cavv`, `ds_transaction_id` | `acs_transaction_id`, `directory_response_status`, `authentication_response_status` |

## 3DS Data Field Implementation

### 3DS 1.0 Field Mapping

```mermaid
graph LR
    ThreeDSOptions["three_d_secure options"] --> ECI["eci"]
    ThreeDSOptions --> CAVV["cavv"]
    ThreeDSOptions --> XID["xid"]
    ThreeDSOptions --> CAVVAlg["cavv_algorithm"]
    ThreeDSOptions --> Enrolled["enrolled"]
    ThreeDSOptions --> AuthResponse["authentication_response_status"]
    
    ECI --> MpiData["mpiData.eci"]
    CAVV --> MpiData2["mpiData.cavv"]
    XID --> MpiData3["mpiData.xid"]
    CAVVAlg --> MpiData4["mpiData.cavvAlgorithm"]
    Enrolled --> MpiData5["mpiData.directoryResponse"]
    AuthResponse --> MpiData6["mpiData.authenticationResponse"]
```

Sources: [test/unit/gateways/adyen_test.rb:243-270](), [test/remote/gateways/remote_adyen_test.rb:371-398]()

### 3DS 2.0 Field Mapping

```mermaid
graph LR
    ThreeDSOptions["three_d_secure options"] --> Version["version"]
    ThreeDSOptions --> ECI["eci"]
    ThreeDSOptions --> CAVV["cavv"]
    ThreeDSOptions --> DSTransID["ds_transaction_id"]
    ThreeDSOptions --> ACSTransID["acs_transaction_id"]
    ThreeDSOptions --> DirResponse["directory_response_status"]
    ThreeDSOptions --> AuthResponse["authentication_response_status"]
    
    Version --> MpiData["mpiData.threeDSVersion"]
    ECI --> MpiData2["mpiData.eci"]
    CAVV --> MpiData3["mpiData.cavv"]
    DSTransID --> MpiData4["mpiData.dsTransID"]
    ACSTransID --> MpiData5["mpiData.acsTransID"]
    DirResponse --> MpiData6["mpiData.directoryResponse"]
    AuthResponse --> MpiData7["mpiData.authenticationResponse"]
```

Sources: [test/unit/gateways/adyen_test.rb:272-299](), [test/remote/gateways/remote_adyen_test.rb:400-427]()

## Gateway-Specific 3DS Implementation

### Adyen Gateway 3DS Implementation

The Adyen gateway provides the most comprehensive 3DS implementation with support for both authentication flows and exemption requests:

```ruby
# 3DS 2.0 Browser-based flow
options = {
  three_ds_2: {
    channel: 'browser',
    notification_url: 'https://example.com/notification',
    browser_info: {
      accept_header: 'text/html',
      depth: 24,
      java: false,
      language: 'en-US',
      height: 1080,
      width: 1920,
      timezone: '-300',
      user_agent: 'Mozilla/5.0...'
    }
  },
  execute_threed: true,
  sca_exemption: 'lowValue'
}
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:727-794](), [test/remote/gateways/remote_adyen_test.rb:164-186]()

### Stripe Gateway 3DS Implementation

Stripe implements 3DS through source creation and redirect flows:

```mermaid
sequenceDiagram
    participant M as "Merchant"
    participant S as "Stripe Gateway"
    participant I as "Issuer"
    
    M->>S: create_source(type: "three_d_secure")
    S->>M: source with redirect_url
    M->>I: redirect customer
    I->>M: authentication result
    M->>S: complete payment with source
    S->>M: final transaction result
```

Sources: [lib/active_merchant/billing/gateways/stripe.rb:300-305](), [test/remote/gateways/remote_stripe_3ds_test.rb:7-200]()

### Stripe Payment Intents 3DS Implementation

The newer Payment Intents API handles 3DS through confirmation flows:

| Method | Purpose | 3DS Handling |
|--------|---------|--------------|
| `create_intent` | Initial setup | Sets up authentication requirements |
| `confirm_intent` | Trigger auth | Initiates 3DS flow if required |
| `request_three_d_secure` | Force 3DS | Explicitly requests authentication |

Sources: [lib/active_merchant/billing/gateways/stripe_payment_intents.rb:55](), [test/remote/gateways/remote_stripe_payment_intents_test.rb:8-50]()

## 3DS Authentication Flow States

```mermaid
stateDiagram-v2
    [*] --> InitiatePayment
    InitiatePayment --> CheckAuth: "Analyze card/amount"
    
    CheckAuth --> DirectAuth: "No 3DS required"
    CheckAuth --> RequireAuth: "3DS required"
    CheckAuth --> ExemptionGranted: "Exemption approved"
    
    RequireAuth --> RedirectShopper: "3DS 1.0"
    RequireAuth --> IdentifyShopper: "3DS 2.0"
    
    RedirectShopper --> Authentication: "ACS page"
    IdentifyShopper --> Fingerprinting: "Device data"
    Fingerprinting --> Challenge: "Challenge required"
    Fingerprinting --> Frictionless: "Low risk"
    
    Challenge --> Authentication
    Authentication --> Authenticated: "Success"
    Authentication --> Failed: "Failure"
    
    Authenticated --> FinalAuth
    Frictionless --> FinalAuth
    DirectAuth --> FinalAuth
    ExemptionGranted --> FinalAuth
    Failed --> Declined
    
    FinalAuth --> [*]
    Declined --> [*]
```

Sources: [lib/active_merchant/billing/gateways/adyen.rb:727-794](), [test/remote/gateways/remote_adyen_test.rb:281-317]()

## Security and Data Scrubbing

Active Merchant automatically scrubs sensitive 3DS authentication data from transaction logs:

```mermaid
graph TD
    TransactionLog["Transaction Log"] --> Scrubber["scrub() method"]
    
    Scrubber --> CryptogramScrub["cryptogram data"]
    Scrubber --> CAVVScrub["cavv values"]
    Scrubber --> AuthDataScrub["authentication data"]
    
    CryptogramScrub --> FilteredLog["[FILTERED]"]
    CAVVScrub --> FilteredLog
    AuthDataScrub --> FilteredLog
    
    FilteredLog --> SafeOutput["Safe Log Output"]
```

The scrubbing patterns include:
- `three_d_secure[cryptogram]` → `[FILTERED]`
- `cavv` values → `[FILTERED]`
- EMV authentication data → `[FILTERED]`

Sources: [lib/active_merchant/billing/gateways/stripe.rb:255-256](), [lib/active_merchant/billing/gateways/adyen.rb:201]()

## Testing 3DS Implementation

### Test Card Numbers for 3DS

| Gateway | Card Number | 3DS Behavior |
|---------|-------------|--------------|
| Adyen | `4917610000000000` | Enrolled for 3DS |
| Adyen | `4212345678901237` | 3DS enrolled |
| Stripe | `4000000000003063` | 3DS 1.0 authentication |
| Stripe | `4000000000003220` | 3DS 2.0 authentication |

### Integration Testing Pattern

```mermaid
flowchart LR
    UnitTests["Unit Tests"] --> MockResponses["Mock 3DS Responses"]
    UnitTests --> DataValidation["Field Validation"]
    
    RemoteTests["Remote Tests"] --> LiveAuth["Live Authentication"]
    RemoteTests --> FlowTesting["End-to-end Flows"]
    
    MockResponses --> TestResults["Test Results"]
    DataValidation --> TestResults
    LiveAuth --> TestResults
    FlowTesting --> TestResults
```

Sources: [test/unit/gateways/adyen_test.rb:182-299](), [test/remote/gateways/remote_adyen_test.rb:234-427](), [test/remote/gateways/remote_stripe_3ds_test.rb:1-200]()

---

# Page: Stored Credentials & Recurring Payments

# Stored Credentials & Recurring Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/elavon.rb](lib/active_merchant/billing/gateways/elavon.rb)
- [lib/active_merchant/billing/gateways/paypal.rb](lib/active_merchant/billing/gateways/paypal.rb)
- [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb](lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb)
- [lib/active_merchant/billing/gateways/paypal/paypal_express_response.rb](lib/active_merchant/billing/gateways/paypal/paypal_express_response.rb)
- [lib/active_merchant/billing/gateways/paypal_express.rb](lib/active_merchant/billing/gateways/paypal_express.rb)
- [lib/active_merchant/billing/gateways/viaklix.rb](lib/active_merchant/billing/gateways/viaklix.rb)
- [lib/active_merchant/billing/network_tokenization_credit_card.rb](lib/active_merchant/billing/network_tokenization_credit_card.rb)
- [test/remote/gateways/remote_elavon_test.rb](test/remote/gateways/remote_elavon_test.rb)
- [test/remote/gateways/remote_payflow_express_test.rb](test/remote/gateways/remote_payflow_express_test.rb)
- [test/remote/gateways/remote_paypal_express_test.rb](test/remote/gateways/remote_paypal_express_test.rb)
- [test/remote/gateways/remote_paypal_test.rb](test/remote/gateways/remote_paypal_test.rb)
- [test/remote/gateways/remote_viaklix_test.rb](test/remote/gateways/remote_viaklix_test.rb)
- [test/unit/gateways/elavon_test.rb](test/unit/gateways/elavon_test.rb)
- [test/unit/gateways/paypal/paypal_common_api_test.rb](test/unit/gateways/paypal/paypal_common_api_test.rb)
- [test/unit/gateways/paypal_express_test.rb](test/unit/gateways/paypal_express_test.rb)
- [test/unit/gateways/paypal_test.rb](test/unit/gateways/paypal_test.rb)
- [test/unit/gateways/viaklix_test.rb](test/unit/gateways/viaklix_test.rb)
- [test/unit/network_tokenization_credit_card_test.rb](test/unit/network_tokenization_credit_card_test.rb)

</details>



This document covers Active Merchant's implementation of stored credential frameworks and recurring payment processing. Stored credentials refer to payment information stored by merchants for future transactions, while recurring payments involve automated, scheduled transactions. These features enable merchants to process card-on-file transactions in compliance with card network regulations.

For information about payment tokenization and mobile wallet processing, see [Network Tokenization & Mobile Wallets](#6.1). For basic payment processing concepts, see [Credit Cards & Payment Methods](#3.2).

## Stored Credentials Framework

The stored credentials framework is a card network specification that defines how merchants should handle card-on-file transactions. This framework requires merchants to indicate the context and authorization for each transaction using stored payment credentials.

```mermaid
graph TD
    subgraph "Stored Credential Transaction Types"
        Initial["Initial Transaction"]
        Recurring["Recurring Payment"]
        Installment["Installment Payment"] 
        Unscheduled["Unscheduled Payment"]
    end
    
    subgraph "Transaction Context"
        CIT["Customer Initiated Transaction"]
        MIT["Merchant Initiated Transaction"]
    end
    
    subgraph "Required Data Elements"
        NetworkTxnId["Network Transaction ID"]
        ReasonType["Reason Type"]
        Initiator["Transaction Initiator"]
        ApprovalCode["Approval Code"]
    end
    
    Initial --> CIT
    Recurring --> MIT
    Installment --> MIT
    Unscheduled --> MIT
    
    CIT --> NetworkTxnId
    MIT --> NetworkTxnId
    MIT --> ReasonType
    MIT --> Initiator
    MIT --> ApprovalCode
```

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:367-387](), [test/remote/gateways/remote_elavon_test.rb:210-267]()

### Transaction Flow and Data Requirements

The stored credentials framework requires specific data elements to be passed with each transaction to maintain compliance and optimize authorization rates.

```mermaid
graph TD
    subgraph "Initial CIT Flow"
        Customer1["Customer provides card"] --> InitAuth["Initial authorization"]
        InitAuth --> StoreNTID["Store network_transaction_id"]
        StoreNTID --> StoreApproval["Store approval_code"]
    end
    
    subgraph "Subsequent MIT Flow"
        MITTrigger["MIT trigger event"] --> LoadData["Load stored credentials"]
        LoadData --> BuildRequest["Build request with stored_credential options"]
        BuildRequest --> ProcessMIT["Process MIT transaction"]
    end
    
    subgraph "Elavon Implementation"
        AddStoredCred["add_stored_credential()"]
        RecurringFlag["ssl_recurring_flag"]
        OARData["ssl_oar_data"]
        PS2000Data["ssl_ps2000_data"]
        MerchantInit["ssl_merchant_initiated_unscheduled"]
    end
    
    BuildRequest --> AddStoredCred
    AddStoredCred --> RecurringFlag
    AddStoredCred --> OARData
    AddStoredCred --> PS2000Data
    AddStoredCred --> MerchantInit
```

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:309-319](), [lib/active_merchant/billing/gateways/elavon.rb:367-387]()

## Gateway Implementation: Elavon

The Elavon gateway provides the most comprehensive stored credentials implementation in Active Merchant, supporting all major stored credential transaction types and data elements.

### Core Stored Credential Methods

| Method | Purpose | Required Parameters |
|--------|---------|-------------------|
| `add_stored_credential()` | Adds stored credential data to requests | `stored_credential` hash |
| `recurring_flag()` | Sets transaction type flag | `reason_type` |
| `merchant_initiated_unscheduled()` | Determines unscheduled flag | `initiator`, `reason_type` |
| `add_installment_fields()` | Adds installment-specific data | `payment_number`, `installments` |

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:367-405]()

### Network Transaction ID Handling

Elavon handles network transaction IDs using two separate data elements that may be combined or used individually:

```mermaid
graph LR
    subgraph "Network Transaction ID Format"
        Combined["oar_data|ps2000_data"]
        OAROnly["oar_data (>22 chars)"]
        PS2000Only["ps2000_data (<=22 chars)"]
    end
    
    subgraph "Elavon Fields"
        OARField["ssl_oar_data"]
        PS2000Field["ssl_ps2000_data"]
    end
    
    Combined --> OARField
    Combined --> PS2000Field
    OAROnly --> OARField
    PS2000Only --> PS2000Field
    
    subgraph "Processing Logic"
        SplitCheck["Contains '|'?"]
        LengthCheck["Length > 22?"]
    end
    
    SplitCheck -->|Yes| Combined
    SplitCheck -->|No| LengthCheck
    LengthCheck -->|Yes| OAROnly
    LengthCheck -->|No| PS2000Only
```

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:377-385](), [test/unit/gateways/elavon_test.rb:386-408]()

### Transaction Type Examples

#### Initial Recurring Transaction
```ruby
stored_credential: {
  initial_transaction: true,
  reason_type: 'recurring',
  initiator: 'cardholder',
  network_transaction_id: nil
}
```

#### Subsequent Recurring Transaction
```ruby
stored_credential: {
  reason_type: 'recurring',
  initiator: 'merchant',
  network_transaction_id: 'oar_data|ps2000_data'
}
```

#### Installment Transaction
```ruby
stored_credential: {
  reason_type: 'installment',
  initiator: 'merchant',
  network_transaction_id: 'network_txn_id'
},
installments: '4',
payment_number: '2'
```

**Sources:** [test/remote/gateways/remote_elavon_test.rb:210-326](), [test/unit/gateways/elavon_test.rb:410-477]()

## PayPal Recurring Payments

PayPal implements recurring payments through billing agreements and reference transactions, which operate differently from the stored credentials framework.

```mermaid
graph TD
    subgraph "PayPal Recurring Flow"
        ExpressSetup["Express Checkout Setup"]
        BillingAgreement["Create Billing Agreement"]
        RefTransaction["Reference Transaction"]
    end
    
    subgraph "PayPal Classes"
        PaypalExpress["PaypalExpressGateway"]
        PaypalCommon["PaypalCommonAPI"]
        PaypalRecurring["PaypalRecurringApi"]
    end
    
    subgraph "Key Methods"
        Store["store(token)"]
        RefTxn["reference_transaction(money, options)"]
        Unstore["unstore(billing_agreement_id)"]
        AgreementDetails["agreement_details(reference_id)"]
    end
    
    ExpressSetup --> BillingAgreement
    BillingAgreement --> RefTransaction
    
    PaypalExpress --> Store
    PaypalCommon --> RefTxn
    Store --> Unstore
    Store --> AgreementDetails
```

**Sources:** [lib/active_merchant/billing/gateways/paypal_express.rb:63-85](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:183-189]()

### Billing Agreement Lifecycle

PayPal's recurring payment system uses billing agreements to authorize future payments:

| Method | Purpose | Returns |
|--------|---------|---------|
| `store(token)` | Creates billing agreement from Express Checkout token | Billing agreement ID |
| `unstore(agreement_id)` | Cancels existing billing agreement | Success/failure status |
| `agreement_details(reference_id)` | Retrieves billing agreement details | Agreement status and info |
| `reference_transaction(money, options)` | Processes payment using agreement | Transaction result |

**Sources:** [lib/active_merchant/billing/gateways/paypal_express.rb:63-85](), [test/unit/gateways/paypal_express_test.rb:533-583]()

### Reference Transaction Implementation

```mermaid
graph LR
    subgraph "Reference Transaction Flow"
        RefID["reference_id"]
        PaymentAction["payment_action"]
        PaymentDetails["payment_details"]
        IPAddress["ip_address"]
    end
    
    subgraph "Request Building"
        BuildRef["build_reference_transaction_request()"]
        DoRefTxn["DoReferenceTransaction"]
    end
    
    subgraph "API Structure"
        ReqDetails["DoReferenceTransactionRequestDetails"]
        PayDetails["PaymentDetails"]
    end
    
    RefID --> BuildRef
    PaymentAction --> BuildRef
    BuildRef --> DoRefTxn
    DoRefTxn --> ReqDetails
    ReqDetails --> PayDetails
```

**Sources:** [lib/active_merchant/billing/gateways/paypal_express.rb:239-261](), [lib/active_merchant/billing/gateways/paypal/paypal_common_api.rb:418-430]()

## Network Tokenization Integration

Network tokenization provides an additional layer of security for stored credentials by replacing sensitive card data with network tokens.

```mermaid
graph TD
    subgraph "Tokenization Sources"
        ApplePay["Apple Pay"]
        GooglePay["Google Pay"]
        NetworkToken["Network Token"]
    end
    
    subgraph "NetworkTokenizationCreditCard"
        PaymentCrypto["payment_cryptogram"]
        ECI["eci"]
        PaymentData["payment_data"]
        Source["source"]
    end
    
    subgraph "Gateway Processing"
        AddPayment["add_payment()"]
        AddNetworkToken["add_network_token()"]
        ProcessEncrypted["Process encrypted payment data"]
    end
    
    ApplePay --> PaymentData
    GooglePay --> PaymentData
    NetworkToken --> PaymentCrypto
    
    PaymentData --> AddPayment
    AddPayment --> AddNetworkToken
    AddNetworkToken --> ProcessEncrypted
```

**Sources:** [lib/active_merchant/billing/network_tokenization_credit_card.rb:1-51](), [lib/active_merchant/billing/gateways/elavon.rb:220-228]()

### Mobile Wallet Processing

The Elavon gateway demonstrates how network tokenized payments integrate with stored credentials:

```ruby
# Apple Pay processing
xml.ssl_applepay_web url_encode(payment)

# Google Pay processing  
xml.ssl_google_pay url_encode(payment)
```

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:220-228](), [test/unit/gateways/elavon_test.rb:162-176]()

## Implementation Best Practices

### Stored Credential Data Management

When implementing stored credentials, merchants should:

1. **Store Network Transaction IDs** from initial transactions for future use
2. **Set Appropriate Reason Types** (recurring, installment, unscheduled) 
3. **Handle Approval Codes** for subsequent merchant-initiated transactions
4. **Implement Proper Entry Modes** for different transaction contexts

### Transaction Context Mapping

| Transaction Type | Initiator | Reason Type | Additional Data Required |
|------------------|-----------|-------------|-------------------------|
| Initial CIT | `cardholder` | Various | CVV, billing address |
| Recurring MIT | `merchant` | `recurring` | Network transaction ID, approval code |
| Installment MIT | `merchant` | `installment` | Payment number, total installments |
| Unscheduled MIT | `merchant` | `unscheduled` | Network transaction ID, entry mode |

**Sources:** [test/remote/gateways/remote_elavon_test.rb:210-326](), [lib/active_merchant/billing/gateways/elavon.rb:389-411]()

### Error Handling and Compliance

Proper stored credential implementation requires handling various compliance scenarios:

```mermaid
graph TD
    subgraph "Compliance Considerations"
        DataRetention["Data Retention Policies"]
        NetworkRules["Card Network Rules"]
        RegionalRegs["Regional Regulations"]
    end
    
    subgraph "Technical Implementation"
        TokenSecurity["Token Security"]
        TransactionContext["Transaction Context"]
        ErrorHandling["Error Handling"]
    end
    
    subgraph "Monitoring"
        AuthRates["Authorization Rates"]
        DeclineReasons["Decline Reason Analysis"]
        NetworkFeedback["Network Feedback"]
    end
    
    DataRetention --> TokenSecurity
    NetworkRules --> TransactionContext
    TransactionContext --> AuthRates
    AuthRates --> NetworkFeedback
```

**Sources:** [lib/active_merchant/billing/gateways/elavon.rb:367-405](), [test/unit/gateways/elavon_test.rb:410-524]()

---

# Page: Level 2/3 Processing & Enterprise Features

# Level 2/3 Processing & Enterprise Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/active_merchant/billing/gateways/cyber_source.rb](lib/active_merchant/billing/gateways/cyber_source.rb)
- [lib/active_merchant/billing/gateways/cyber_source/cyber_source_common.rb](lib/active_merchant/billing/gateways/cyber_source/cyber_source_common.rb)
- [lib/active_merchant/billing/gateways/cyber_source_rest.rb](lib/active_merchant/billing/gateways/cyber_source_rest.rb)
- [lib/active_merchant/billing/gateways/d_local.rb](lib/active_merchant/billing/gateways/d_local.rb)
- [lib/active_merchant/billing/gateways/mercado_pago.rb](lib/active_merchant/billing/gateways/mercado_pago.rb)
- [lib/active_merchant/billing/gateways/orbital.rb](lib/active_merchant/billing/gateways/orbital.rb)
- [lib/active_merchant/billing/gateways/orbital/orbital_codes.rb](lib/active_merchant/billing/gateways/orbital/orbital_codes.rb)
- [test/remote/gateways/remote_cyber_source_rest_test.rb](test/remote/gateways/remote_cyber_source_rest_test.rb)
- [test/remote/gateways/remote_cyber_source_test.rb](test/remote/gateways/remote_cyber_source_test.rb)
- [test/remote/gateways/remote_d_local_test.rb](test/remote/gateways/remote_d_local_test.rb)
- [test/remote/gateways/remote_mercado_pago_test.rb](test/remote/gateways/remote_mercado_pago_test.rb)
- [test/remote/gateways/remote_orbital_test.rb](test/remote/gateways/remote_orbital_test.rb)
- [test/schema/cyber_source/CyberSourceTransaction_1.198.xsd](test/schema/cyber_source/CyberSourceTransaction_1.198.xsd)
- [test/unit/gateways/cyber_source_rest_test.rb](test/unit/gateways/cyber_source_rest_test.rb)
- [test/unit/gateways/cyber_source_test.rb](test/unit/gateways/cyber_source_test.rb)
- [test/unit/gateways/d_local_test.rb](test/unit/gateways/d_local_test.rb)
- [test/unit/gateways/gateway_test.rb](test/unit/gateways/gateway_test.rb)
- [test/unit/gateways/mercado_pago_test.rb](test/unit/gateways/mercado_pago_test.rb)
- [test/unit/gateways/orbital_test.rb](test/unit/gateways/orbital_test.rb)

</details>



This document covers Level 2 and Level 3 processing capabilities within Active Merchant, focusing on B2B transaction features, tax calculation, line item processing, and enterprise-level transaction data handling. These features are primarily used for commercial card transactions and business-to-business payments that require detailed transaction information for enhanced interchange rates and regulatory compliance.

For basic payment processing features, see [Core Architecture](#3). For gateway-specific implementations, see [Major Payment Gateways](#4) and [Regional & Specialty Gateways](#5).

## Overview of Level 2/3 Processing

Level 2 and Level 3 processing refer to enhanced data formats that provide detailed transaction information beyond basic credit card payments. These features enable:

- **Level 2**: Tax information, customer codes, and purchase order numbers
- **Level 3**: Detailed line-item data including product descriptions, quantities, and individual tax amounts
- **Commercial Card Processing**: Support for corporate and purchasing card programs
- **Enhanced Interchange Rates**: Lower processing fees for qualifying B2B transactions
- **Tax Calculation**: Automated tax computation based on merchant location and line items

## Gateway Support Matrix

```mermaid
graph TB
    subgraph "Primary Level 2/3 Gateways"
        CyberSource["CyberSource Gateway"]
        Orbital["Orbital Gateway"]
        AuthorizeNet["Authorize.Net"]
        CyberSourceRest["CyberSource REST"]
    end
    
    subgraph "Level 2/3 Features"
        TaxCalc["Tax Calculation"]
        LineItems["Line Item Processing"]
        PurchaseOrder["Purchase Order Data"]
        VATProcessing["VAT Processing"]
        CommercialCards["Commercial Card Support"]
        B2BData["B2B Transaction Data"]
    end
    
    subgraph "Enterprise Features"
        MerchantDesc["Merchant Descriptors"]
        TaxMgmt["Tax Management"]
        Reconciliation["Enhanced Reconciliation"]
        Reporting["Enterprise Reporting"]
    end
    
    CyberSource --> TaxCalc
    CyberSource --> LineItems
    CyberSource --> VATProcessing
    CyberSource --> MerchantDesc
    CyberSource --> TaxMgmt
    
    Orbital --> LineItems
    Orbital --> PurchaseOrder
    Orbital --> VATProcessing
    Orbital --> CommercialCards
    Orbital --> B2BData
    
    AuthorizeNet --> LineItems
    AuthorizeNet --> PurchaseOrder
    
    CyberSourceRest --> LineItems
    CyberSourceRest --> TaxCalc
```

**Sources:** [lib/active_merchant/billing/gateways/cyber_source.rb:309-313](), [lib/active_merchant/billing/gateways/orbital.rb:395-488](), [lib/active_merchant/billing/gateways/cyber_source_rest.rb:110-125]()

## CyberSource Level 2/3 Implementation

### Tax Calculation Service

CyberSource provides comprehensive tax calculation capabilities through its dedicated service:

```mermaid
flowchart TD
    TaxRequest["Tax Calculation Request"]
    LineItemData["Line Item Data"]
    MerchantInfo["Merchant Location"]
    TaxService["CyberSource Tax Service"]
    TaxResponse["Tax Response"]
    
    TaxRequest --> TaxService
    LineItemData --> TaxService
    MerchantInfo --> TaxService
    TaxService --> TaxResponse
    
    subgraph "Required Data"
        ProductCode["Product Code"]
        Quantity["Quantity"]
        UnitPrice["Unit Price"]
        SKU["Product SKU"]
        Description["Product Description"]
    end
    
    LineItemData --> ProductCode
    LineItemData --> Quantity
    LineItemData --> UnitPrice
    LineItemData --> SKU
    LineItemData --> Description
```

The `calculate_tax` method in CyberSource handles tax computation:

- **Method**: `CyberSourceGateway#calculate_tax(creditcard, options)`
- **Requirements**: Line items with product codes, quantities, and declared values
- **Response**: Calculated tax amounts per line item and total tax
- **Nexus Support**: Multi-state tax calculation based on merchant presence

**Sources:** [lib/active_merchant/billing/gateways/cyber_source.rb:309-313](), [lib/active_merchant/billing/gateways/cyber_source.rb:618-632]()

### Line Item Processing

```mermaid
graph LR
    subgraph "Line Item Structure"
        LineItem["Line Item"]
        DeclaredValue["declared_value"]
        Quantity["quantity"] 
        ProductCode["code"]
        Description["description"]
        SKU["sku"]
        TaxAmount["tax_amount"]
        NationalTax["national_tax"]
    end
    
    LineItem --> DeclaredValue
    LineItem --> Quantity
    LineItem --> ProductCode
    LineItem --> Description
    LineItem --> SKU
    LineItem --> TaxAmount
    LineItem --> NationalTax
    
    subgraph "Processing Methods"
        AddLineItems["add_line_item_data"]
        TaxCalcRequest["build_tax_calculation_request"]
        PurchaseRequest["build_purchase_request"]
    end
    
    LineItem --> AddLineItems
    AddLineItems --> TaxCalcRequest
    AddLineItems --> PurchaseRequest
```

**Sources:** [lib/active_merchant/billing/gateways/cyber_source.rb:618-632](), [test/unit/gateways/cyber_source_test.rb:34-47]()

### Enterprise Features

CyberSource supports additional enterprise-level features:

- **Merchant Descriptors**: Custom merchant information display
- **Tax Management Indicators**: Control tax processing behavior  
- **VAT Processing**: European VAT calculation and reporting
- **Reconciliation IDs**: Enhanced transaction tracking
- **MDD Fields**: Merchant-defined data for custom processing

**Sources:** [lib/active_merchant/billing/gateways/cyber_source.rb:641-666](), [lib/active_merchant/billing/gateways/cyber_source.rb:698-702]()

## Orbital Gateway Level 2/3 Implementation

### Level 2 Data Structure

```mermaid
graph TB
    subgraph "Level 2 Data"
        TaxIndicator["Tax Indicator"]
        TaxAmount["Tax Amount"]
        PurchaseOrder["Purchase Order Number"]
        AdviceAddendum["Advice Addendum Fields"]
        CustomerData["Customer Information"]
        TaxRegistration["Tax Registration Numbers"]
    end
    
    subgraph "Processing Methods"
        AddLevel2Tax["add_level2_tax"]
        AddLevel2Advice["add_level2_advice_addendum"]
        AddLevel2Purchase["add_level2_purchase"]
        AddLevel2Card["add_level2_card_and_more_tax"]
    end
    
    TaxIndicator --> AddLevel2Tax
    TaxAmount --> AddLevel2Tax
    PurchaseOrder --> AddLevel2Purchase
    AdviceAddendum --> AddLevel2Advice
    CustomerData --> AddLevel2Purchase
    TaxRegistration --> AddLevel2Card
    
    subgraph "Tax Indicators"
        TaxNotProvided["0 - Tax Not Provided"]
        TaxIncluded["1 - Tax Included"]
        NonTaxable["2 - Non-Taxable Transaction"]
    end
    
    TaxIndicator --> TaxNotProvided
    TaxIndicator --> TaxIncluded
    TaxIndicator --> NonTaxable
```

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:395-400](), [lib/active_merchant/billing/gateways/orbital.rb:420-430](), [lib/active_merchant/billing/gateways/orbital.rb:461-473]()

### Level 3 Data Structure

Level 3 processing in Orbital provides detailed line-item information:

```mermaid
flowchart TD
    subgraph "Level 3 Components"
        FreightAmount["Freight Amount"]
        DutyAmount["Duty Amount"] 
        DestCountry["Destination Country"]
        ShipFromZip["Ship From ZIP"]
        DiscountAmount["Discount Amount"]
        VATData["VAT Processing"]
    end
    
    subgraph "VAT Fields"
        VATTaxAmount["VAT Tax Amount"]
        VATRate["VAT Rate"]
        AlternativeTax["Alternative Tax"]
        TaxTreatment["Tax Treatment"]
        UniqueVATRef["Unique VAT Invoice Reference"]
    end
    
    subgraph "Line Item Details"
        ProductCode["Product Code"]
        UnitCost["Unit Cost"]
        LineTotal["Line Total"]
        TaxRate["Tax Rate"]
        DiscountIndicator["Discount Indicator"]
    end
    
    VATData --> VATTaxAmount
    VATData --> VATRate
    VATData --> AlternativeTax
    VATData --> TaxTreatment
    VATData --> UniqueVATRef
```

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:432-440](), [lib/active_merchant/billing/gateways/orbital.rb:481-488](), [lib/active_merchant/billing/gateways/orbital.rb:442-459]()

### Line Item Processing

```mermaid
sequenceDiagram
    participant Client
    participant Gateway as "Orbital Gateway"
    participant LineItemProcessor as "add_line_items"
    participant XMLBuilder as "XML Builder"
    
    Client->>Gateway: Purchase with line_items option
    Gateway->>LineItemProcessor: Process line items array
    LineItemProcessor->>XMLBuilder: Build PC3LineItemArray
    
    loop For each line item
        LineItemProcessor->>XMLBuilder: Add PC3LineItem
        XMLBuilder->>XMLBuilder: Add PC3DtlIndex
        XMLBuilder->>XMLBuilder: Add product details
        XMLBuilder->>XMLBuilder: Add tax information
    end
    
    XMLBuilder->>Gateway: Complete XML structure
    Gateway->>Client: Submit transaction
```

**Sources:** [lib/active_merchant/billing/gateways/orbital.rb:442-459](), [test/unit/gateways/orbital_test.rb:313-332]()

## Implementation Patterns

### Common Level 2/3 Data Structure

Most gateways supporting Level 2/3 processing follow similar data patterns:

| Field Category | CyberSource | Orbital | Purpose |
|---|---|---|---|
| **Tax Information** | `tax_amount`, `national_tax` | `tax_indicator`, `tax` | Tax calculation and reporting |
| **Purchase Orders** | `user_po`, `invoice_number` | `purchase_order` | B2B transaction tracking |
| **Line Items** | `line_items` array | `line_items` array | Detailed product information |
| **VAT Processing** | `vat_tax_rate`, `vat_reg_number` | `vat_tax`, `vat_rate` | European tax compliance |
| **Merchant Data** | `merchant_descriptor` | `soft_descriptors` | Transaction display information |

**Sources:** [test/unit/gateways/cyber_source_test.rb:34-47](), [test/unit/gateways/orbital_test.rb:21-89]()

### Error Handling and Validation

Level 2/3 processing requires careful validation of business data:

```mermaid
flowchart TD
    ValidationStart["Validation Start"]
    CheckLineItems["Check Line Items Present"]
    ValidateRequired["Validate Required Fields"]
    ValidateTax["Validate Tax Data"]
    ValidateAmounts["Validate Amount Consistency"]
    ProcessTransaction["Process Transaction"]
    ValidationError["Return Validation Error"]
    
    ValidationStart --> CheckLineItems
    CheckLineItems -->|Missing| ValidationError
    CheckLineItems -->|Present| ValidateRequired
    ValidateRequired -->|Invalid| ValidationError
    ValidateRequired -->|Valid| ValidateTax
    ValidateTax -->|Invalid| ValidationError
    ValidateTax -->|Valid| ValidateAmounts
    ValidateAmounts -->|Invalid| ValidationError
    ValidateAmounts -->|Valid| ProcessTransaction
```

**Sources:** [lib/active_merchant/billing/gateways/cyber_source.rb:309-313](), [lib/active_merchant/billing/gateways/orbital.rb:395-400]()

## Tax Management and Compliance

### Multi-Jurisdiction Tax Handling

CyberSource provides sophisticated tax management through several mechanisms:

- **Nexus Configuration**: Define merchant tax presence by state/region
- **Tax Management Indicators**: Control automatic tax calculation behavior
- **Product Codes**: Categorize products for proper tax treatment
- **Override Capabilities**: Manual tax amount specification when needed

```mermaid
graph TB
    subgraph "Tax Configuration"
        Nexus["Nexus Settings"]
        TaxIndicator["Tax Management Indicator"]
        ProductCodes["Product Codes"]
        VATRegistration["VAT Registration Numbers"]
    end
    
    subgraph "Tax Calculation"
        AutoCalc["Automatic Calculation"]
        ManualOverride["Manual Override"]
        ExemptionHandling["Tax Exemption Handling"]
    end
    
    subgraph "Compliance Features"
        TaxReporting["Tax Reporting"]
        AuditTrail["Audit Trail"]
        RateUpdates["Automatic Rate Updates"]
    end
    
    Nexus --> AutoCalc
    TaxIndicator --> AutoCalc
    ProductCodes --> AutoCalc
    VATRegistration --> TaxReporting
    
    AutoCalc --> TaxReporting
    ManualOverride --> AuditTrail
    ExemptionHandling --> AuditTrail
```

**Sources:** [lib/active_merchant/billing/gateways/cyber_source.rb:698-702](), [lib/active_merchant/billing/gateways/cyber_source.rb:177-181]()

## Best Practices and Usage Examples

### Implementing Level 2 Processing

For basic Level 2 processing with tax information:

1. **CyberSource Approach**: Use `tax_management_indicator` and provide purchase order data
2. **Orbital Approach**: Set `level_2_data` hash with tax indicators and purchase order numbers
3. **Common Fields**: Always include customer reference data and tax amounts

### Implementing Level 3 Processing  

For full Level 3 compliance:

1. **Line Item Requirements**: Minimum of product code, quantity, unit price, and description
2. **Tax Calculation**: Use automatic calculation when available, manual override when needed
3. **VAT Compliance**: Include VAT registration numbers for European transactions
4. **Freight and Duty**: Separate freight and duty amounts from product costs

### Testing and Validation

Level 2/3 implementations should be tested with:

- **Valid commercial cards**: Test with actual purchasing/corporate card numbers
- **Complete data sets**: Ensure all required fields are populated
- **Tax calculation**: Verify tax amounts match expected calculations
- **Edge cases**: Test with tax-exempt transactions and international addresses

**Sources:** [test/remote/gateways/remote_cyber_source_test.rb:499-504](), [test/remote/gateways/remote_orbital_test.rb:178-190]()

---

# Page: Testing & Development

# Testing & Development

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



This document covers the testing infrastructure and development practices for Active Merchant. It provides guidance on running tests, setting up development environments, and contributing to the codebase. For information about contributing new gateways or bug fixes, see [Contributing Guidelines](#7.2).

## Testing Infrastructure Overview

Active Merchant employs a comprehensive testing strategy that supports over 100 payment gateways through both unit tests and remote integration tests. The testing infrastructure is designed to handle the complexity of testing against live payment APIs while maintaining reliability and security.

### Testing Architecture

```mermaid
graph TB
    subgraph "Test Configuration"
        Fixtures["test/fixtures.yml"]
        TestHelper["test_helper.rb"]
        Gemfile["Gemfile (test groups)"]
    end
    
    subgraph "Unit Testing"
        UnitTests["Gateway Unit Tests"]
        Mocks["HTTP Mocks/Stubs"]
        CoreTests["Core Component Tests"]
    end
    
    subgraph "Remote Testing"
        RemoteTests["Remote Integration Tests"]
        LiveAPIs["Live Gateway APIs"]
        TestCredentials["Test Account Credentials"]
    end
    
    subgraph "Development Tools"
        RuboCop["RuboCop (Code Quality)"]
        Mocha["Mocha (Mocking)"]
        TestUnit["Test::Unit Framework"]
        Pry["Pry (Debugging)"]
    end
    
    Fixtures --> UnitTests
    Fixtures --> RemoteTests
    TestHelper --> UnitTests
    TestHelper --> RemoteTests
    
    UnitTests --> Mocks
    RemoteTests --> LiveAPIs
    RemoteTests --> TestCredentials
    
    Gemfile --> RuboCop
    Gemfile --> Mocha
    Gemfile --> TestUnit
    Gemfile --> Pry
```

Sources: [test/fixtures.yml:1-1400](), [Gemfile:1-16](), [activemerchant.gemspec:31-36]()

## Test Configuration System

The testing system centers around a comprehensive configuration file that manages credentials and settings for all supported gateways.

### Fixtures Configuration

```mermaid
graph LR
    subgraph "Gateway Categories"
        PublicCreds["Public Test Credentials"]
        WorkingCreds["Working Test Accounts"]
        ContactRequired["Contact Required"]
        IPRestricted["IP Whitelist Only"]
    end
    
    subgraph "fixtures.yml Structure"
        GatewayName["gateway_name:"]
        Login["login: credential"]
        Password["password: credential"]
        Merchant["merchant_id: credential"]
        TestURL["test_url: endpoint"]
        Options["gateway_options: settings"]
    end
    
    PublicCreds --> GatewayName
    WorkingCreds --> GatewayName
    ContactRequired --> GatewayName
    IPRestricted --> GatewayName
    
    GatewayName --> Login
    GatewayName --> Password
    GatewayName --> Merchant
    GatewayName --> TestURL
    GatewayName --> Options
```

The `fixtures.yml` file contains three types of gateway configurations:

| Configuration Type | Description | Examples |
|-------------------|-------------|----------|
| **Public Credentials** | Gateways with publicly available test accounts | `authorize_net`, `blue_snap`, `payflow` |
| **Working Test Accounts** | Gateways with functional test credentials | `stripe`, `braintree_blue`, `cybersource_rest` |
| **Contact Required** | Gateways requiring manual setup | `credorax`, `cyber_source`, `commerce_hub` |

Sources: [test/fixtures.yml:1-50](), [test/fixtures.yml:33-36](), [test/fixtures.yml:97-100]()

## Unit Testing Framework

Active Merchant uses Ruby's `Test::Unit` framework with `Mocha` for mocking external HTTP requests during unit tests.

### Test Dependencies

```mermaid
graph TB
    subgraph "Core Test Framework"
        TestUnit["test-unit ~> 3"]
        Mocha["mocha ~> 1"]
        Rake["rake"]
    end
    
    subgraph "Development Tools"
        Pry["pry"]
        PryByebug["pry-byebug"]
        Thor["thor"]
    end
    
    subgraph "Gateway Specific"
        Braintree["braintree >= 4.26.0"]
        ConcurrentRuby["concurrent-ruby 1.3.4"]
        Jose["jose ~> 1.2.0"]
        JWE["jwe"]
        Mechanize["mechanize"]
        Timecop["timecop"]
    end
    
    TestUnit --> Mocha
    Mocha --> Rake
    
    Pry --> PryByebug
    
    Braintree --> ConcurrentRuby
    Jose --> JWE
    JWE --> Mechanize
    Mechanize --> Timecop
```

Gateway-specific dependencies are intentionally kept in the `Gemfile` rather than `activemerchant.gemspec` to avoid forcing these dependencies on all users.

Sources: [activemerchant.gemspec:31-36](), [Gemfile:7-15]()

## Remote Testing Infrastructure

Remote tests execute against live payment gateway APIs using real test credentials. This provides end-to-end validation but requires careful credential management.

### Remote Test Configuration

```mermaid
graph TB
    subgraph "Remote Test Setup"
        LocalFixtures["~/.active_merchant/fixtures.yml"]
        RepoFixtures["test/fixtures.yml"]
        TestGroups["Gemfile test groups"]
    end
    
    subgraph "Gateway Categories"
        Tier1["Tier 1: Major Gateways"]
        Tier2["Tier 2: Regional Gateways"]
        Tier3["Tier 3: Specialty Gateways"]
    end
    
    subgraph "Credential Types"
        Public["Public Test Accounts"]
        Private["Private Test Accounts"]
        Whitelisted["IP Whitelisted Accounts"]
    end
    
    LocalFixtures --> RepoFixtures
    RepoFixtures --> TestGroups
    
    TestGroups --> Tier1
    TestGroups --> Tier2
    TestGroups --> Tier3
    
    Tier1 --> Public
    Tier2 --> Private
    Tier3 --> Whitelisted
```

Remote tests can be run using the `:remote_test` group in the Gemfile configuration.

Sources: [test/fixtures.yml:1-10](), [Gemfile:7-8](), [test/fixtures.yml:252-256]()

## Code Quality and Standards

The project maintains code quality through automated tools and consistent standards.

### Development Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **RuboCop** | Code style and quality | `~> 1.26.0` |
| **Mocha** | Test mocking framework | `~> 1` |
| **Pry** | Interactive debugging | Development dependency |
| **Test::Unit** | Testing framework | `~> 3` |

### Ruby Version Requirements

Active Merchant requires Ruby 3.1+ for security and performance reasons, as documented in the gemspec:

```ruby
s.required_ruby_version = '>= 3.1'
```

Sources: [activemerchant.gemspec:16](), [Gemfile:5](), [activemerchant.gemspec:31-36]()

## Gateway Test Patterns

### Test Credential Management

```mermaid
flowchart TD
    subgraph "Credential Sources"
        HomeDir["~/.active_merchant/fixtures.yml"]
        RepoDefault["test/fixtures.yml"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Gateway Test Types"
        UnitTest["Unit Tests (Mocked)"]
        RemoteTest["Remote Tests (Live API)"]
        CertTest["Certification Tests"]
    end
    
    subgraph "Test Execution"
        LocalDev["Local Development"]
        CI["Continuous Integration"]
        GatewayCert["Gateway Certification"]
    end
    
    HomeDir --> UnitTest
    RepoDefault --> UnitTest
    EnvVars --> RemoteTest
    
    UnitTest --> LocalDev
    RemoteTest --> CI
    CertTest --> GatewayCert
```

### Example Gateway Configurations

Working credentials are provided for several major gateways:

- **Authorize.Net**: `login: 7Tt72zseSzH`, `password: 7gTh55rdy92ZkP4z`
- **Blue Snap**: `api_username: API_146117371665767340423`
- **CyberSource REST**: `merchant_id: testrest`
- **D Local**: `login: aeaf9bbfa1`, `trans_key: 9de3769b7e`

Sources: [test/fixtures.yml:33-36](), [test/fixtures.yml:97-100](), [test/fixtures.yml:286-289](), [test/fixtures.yml:291-295]()

## Development Workflow

### Version Management

Active Merchant follows semantic versioning with regular releases. The current version is managed in a dedicated file:

```ruby
module ActiveMerchant
  VERSION = '1.137.0'
end
```

### Release Process

Based on the CHANGELOG, releases follow this pattern:
- **Major versions**: Significant architectural changes
- **Minor versions**: New gateway support, feature additions
- **Patch versions**: Bug fixes, security updates

Recent development shows active maintenance with contributions from multiple developers working on gateway updates, bug fixes, and feature enhancements.

Sources: [lib/active_merchant/version.rb:1-4](), [CHANGELOG:1-50](), [CHANGELOG:178-211]()

## Testing Best Practices

1. **Use Working Credentials**: Always verify fixtures contain working test credentials
2. **Mock External Calls**: Unit tests should mock HTTP requests to external APIs
3. **Test Edge Cases**: Include tests for error conditions and boundary cases
4. **Validate Responses**: Ensure response objects contain expected fields
5. **Security Testing**: Verify sensitive data scrubbing works correctly

The testing infrastructure supports both rapid development iteration through unit tests and comprehensive validation through remote testing against live payment gateway APIs.

---

# Page: Testing Infrastructure

# Testing Infrastructure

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



This document covers Active Merchant's comprehensive testing framework that supports over 100 payment gateways. It explains the test structure, fixture system, unit testing approach, and remote testing capabilities that ensure reliable payment processing across diverse gateway implementations.

For information about contributing new gateways and maintaining code quality, see [Contributing Guidelines](#7.2).

## Test Framework Architecture

Active Merchant employs a multi-layered testing approach that accommodates the complexity of testing payment gateways with varying credential requirements and API behaviors.

```mermaid
graph TB
    subgraph "Test Framework Structure"
        TestHelper["test_helper.rb<br/>Common Test Utilities"]
        Fixtures["test/fixtures.yml<br/>Gateway Credentials"]
        CommStub["CommStub<br/>HTTP Mocking System"]
    end
    
    subgraph "Unit Tests"
        GatewayUnitTests["Gateway Unit Tests<br/>test/unit/gateways/"]
        CoreUnitTests["Core Unit Tests<br/>test/unit/"]
        PaymentTests["Payment Method Tests<br/>test/unit/credit_card_test.rb"]
    end
    
    subgraph "Remote Tests"
        RemoteTests["Remote Gateway Tests<br/>test/remote/gateways/"]
        LiveAPIs["Live Payment APIs"]
        Certification["Gateway Certification"]
    end
    
    subgraph "Test Categories"
        PublicCreds["Gateways with Public Credentials"]
        ContactRequired["Contact Required Gateways"]
        IPRestricted["IP-Restricted Gateways"]
    end
    
    TestHelper --> GatewayUnitTests
    TestHelper --> CoreUnitTests
    Fixtures --> RemoteTests
    CommStub --> GatewayUnitTests
    
    Fixtures --> PublicCreds
    Fixtures --> ContactRequired
    Fixtures --> IPRestricted
    
    RemoteTests --> LiveAPIs
    RemoteTests --> Certification
    
    GatewayUnitTests --> CoreUnitTests
    RemoteTests --> PaymentTests
```

**Test Framework Components**

The testing infrastructure consists of several key components that work together to provide comprehensive coverage across all supported payment gateways.

Sources: [test/fixtures.yml:1-1200](), [CHANGELOG:1-400]()

## Test Fixtures System

Active Merchant uses a centralized fixture system to manage test credentials for over 100 payment gateways. The fixture configuration supports different credential types and gateway requirements.

```mermaid
graph LR
    subgraph "Fixture Structure"
        FixturesYML["test/fixtures.yml"]
        LocalFixtures["~/.active_merchant/fixtures.yml"]
    end
    
    subgraph "Gateway Categories"
        WorkingCreds["Working Public Credentials<br/>• authorize_net<br/>• blue_snap<br/>• clearhaus<br/>• cybersource_rest"]
        
        ContactCreds["Contact Required<br/>• adyen<br/>• braintree_blue<br/>• cyber_source<br/>• stripe"]
        
        IPWhitelist["IP Restricted<br/>• credorax<br/>• orbital_gateway<br/>• worldpay"]
    end
    
    subgraph "Credential Types"
        BasicAuth["Basic Auth<br/>login/password"]
        APIKeys["API Keys<br/>api_key/secret"]
        Certificates["Certificate Auth<br/>pem certificates"]
        OAuth["OAuth Tokens<br/>client_id/client_secret"]
    end
    
    FixturesYML --> WorkingCreds
    FixturesYML --> ContactCreds
    FixturesYML --> IPWhitelist
    LocalFixtures --> ContactCreds
    
    WorkingCreds --> BasicAuth
    ContactCreds --> APIKeys
    IPWhitelist --> Certificates
    ContactCreds --> OAuth
```

**Fixture Configuration Examples**

The fixtures file demonstrates various authentication patterns used across different gateways:

| Gateway Type | Example | Credential Format |
|--------------|---------|-------------------|
| Working Public | `authorize_net` | `login: 7Tt72zseSzH`<br/>`password: 7gTh55rdy92ZkP4z` |
| API Key Based | `cybersource_rest` | `merchant_id: "testrest"`<br/>`public_key: "08c94330-..."`<br/>`private_key: "yBJxy6LjM2T..."` |
| Certificate Auth | `ipg` | `store_id: "YOUR STORE ID"`<br/>`pem: "YOUR CERTIFICATE..."` |
| OAuth Flow | `checkout_v2` | `client_id: CLIENT_ID_FOR_OAUTH`<br/>`client_secret: CLIENT_SECRET...` |

Sources: [test/fixtures.yml:14-200](), [test/fixtures.yml:286-290](), [test/fixtures.yml:197-201]()

## Unit Testing Framework

Unit tests form the foundation of Active Merchant's testing strategy, using HTTP mocking to test gateway implementations without requiring live API calls.

```mermaid
graph TB
    subgraph "Unit Test Structure"
        BaseTest["ActiveMerchant::Billing::GatewayTest"]
        TestHelper["test_helper.rb<br/>include ActiveMerchant::Billing"]
        CommStub["CommStub.new<br/>HTTP Request Mocking"]
    end
    
    subgraph "Gateway Unit Tests"
        GatewayTest["StripeGatewayTest < GatewayTest"]
        TestMethods["test_successful_purchase<br/>test_failed_purchase<br/>test_successful_authorize<br/>test_failed_capture"]
        MockResponses["Mock HTTP Responses<br/>Fixture XML/JSON"]
    end
    
    subgraph "Test Assertions"
        ResponseAssert["assert response.success?<br/>assert_equal 'Transaction approved'"]
        AuthAssert["assert_equal auth_code, response.authorization"]
        OptionsAssert["assert_requested :post, gateway_url"]
    end
    
    BaseTest --> GatewayTest
    TestHelper --> BaseTest
    CommStub --> GatewayTest
    
    GatewayTest --> TestMethods
    TestMethods --> MockResponses
    TestMethods --> ResponseAssert
    TestMethods --> AuthAssert
    TestMethods --> OptionsAssert
    
    MockResponses --> CommStub
```

**Unit Test Patterns**

Each gateway follows consistent testing patterns that verify core functionality:

- **Transaction Tests**: `test_successful_purchase`, `test_failed_purchase`
- **Authorization Tests**: `test_successful_authorize`, `test_successful_capture`
- **Refund Tests**: `test_successful_refund`, `test_partial_refund`
- **Void Tests**: `test_successful_void`, `test_failed_void`
- **Store Tests**: `test_successful_store`, `test_successful_unstore`

Sources: [test/fixtures.yml:1-50](), [CHANGELOG:95-150]()

## Remote Testing System

Remote tests validate gateway integrations against live payment APIs using real credentials, providing end-to-end validation of payment processing functionality.

```mermaid
flowchart TD
    subgraph "Remote Test Execution"
        RemoteTest["Remote Gateway Test"]
        Credentials["Load Fixtures Credentials"]
        LiveGateway["Initialize Live Gateway"]
    end
    
    subgraph "Test Scenarios"
        BasicFlow["Basic Transaction Flow<br/>purchase → success/failure"]
        AuthCapture["Auth/Capture Flow<br/>authorize → capture → void"]
        RefundFlow["Refund Flow<br/>purchase → refund"]
        StoreFlow["Tokenization Flow<br/>store → purchase with token"]
    end
    
    subgraph "Live API Validation"
        NetworkCall["Real HTTP Requests"]
        GatewayAPI["Payment Gateway APIs"]
        ResponseValidation["Response Validation<br/>• Success/Failure Status<br/>• Authorization Codes<br/>• Error Messages"]
    end
    
    subgraph "Test Requirements"
        ValidCreds["Valid Test Credentials"]
        NetworkAccess["Network Connectivity"]
        IPWhitelist["IP Whitelist (some gateways)"]
        RateLimits["Rate Limit Compliance"]
    end
    
    RemoteTest --> Credentials
    Credentials --> LiveGateway
    LiveGateway --> BasicFlow
    LiveGateway --> AuthCapture
    LiveGateway --> RefundFlow
    LiveGateway --> StoreFlow
    
    BasicFlow --> NetworkCall
    AuthCapture --> NetworkCall
    RefundFlow --> NetworkCall
    StoreFlow --> NetworkCall
    
    NetworkCall --> GatewayAPI
    GatewayAPI --> ResponseValidation
    
    RemoteTest --> ValidCreds
    RemoteTest --> NetworkAccess
    RemoteTest --> IPWhitelist
    RemoteTest --> RateLimits
```

**Remote Test Categories**

Remote tests are organized by gateway credential availability and testing requirements:

| Category | Description | Examples |
|----------|-------------|----------|
| **Public Credentials** | Gateways with publicly available test accounts | `authorize_net`, `blue_snap`, `cybersource_rest` |
| **Contact Required** | Gateways requiring developer account setup | `adyen`, `braintree_blue`, `stripe` |
| **IP Restricted** | Gateways with IP whitelist requirements | `credorax`, `orbital_gateway` |
| **Rate Limited** | Gateways with strict rate limiting | High-volume processors |

Sources: [test/fixtures.yml:33-36](), [test/fixtures.yml:251-256](), [test/fixtures.yml:113-117]()

## Gateway Testing Categories

Active Merchant categorizes gateways based on their testing requirements and credential availability, enabling appropriate test execution strategies.

```mermaid
graph TB
    subgraph "Gateway Classification"
        AllGateways["100+ Payment Gateways"]
    end
    
    subgraph "Tier 1 - Major Gateways"
        Tier1["Public Test Credentials Available"]
        T1Examples["authorize_net: login/password provided<br/>blue_snap: API credentials included<br/>cybersource_rest: test merchant setup<br/>clearhaus: public API key available"]
    end
    
    subgraph "Tier 2 - Contact Required"
        Tier2["Developer Account Required"]
        T2Examples["adyen: merchant_account needed<br/>braintree_blue: sandbox setup<br/>stripe: API keys from dashboard<br/>worldpay: developer credentials"]
    end
    
    subgraph "Tier 3 - Restricted Access"
        Tier3["Special Requirements"]
        T3Examples["credorax: IP whitelist required<br/>orbital_gateway: certificate auth<br/>ipg: PEM certificate needed<br/>quickbooks: OAuth token flow"]
    end
    
    AllGateways --> Tier1
    AllGateways --> Tier2
    AllGateways --> Tier3
    
    Tier1 --> T1Examples
    Tier2 --> T2Examples
    Tier3 --> T3Examples
```

**Testing Strategy by Gateway Tier**

Each gateway tier requires different testing approaches:

- **Tier 1**: Full CI/CD integration with automated remote testing
- **Tier 2**: Manual testing with developer-provided credentials
- **Tier 3**: Specialized testing environments with additional setup requirements

Sources: [test/fixtures.yml:33-36](), [test/fixtures.yml:14-18](), [test/fixtures.yml:251-256](), [test/fixtures.yml:515-521]()

## Test Execution Workflows

The testing infrastructure supports multiple execution modes to accommodate different development and CI/CD scenarios.

```mermaid
flowchart LR
    subgraph "Test Execution Modes"
        UnitOnly["Unit Tests Only<br/>rake test:unit"]
        RemoteOnly["Remote Tests Only<br/>rake test:remote"]
        FullSuite["Complete Test Suite<br/>rake test"]
    end
    
    subgraph "CI/CD Integration"
        GitHubActions["GitHub Actions CI<br/>Automated Unit Tests"]
        ManualRemote["Manual Remote Testing<br/>Developer Credentials"]
        NightlyRemote["Nightly Remote Tests<br/>Public Credentials Only"]
    end
    
    subgraph "Test Filtering"
        GatewayFilter["Test Specific Gateway<br/>rake test TEST=test/unit/gateways/stripe_test.rb"]
        FeatureFilter["Test Feature Set<br/>Network Tokenization, 3DS"]
        CredentialFilter["Test Available Credentials<br/>Skip unavailable gateways"]
    end
    
    UnitOnly --> GitHubActions
    RemoteOnly --> ManualRemote
    FullSuite --> NightlyRemote
    
    GitHubActions --> GatewayFilter
    ManualRemote --> FeatureFilter
    NightlyRemote --> CredentialFilter
```

**Test Coverage Metrics**

The testing infrastructure ensures comprehensive coverage across:

- **Core Functionality**: 100% coverage of base gateway methods
- **Gateway-Specific Features**: Network tokenization, 3D Secure, stored credentials
- **Error Handling**: Payment failures, network errors, invalid responses
- **Edge Cases**: Partial refunds, void transactions, expired cards

Sources: [README.md:2-3](), [CHANGELOG:178-212]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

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



This document outlines the process for contributing to Active Merchant, including adding new payment gateways, fixing bugs, and maintaining code quality standards. It covers development setup, contribution workflows, and testing requirements for the Active Merchant payment processing library.

For information about the testing infrastructure and how to run tests, see [Testing Infrastructure](#7.1). For gateway-specific implementation details, see the major gateway documentation sections [4](#4) and [5](#5).

## Development Environment Setup

### Prerequisites and Dependencies

Active Merchant requires Ruby 3.1 or higher and has specific development dependencies for testing and code quality maintenance.

```mermaid
graph TB
    subgraph "Development Setup"
        Ruby["Ruby >= 3.1"]
        Bundler["Bundler Gem Manager"]
        Git["Git Version Control"]
    end
    
    subgraph "Core Dependencies"
        ActiveSupport["activesupport >= 4.2"]
        Builder["builder >= 2.1.2"]
        I18n["i18n >= 0.6.9"]
        Nokogiri["nokogiri ~> 1.4"]
        Rexml["rexml ~> 3.3"]
    end
    
    subgraph "Development Dependencies"
        TestUnit["test-unit ~> 3"]
        Mocha["mocha ~> 1"]
        Rubocop["rubocop ~> 1.26.0"]
        Pry["pry debugging tools"]
        Rake["rake build tool"]
    end
    
    subgraph "Gateway-Specific Dependencies"
        Braintree["braintree >= 4.26.0"]
        Jose["jose ~> 1.2.0"]
        JWE["jwe encryption"]
        Mechanize["mechanize web scraping"]
        Timecop["timecop time mocking"]
    end
    
    Ruby --> Bundler
    Bundler --> CoreDependencies
    Bundler --> Development
    Bundler --> GatewaySpecific
```

Sources: [activemerchant.gemspec:16-37](), [Gemfile:1-16]()

### Local Development Setup

The development environment setup follows standard Ruby gem development practices:

| Setup Step | Command | Purpose |
|------------|---------|---------|
| Clone Repository | `git clone git://github.com/activemerchant/active_merchant.git` | Get source code |
| Install Dependencies | `bundle install` | Install all gems |
| Run Tests | `bundle exec rake test` | Verify setup |
| Code Quality Check | `bundle exec rubocop` | Check code style |

Sources: [README.md:24-42](), [Gemfile:1-16]()

## Contribution Types and Workflows

### Gateway Development Process

The most common contribution type is implementing new payment gateway support. The gateway development process follows a structured approach:

```mermaid
flowchart TD
    subgraph "Gateway Development Workflow"
        Research["Research Gateway API"]
        Fixtures["Add test/fixtures.yml credentials"]
        BaseClass["Inherit from ActiveMerchant::Billing::Gateway"]
        CoreMethods["Implement core transaction methods"]
        Tests["Write unit and remote tests"]
        Documentation["Update README.md gateway list"]
    end
    
    subgraph "Core Transaction Methods"
        Purchase["purchase(money, payment, options)"]
        Authorize["authorize(money, payment, options)"]  
        Capture["capture(money, authorization, options)"]
        Refund["refund(money, authorization, options)"]
        Void["void(authorization, options)"]
        Store["store(payment, options)"]
        Verify["verify(payment, options)"]
    end
    
    subgraph "Gateway Implementation Files"
        GatewayFile["lib/active_merchant/billing/gateways/gateway_name.rb"]
        TestFile["test/unit/gateways/gateway_name_test.rb"]
        RemoteTestFile["test/remote/gateways/remote_gateway_name_test.rb"]
    end
    
    Research --> Fixtures
    Fixtures --> BaseClass
    BaseClass --> CoreMethods
    CoreMethods --> Tests
    Tests --> Documentation
    
    CoreMethods --> Purchase
    CoreMethods --> Authorize
    CoreMethods --> Capture
    CoreMethods --> Refund
    CoreMethods --> Void
    CoreMethods --> Store
    CoreMethods --> Verify
    
    BaseClass --> GatewayFile
    Tests --> TestFile
    Tests --> RemoteTestFile
```

Sources: [CHANGELOG:1-600](), [test/fixtures.yml:1-50](), [README.md:92-241]()

### Code Quality Standards

Active Merchant maintains strict code quality standards enforced through automated tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| RuboCop | Code style enforcement | `rubocop ~> 1.26.0` |
| Test Coverage | Unit and integration testing | `test-unit ~> 3` |
| Security Scanning | Dependency vulnerability checks | Automated in CI |
| Documentation | Gateway feature matrix updates | Manual process |

Sources: [Gemfile:5](), [CHANGELOG:95](), [CHANGELOG:354]()

## Testing Requirements

### Test Infrastructure Integration

Contributors must provide comprehensive test coverage for new gateways and bug fixes:

```mermaid
graph TB
    subgraph "Test Types"
        UnitTests["Unit Tests with CommStub"]
        RemoteTests["Remote Tests with Live APIs"]
        IntegrationTests["Integration Tests"]
    end
    
    subgraph "Test Fixtures Configuration"
        PublicCreds["Public Test Credentials"]
        ContactRequired["Contact Required Credentials"]
        IPWhitelist["IP-Restricted Credentials"]
        WorkingCreds["Working Test Credentials"]
    end
    
    subgraph "Test Files Structure"
        FixturesYml["test/fixtures.yml"]
        UnitTestFile["test/unit/gateways/gateway_name_test.rb"]
        RemoteTestFile["test/remote/gateways/remote_gateway_name_test.rb"]
        TestHelper["test/test_helper.rb"]
    end
    
    UnitTests --> UnitTestFile
    RemoteTests --> RemoteTestFile
    IntegrationTests --> TestHelper
    
    PublicCreds --> FixturesYml
    ContactRequired --> FixturesYml
    IPWhitelist --> FixturesYml
    WorkingCreds --> FixturesYml
    
    FixturesYml --> UnitTestFile
    FixturesYml --> RemoteTestFile
```

Sources: [test/fixtures.yml:1-1200](), [CHANGELOG:250-260]()

### Gateway Test Credential Categories

The test fixture system categorizes gateway credentials by availability and requirements:

| Category | Example Gateways | Credential Status | Testing Approach |
|----------|------------------|-------------------|------------------|
| Working Public | Authorize.Net, Stripe | Public test credentials | Full automated testing |
| Contact Required | Adyen, CyberSource | Private test accounts | Limited automated testing |
| IP Restricted | Credorax, Orbital | IP whitelist required | Manual verification |
| Working Demo | Blue Snap, Clearhaus | Demo credentials provided | Full automated testing |

Sources: [test/fixtures.yml:33-36](), [test/fixtures.yml:97-100](), [test/fixtures.yml:251-255](), [test/fixtures.yml:211-216]()

## Submission and Review Process

### Pull Request Requirements

All contributions must follow the established submission process:

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant GH as "GitHub"
    participant AM as "ActiveMerchant Maintainers"
    participant CI as "Continuous Integration"
    
    C->>GH: Fork repository
    C->>C: Create feature branch
    C->>C: Implement changes
    C->>C: Add tests
    C->>C: Update documentation
    C->>GH: Submit pull request
    
    GH->>CI: Trigger automated tests
    CI->>CI: Run unit tests
    CI->>CI: Run RuboCop checks
    CI->>CI: Run security scans
    CI->>GH: Report test results
    
    GH->>AM: Notify maintainers
    AM->>AM: Code review
    AM->>AM: Test verification
    AM->>GH: Approve or request changes
    
    GH->>C: Merge or feedback
```

Sources: [README.md:20](), [CHANGELOG:1-177]()

### Contribution Attribution

Active Merchant maintains detailed contributor attribution for all significant contributions:

| Contribution Type | Attribution Method | Examples |
|------------------|-------------------|----------|
| New Gateway | CONTRIBUTORS file entry | Stripe by Ross Boucher |
| Major Feature | CHANGELOG entry with attribution | Braintree Blue by Braintree team |
| Bug Fix | CHANGELOG entry with GitHub handle | Various fixes by community |
| Integration | CONTRIBUTORS file with company | Shopify and Spreedly teams |

Sources: [CONTRIBUTORS:1-569](), [CHANGELOG:1-177]()

## Gateway Implementation Standards

### Common Gateway Patterns

New gateway implementations must follow established patterns for consistency:

```mermaid
classDiagram
    class Gateway {
        <<abstract>>
        +initialize(options)
        +test?()
        +supports_scrubbing?()
        +scrub(transcript)
    }
    
    class SpecificGateway {
        +API_VERSION
        +LIVE_URL
        +TEST_URL
        +purchase(money, payment, options)
        +authorize(money, payment, options)
        +capture(money, authorization, options)
        +refund(money, authorization, options)
        +void(authorization, options)
        +store(payment, options)
        +verify(payment, options)
    }
    
    class Response {
        +success?
        +message
        +authorization
        +avs_result
        +cvv_result
        +error_code
        +test?
    }
    
    class NetworkTokenizationCreditCard {
        +payment_cryptogram
        +eci
        +source
    }
    
    Gateway <|-- SpecificGateway
    SpecificGateway --> Response : returns
    SpecificGateway --> NetworkTokenizationCreditCard : processes
```

Sources: [CHANGELOG:114](), [CHANGELOG:162-169](), [CHANGELOG:316]()

### Modern Payment Features Support

New gateway implementations should support modern payment processing features where the gateway API allows:

| Feature Category | Implementation Requirements | Example Gateways |
|------------------|----------------------------|------------------|
| 3D Secure | Version 1.0 and 2.0 support | Adyen, Stripe PI |
| Network Tokenization | Apple Pay, Google Pay | Braintree, CyberSource |
| Stored Credentials | MIT/CIT flagging | Worldpay, Checkout V2 |
| Level 2/3 Data | B2B transaction support | CyberSource, Worldpay |

Sources: [CHANGELOG:32](), [CHANGELOG:51](), [CHANGELOG:121](), [CHANGELOG:385-386]()

## Maintenance and Support

### Ongoing Gateway Maintenance

Contributors are expected to maintain their gateway implementations:

- **API Version Updates**: Keep gateway API versions current
- **Security Updates**: Address security vulnerabilities promptly  
- **Feature Additions**: Add support for new gateway features
- **Bug Fixes**: Resolve issues reported by users
- **Testing**: Maintain test coverage as APIs evolve

### Long-term Support Commitment

Active Merchant maintains compatibility with actively supported Ruby and Rails versions, requiring ongoing maintenance of gateway implementations to ensure continued compatibility.

Sources: [README.md:247-249](), [activemerchant.gemspec:16](), [CHANGELOG:95]()