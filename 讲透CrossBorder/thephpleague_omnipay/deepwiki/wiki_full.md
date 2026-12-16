# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/OmnipayTest.php](tests/OmnipayTest.php)

</details>



Omnipay is an easy-to-use, consistent payment processing library for PHP. It provides a standardized interface to interact with numerous payment gateways, allowing developers to implement payment processing functionality with minimal code changes when switching between different providers. This document provides a high-level overview of the Omnipay library, its architecture, and key components.

For detailed installation instructions and basic usage examples, see [Getting Started](#2). For in-depth information on core concepts and payment gateway implementations, see [Core Concepts](#3).

## Purpose and Key Features

Omnipay solves several common challenges in payment integration:

- Provides a single, consistent API across diverse payment gateways
- Simplifies switching between payment providers with minimal code changes
- Abstracts complex payment gateway implementations behind a clean interface
- Standardizes error handling and response processing
- Supports both on-site and off-site payment flows through the same interface

```mermaid
graph TD
    A["Merchant Application"] --> B["Omnipay Library"]
    B --> C["Gateway 1<br>(PayPal, Stripe, etc.)"]
    B --> D["Gateway 2"]
    B --> E["Gateway 3"]
    B --> F["Gateway n..."]
    
    style A stroke-width:1px
    style B stroke-width:2px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
```

Sources: [README.md:3-20]()

## System Architecture

Omnipay is built around a simple, effective architecture that abstracts payment gateway interactions. The library sits between the merchant application and the payment gateway APIs, providing a consistent interface for both on-site and off-site payment processing.

```mermaid
classDiagram
    class Omnipay {
        +create(string gatewayName)
        +getFactory()
        +setFactory(GatewayFactory factory)
    }
    
    class GatewayInterface {
        <<interface>>
        +authorize(array options)
        +purchase(array options)
        +capture(array options)
        +refund(array options)
        +void(array options)
        +createCard(array options)
        +acceptNotification()
    }
    
    class AbstractGateway {
        <<abstract>>
        +getDefaultParameters()
        +initialize(array parameters)
    }
    
    class ResponseInterface {
        <<interface>>
        +isSuccessful()
        +isRedirect()
        +getTransactionReference()
        +getMessage()
    }
    
    class CreditCard {
        -number
        -expiryMonth
        -expiryYear
        -cvv
        -firstName
        -lastName
        +validate()
    }
    
    Omnipay --> GatewayInterface : creates
    GatewayInterface <|-- AbstractGateway : implements
    AbstractGateway <|-- ConcreteGateways : extends
    GatewayInterface --> ResponseInterface : returns
    GatewayInterface --> CreditCard : uses
```

Sources: [README.md:95-108](), [README.md:404-425](), [README.md:330-343](), [README.md:460-483]()

## Payment Processing Flows

Omnipay supports two main payment processing flows:

### On-site Gateway Flow
In this flow, customers enter payment details directly on the merchant's website. The payment is processed without redirecting the customer to an external site.

### Off-site Gateway Flow
In this flow, customers are redirected to the payment gateway's website to complete the payment, then returned to the merchant's site after completion.

```mermaid
sequenceDiagram
    participant Merchant as "Merchant Application"
    participant Omnipay as "Omnipay Library"
    participant Gateway as "Payment Gateway"
    participant Customer as "Customer Browser"
    
    Note over Merchant,Gateway: On-site Gateway Flow
    
    Merchant->>Omnipay: create('GatewayName')
    Merchant->>Omnipay: $gateway->purchase(['amount'=>'10.00', 'card'=>$card])
    Omnipay->>Gateway: API Request
    Gateway->>Omnipay: API Response
    Omnipay->>Merchant: ResponseInterface
    Merchant->>Merchant: $response->isSuccessful()
    
    Note over Merchant,Customer: Off-site Gateway Flow
    
    Merchant->>Omnipay: $gateway->purchase(['amount'=>'10.00', 'returnUrl'=>'...'])
    Omnipay->>Gateway: Initial API Request
    Gateway->>Omnipay: Redirect Information
    Omnipay->>Merchant: RedirectResponse
    Merchant->>Customer: Redirect to Gateway
    Customer->>Gateway: Complete Payment on Gateway Site
    Customer->>Merchant: Return to Merchant Site
    Merchant->>Omnipay: $gateway->completePurchase(['transactionId'=>'...'])
    Omnipay->>Gateway: Verification Request
    Gateway->>Omnipay: Confirmation
    Omnipay->>Merchant: ResponseInterface
```

Sources: [README.md:26-44](), [README.md:318-328](), [README.md:447-456]()

## Basic Usage Example

Here's a simple example of how to use Omnipay:

```php
use Omnipay\Omnipay;

$gateway = Omnipay::create('Stripe');
$gateway->setApiKey('abc123');

$formData = array('number' => '4242424242424242', 'expiryMonth' => '6', 'expiryYear' => '2030', 'cvv' => '123');
$response = $gateway->purchase(array('amount' => '10.00', 'currency' => 'USD', 'card' => $formData))->send();

if ($response->isRedirect()) {
    // redirect to offsite payment gateway
    $response->redirect();
} elseif ($response->isSuccessful()) {
    // payment was successful: update database
    print_r($response);
} else {
    // payment failed: display message to customer
    echo $response->getMessage();
}
```

Sources: [README.md:26-44]()

## Gateway Types

Omnipay supports three main types of payment gateways:

1. **On-site Gateways**: Customers enter credit card details directly on the merchant's website (e.g., Stripe, PayPal Pro)
2. **Off-site Gateways**: Customers are redirected to the payment gateway's website to complete the payment (e.g., PayPal Express)
3. **Hybrid Gateways**: Customers enter details on the merchant's site but may be redirected for additional steps such as 3D Secure authentication (e.g., Sage Pay Direct)

Sources: [README.md:318-328]()

## Package Structure

Omnipay follows a modular package structure:

```mermaid
graph TD
    A["league/omnipay<br>Metapackage"] --> B["omnipay/common v3.1+"]
    A --> C["php-http/discovery v1.14+"]
    A --> D["php-http/guzzle7-adapter v1+"]
    
    B --> E["Gateway Interfaces & Abstract Classes"]
    B --> F["Credit Card Processing"]
    B --> G["Response Handling"]
    
    H["Payment Gateway Implementations<br>(70+ individual packages)"] --> B
```

The main components:

| Component | Description |
|-----------|-------------|
| league/omnipay | Metapackage that brings together all required components |
| omnipay/common | Core interfaces and abstract classes for gateway implementations |
| Gateway packages | Individual implementations for specific payment gateways |
| HTTP library | Used for communication with payment gateway APIs |

Sources: [README.md:50-64](), [composer.json:1-45]()

## Core Gateway Methods

Omnipay defines standard methods for payment operations through the `GatewayInterface`:

| Method | Description |
|--------|-------------|
| authorize() | Authorize an amount on the customer's card |
| completeAuthorize() | Handle return from off-site gateways after authorization |
| capture() | Capture an amount you have previously authorized |
| purchase() | Authorize and immediately capture an amount on the customer's card |
| completePurchase() | Handle return from off-site gateways after purchase |
| refund() | Refund an already processed transaction |
| void() | Cancel a transaction (generally within 24 hours) |
| createCard() | Store card details for future payments (tokenization) |
| acceptNotification() | Handle incoming notifications from payment gateways |

Sources: [README.md:404-425]()

## Credit Card Handling

Omnipay uses a standardized `CreditCard` object to securely handle payment card information:

```mermaid
classDiagram
    class CreditCard {
        +firstName: string
        +lastName: string
        +number: string
        +expiryMonth: string
        +expiryYear: string
        +cvv: string
        +billingAddress1: string
        +billingCity: string
        +billingCountry: string
        +email: string
        +validate(): bool
        +getNumber(): string
        +setFirstName(string): void
    }
```

This object provides a consistent interface for handling card data across all payment gateways, whether processing on-site or redirecting to off-site payment pages.

Sources: [README.md:330-385]()

## Response Processing

Omnipay provides a standardized response interface that works consistently across all gateways:

```mermaid
classDiagram
    class ResponseInterface {
        +isSuccessful(): bool
        +isRedirect(): bool
        +getTransactionReference(): string
        +getTransactionId(): string
        +getMessage(): string
        +getCardReference(): string
    }
    
    class RedirectResponseInterface {
        +getRedirectUrl(): string
        +getRedirectMethod(): string
        +getRedirectData(): array
        +redirect(): void
    }
    
    ResponseInterface <|-- RedirectResponseInterface : extends
```

The response handling system makes it simple to determine the outcome of a payment request and take appropriate action.

Sources: [README.md:460-483]()

## Available Gateways

Omnipay supports over 100 payment gateways through separate packages. Some of the most popular include:

| Gateway | Description |
|---------|-------------|
| PayPal Express | Redirect-based checkout process |
| PayPal Pro | Direct credit card processing |
| Stripe | Modern payment platform with robust API |
| Authorize.Net | Established payment gateway with multiple options |
| Sage Pay | Popular UK payment gateway |
| Mollie | European payment service provider |

For a complete list of supported gateways, see [README.md:96-294]()

Sources: [README.md:96-294]()

## Why Use Omnipay?

Omnipay offers several advantages over using gateway-specific libraries:

1. **Consistent API**: Learn one API and use it across different gateways
2. **Gateway Flexibility**: Switch payment gateways with minimal code changes
3. **Clean Implementation**: Avoids the messy code often found in official gateway libraries
4. **Documented**: Well-documented compared to many payment gateways' official libraries
5. **Multi-Gateway Support**: Built for applications that need to work with multiple gateways

Sources: [README.md:14-20]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the overall architecture of the Omnipay payment processing library. It explains the core components that make up the system, how they interact with each other, and the main processing flows through the system. For information about package organization and dependencies, see [Package Structure](#1.2).

## Overview

Omnipay is designed as an abstraction layer that sits between merchant applications and payment gateway APIs. Its primary goal is to provide a consistent interface for processing payments across dozens of different payment gateways, allowing developers to switch providers with minimal code changes.

```mermaid
graph TD
    A["Merchant Application"] --> B["Omnipay Library"]
    B --> C["Common Interfaces"]
    
    C --> D["Gateway Implementations"]
    D --> D1["On-site Gateways<br>Stripe, PayPal Pro, etc."]
    D --> D2["Off-site Gateways<br>PayPal Express, etc."]
    D --> D3["Hybrid Gateways<br>SagePay, etc."]
    
    B --> E["HTTP Client Layer"]
    E --> F["Payment Gateway APIs"]
    
    C --> G["Credit Card Handling"]
    C --> H["Response Processing"]
```

*High-Level Architecture of Omnipay*

Sources: [README.md:9-20](), [README.md:47-58]()

## Core Components

### Omnipay Factory

The system entry point is the `Omnipay` class which acts as a factory for creating gateway instances. This provides a simple way to instantiate any of the supported payment gateways with a consistent interface.

```mermaid
classDiagram
    class Omnipay {
        +create(string gatewayName): GatewayInterface
        +getFactory(): GatewayFactory
        +setFactory(GatewayFactory factory): void
    }
    
    Omnipay --> GatewayFactory: uses
    GatewayFactory --> GatewayInterface: creates
```

*Omnipay Factory Pattern*

Sources: [README.md:26-44]()

### Gateway Interface

All payment gateways in the system must implement the `GatewayInterface`, which defines standard methods for payment operations. Most gateways extend the `AbstractGateway` class for common functionality.

```mermaid
classDiagram
    class GatewayInterface {
        <<interface>>
        +authorize(array options)
        +purchase(array options)
        +capture(array options)
        +refund(array options)
        +void(array options)
        +createCard(array options)
        +acceptNotification()
    }
    
    class AbstractGateway {
        <<abstract>>
        +getDefaultParameters()
        +initialize(array parameters)
        +setTestMode(boolean value)
        +getTestMode()
    }
    
    GatewayInterface <|-- AbstractGateway: implements
    AbstractGateway <|-- ConcreteGateways: extends
```

*Gateway Interface Hierarchy*

Sources: [README.md:93-95](), [README.md:404-425]()

The gateway implementations can be categorized into three types:

1. **On-site gateways**: Card details are entered on the merchant's site and sent directly to the payment provider (e.g., Stripe, PayPal Pro)
2. **Off-site gateways**: The customer is redirected to the payment provider's site to complete the payment (e.g., PayPal Express)
3. **Hybrid gateways**: Initial processing happens on the merchant's site, but the customer may be redirected for additional authentication (e.g., SagePay with 3D Secure)

Sources: [README.md:320-326]()

### Credit Card Handling

User form input is directed to a `CreditCard` object, which provides a standardized structure for payment card data.

```mermaid
classDiagram
    class CreditCard {
        -number: string
        -expiryMonth: string
        -expiryYear: string
        -cvv: string
        -firstName: string
        -lastName: string
        -billingAddress1: string
        -billingAddress2: string
        -billingCity: string
        -billingPostcode: string
        -billingState: string
        -billingCountry: string
        -shippingAddress1: string
        -shippingAddress2: string
        -shippingCity: string
        -shippingPostcode: string
        -shippingState: string
        -shippingCountry: string
        +validate(): bool
    }
```

*Credit Card Data Structure*

Sources: [README.md:330-401]()

The `CreditCard` object is used by both on-site and off-site gateways. For on-site gateways, it manages the full payment card details, while for off-site gateways, it may only contain customer billing or shipping information to be passed to the gateway.

### Response Processing

All payment gateway responses implement the `ResponseInterface`. There are two main types of responses:

1. **Standard Response**: Represents a completed payment (successful or failed)
2. **Redirect Response**: Indicates that the customer needs to be redirected to an off-site payment form

```mermaid
classDiagram
    class ResponseInterface {
        <<interface>>
        +isSuccessful(): bool
        +isRedirect(): bool
        +getTransactionReference(): string
        +getTransactionId(): string
        +getMessage(): string
        +getCardReference(): string
    }
    
    class Response {
        -data: array
    }
    
    class RedirectResponse {
        -redirectUrl: string
        +getRedirectUrl(): string
        +redirect(): void
    }
    
    class FormRedirectResponse {
        -redirectUrl: string
        -redirectData: array
        +getRedirectData(): array
    }
    
    ResponseInterface <|-- Response: implements
    ResponseInterface <|-- RedirectResponse: implements
    RedirectResponse <|-- FormRedirectResponse: extends
```

*Response Interface Hierarchy*

Sources: [README.md:459-512]()

### Notification System

Some gateways provide HTTP notifications to inform merchants about payment status. The system handles these with the `acceptNotification()` method, which returns a `NotificationInterface`.

```mermaid
classDiagram
    class NotificationInterface {
        <<interface>>
        +getTransactionReference(): string
        +getTransactionStatus(): string
        +getMessage(): string
    }
    
    class GatewayInterface {
        <<interface>>
        +acceptNotification(): NotificationInterface
    }
    
    GatewayInterface --> NotificationInterface: returns
```

*Notification Interface*

Sources: [README.md:586-607]()

## Payment Processing Flows

### On-site Gateway Flow

For on-site gateways, payment information is collected on the merchant's site and processed directly.

```mermaid
sequenceDiagram
    participant M as "Merchant Application"
    participant O as "Omnipay Library"
    participant G as "Payment Gateway"
    
    M->>O: create('GatewayName')
    O->>O: Instantiate Gateway
    M->>O: $gateway->setApiKey('xyz')
    M->>O: $gateway->purchase(['amount'=>'10.00', 'card'=>$card])
    O->>G: API Request
    G->>O: API Response
    O->>M: ResponseInterface
    M->>M: $response->isSuccessful()
    M->>M: Process response
```

*On-site Payment Processing Flow*

Sources: [README.md:26-44]()

### Off-site Gateway Flow

For off-site gateways, customers are redirected to the payment provider's site to complete the payment.

```mermaid
sequenceDiagram
    participant M as "Merchant Application"
    participant O as "Omnipay Library"
    participant G as "Payment Gateway"
    participant C as "Customer Browser"
    
    M->>O: $gateway->purchase(['amount'=>'10.00', 'returnUrl'=>'...'])
    O->>G: Initial API Request
    G->>O: Redirect Information
    O->>M: RedirectResponse
    M->>C: Redirect to Gateway
    C->>G: Complete Payment on Gateway Site
    C->>M: Return to Merchant Site
    M->>O: $gateway->completePurchase(['transactionId'=>'...'])
    O->>G: Verification Request
    G->>O: Confirmation
    O->>M: ResponseInterface
```

*Off-site Payment Processing Flow*

Sources: [README.md:320-326](), [README.md:447-450]()

### Token Billing Flow

Omnipay supports token billing, allowing merchants to store payment information with the gateway for future use.

```mermaid
sequenceDiagram
    participant M as "Merchant Application"
    participant O as "Omnipay Library"
    participant G as "Payment Gateway"
    
    M->>O: $gateway->createCard($card)
    O->>G: Store Card Request
    G->>O: Card Storage Response with Token
    O->>M: Response with cardReference
    M->>M: Store cardReference
    
    Note over M,G: Later Billing
    
    M->>O: $gateway->purchase(['amount'=>'10.00', 'cardReference'=>'token'])
    O->>G: Charge Request with Token
    G->>O: Transaction Response
    O->>M: ResponseInterface
```

*Token Billing Flow*

Sources: [README.md:560-576]()

## Error Handling

Omnipay provides a comprehensive error handling mechanism. It distinguishes between declined transactions (where the API worked correctly but the payment was not approved) and system errors (where the API call itself failed).

```mermaid
flowchart TD
    A["Payment Request"] -->|try| B{"Gateway Processing"}
    B -->|Success| C["Handle Successful Response"]
    B -->|Redirect| D["Handle Redirect Response"]
    B -->|Failure| E["Display Error to Customer"]
    B -->|Exception| F["Exception Handler"]
    
    C -->|$response->getTransactionReference()| G["Update Order Status"]
    D -->|$response->redirect()| H["Redirect Customer"]
    E -->|$response->getMessage()| I["Show Specific Error"]
    F --> J["Log Error"]
    F --> K["Display Generic Error"]
```

*Error Handling Flow*

Sources: [README.md:513-538]()

If a transaction is unsuccessful but no exception is thrown, the error message is typically meant to be displayed to the customer. If an exception is thrown, it usually indicates a bug in the code or a communication problem with the gateway.

## Integration with HTTP Clients

Omnipay uses the PHP-HTTP library for making HTTP requests to payment gateways. The default implementation uses Guzzle, but any HTTP client implementation can be used.

```mermaid
graph TD
    A["Omnipay Library"] --> B["PHP-HTTP Interface"]
    B --> C1["Guzzle Adapter"]
    B --> C2["Buzz Adapter"]
    B --> C3["Other Adapters"]
    
    C1 --> D["HTTP Requests to Gateways"]
    C2 --> D
    C3 --> D
```

*HTTP Client Integration*

Sources: [README.md:55-57](), [README.md:75-80]()

## Development Considerations

The architecture of Omnipay allows for easy extension with new gateway implementations. Developers can create new gateway packages by implementing the required interfaces and extending the base classes.

```mermaid
graph TD
    A["AbstractGateway"] --> B["YourGateway"]
    B --> C1["authorize()"]
    B --> C2["purchase()"]
    B --> C3["createCard()"]
    
    D["ResponseInterface"] --> E["YourResponse"]
    E --> F1["isSuccessful()"]
    E --> F2["getTransactionReference()"]
    E --> F3["getMessage()"]
```

*Gateway Implementation Pattern*

Sources: [README.md:59-64]()

## System Integration Examples

Here's an example of how a merchant application would integrate with Omnipay:

```mermaid
sequenceDiagram
    participant MA as "Merchant Application"
    participant O as "Omnipay"
    participant PG as "Payment Gateway"
    
    MA->>O: Omnipay::create('Stripe')
    MA->>O: $gateway->setApiKey('abc123')
    MA->>O: $gateway->purchase(['amount' => '10.00', 'card' => $formData])
    O->>PG: HTTP API Request
    PG->>O: HTTP API Response
    O->>MA: Response Object
    
    alt Successful Payment
        MA->>MA: Process Order
    else Redirect Required
        MA->>Customer: Redirect to Payment Page
    else Payment Failed
        MA->>Customer: Display Error Message
    end
```

*Application Integration Example*

Sources: [README.md:26-45]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/OmnipayTest.php](tests/OmnipayTest.php)

</details>



This document explains the organization and structure of the Omnipay payment processing library, including its packages, dependencies, and how these components interrelate. For information about the overall system design and concepts, see [System Architecture](#1.1).

## Core Package Organization

Omnipay uses a modular approach rather than a monolithic structure, separating functionality into distinct packages that work together through well-defined interfaces.

### Package Hierarchy

```mermaid
graph TD
    A["league/omnipay<br>Metapackage"] --> B["omnipay/common<br>Core Package"]
    A --> C["php-http/discovery"]
    A --> D["php-http/guzzle7-adapter"]
    
    B --> E["Gateway Interfaces & Abstract Classes"]
    E --> F["Credit Card Processing"]
    E --> G["Response Handling"]
    
    H["Gateway Implementations<br>~70 individual packages"] --> B
```

Sources: [README.md:50-58](), [composer.json:23-28]()

### The Metapackage: league/omnipay

At the root of the Omnipay ecosystem is `league/omnipay`, which is a Composer metapackage - it contains no code but defines the dependencies required for the library to function:

```mermaid
classDiagram
    class LeagueOmnipay {
        <<metapackage>>
        +RequiresPHP: "^7.2|^8.0"
        +RequiresCommon: "^3.1"
        +RequiresDiscovery: "^1.14"
        +RequiresGuzzle7Adapter: "^1"
    }
```

Sources: [composer.json:1-45]()

This metapackage approach provides several benefits:
1. Simplifies installation by bundling core requirements
2. Allows flexibility in HTTP client selection
3. Provides a single entry point for the ecosystem

## Key Package Components

### omnipay/common

The common package serves as the foundation for the entire Omnipay ecosystem:

```mermaid
classDiagram
    class GatewayInterface {
        <<interface>>
        +authorize(array options)
        +purchase(array options)
        +capture(array options)
        +refund(array options)
        +void(array options)
        +createCard(array options)
        +acceptNotification()
    }
    
    class AbstractGateway {
        <<abstract>>
        +getDefaultParameters()
        +initialize(array parameters)
    }
    
    class ResponseInterface {
        <<interface>>
        +isSuccessful()
        +isRedirect()
        +getTransactionReference()
        +getMessage()
        +getCardReference()
    }
    
    class CreditCard {
        -number
        -expiryMonth
        -expiryYear
        -cvv
        -firstName
        -lastName
        +validate()
    }
    
    GatewayInterface <|.. AbstractGateway : implements
    AbstractGateway <|-- ConcreteGateways : extends
```

Sources: [README.md:93-95](), [README.md:330-362](), [README.md:404-425]()

The `omnipay/common` package contains:

1. **Core Interfaces**: Defines contracts like `GatewayInterface` that all gateways must implement
2. **Abstract Classes**: Provides shared functionality via `AbstractGateway`
3. **Data Objects**: `CreditCard` class for secure handling of payment card data
4. **Message Framework**: Request and response interfaces for consistent communication

### HTTP Communication Layer

Omnipay uses the PHP-HTTP library for making HTTP requests to payment gateways rather than implementing its own HTTP client:

1. Follows PSR-7 for HTTP message interfaces
2. Uses PSR-18 for HTTP client interfaces
3. Includes service discovery to find available HTTP clients

By default, the Guzzle 7 adapter is included, but developers can substitute any PSR-18 compatible client.

Sources: [README.md:55-57](), [composer.json:23-28]()

## Gateway Implementation Structure

### Independent Gateway Packages

Each payment gateway is implemented as a separate package that depends on `omnipay/common`:

```mermaid
graph TD
    A["Merchant Application"] --> B["league/omnipay"]
    A --> C["omnipay/stripe"]
    A --> D["omnipay/paypal"]
    
    B --> E["omnipay/common"]
    C --> E
    D --> E
    
    C --> F["StripeGateway"]
    D --> G["PayPalExpressGateway"]
    D --> H["PayPalProGateway"]
    
    F --> I["AbstractGateway"]
    G --> I
    H --> I
    
    I --> J["GatewayInterface"]
```

Sources: [README.md:95-294]()

### Package Naming Conventions

Omnipay uses standardized naming conventions:

| Type | Naming Convention | Example |
|------|-------------------|---------|
| Official | omnipay/gateway-name | omnipay/stripe |
| Third-party | vendor/omnipay-gateway-name | dilab/omnipay-ipay88 |

This convention ensures clear ownership and easy discovery while preventing naming conflicts.

Sources: [README.md:59-65]()

### Gateway Implementation Types

Omnipay supports multiple types of gateways through a unified interface:

1. **On-site gateways**: Process payments directly on the merchant site (e.g., Stripe, PayPal Pro)
2. **Off-site gateways**: Redirect to external payment pages (e.g., PayPal Express)
3. **Hybrid gateways**: Support both direct processing and redirection (e.g., Sage Pay)

Sources: [README.md:318-327]()

## Installation Options

The package structure allows for flexible installation:

### Standard Installation

```
composer require league/omnipay:^3 omnipay/paypal
```

This installs the metapackage with its default dependencies plus the specific gateway package needed.

### Alternative HTTP Client

```
composer require omnipay/common:^3 omnipay/paypal php-http/buzz-adapter
```

This approach installs only the core package with a specific gateway and an alternative HTTP adapter.

Sources: [README.md:67-80]()

## Development and Testing Infrastructure

Omnipay includes a standardized testing framework for gateway implementations:

```mermaid
graph TD
    A["Gateway Package"] --> B["omnipay/tests<br>Testing Framework"]
    B --> C["StandardTestCase"]
    B --> D["MockHttpClient"]
    B --> E["GatewayTestCase"]
    
    F["CI Pipeline"] --> G["PHP Versions<br>7.3 through 8.3"]
    F --> H["Dependency Variations<br>prefer-lowest, prefer-stable"]
```

Sources: [composer.json:29-31](), [phpunit.xml.dist:1-24](), [.github/workflows/run-tests.yml:1-44]()

The `omnipay/tests` package includes standard test cases and utilities that gateway implementations can use to ensure compliance with the Omnipay interface specifications. This standardized approach ensures consistent behavior across all implementations.

## Version Compatibility

The package structure was revised in Omnipay v3, with notable changes:

- Package name changed from `omnipay/omnipay` to `league/omnipay`
- HTTP client abstraction introduced using PHP-HTTP
- Greater flexibility in HTTP client selection

Gateways must be explicitly upgraded to support v3 of the common package.

Sources: [README.md:82-89]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [README.md](README.md)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/OmnipayTest.php](tests/OmnipayTest.php)

</details>



This document provides instructions for installing and configuring Omnipay, a payment processing library for PHP. It covers the necessary steps to add Omnipay to your project and perform basic setup. For detailed usage patterns and examples, see [Basic Usage](#2.1).

## What is Omnipay?

Omnipay is a payment processing library that provides a consistent API for interacting with various payment gateways. It abstracts away the differences between payment processors, allowing developers to switch between them with minimal code changes.

```mermaid
flowchart TD
    A["Merchant Application"] --> B["Omnipay Library"]
    B --> |"GatewayInterface"| C1["On-site Gateway<br>Implementations"]
    B --> |"GatewayInterface"| C2["Off-site Gateway<br>Implementations"]
    C1 --> D1["Payment Gateway APIs<br>Stripe, PayPal Pro, etc."]
    C2 --> D2["Customer Redirects<br>PayPal Express, etc."]
```

Sources: [README.md:9-12](), [README.md:46-48]()

## System Requirements

Before installing Omnipay, ensure your environment meets the following requirements:

| Requirement | Version |
|-------------|---------|
| PHP | 7.2+ or 8.0+ |
| Composer | Latest version recommended |

Sources: [composer.json:23-27]()

## Installation

Omnipay is installed via Composer. There are two main approaches for installation, depending on your needs:

### Standard Installation

For most use cases, you should require `league/omnipay` and the specific gateway you intend to use:

```bash
composer require league/omnipay:^3 omnipay/paypal
```

This will install the core Omnipay package along with Guzzle as the HTTP client and the PayPal gateway implementation.

### Custom HTTP Client Installation

If you prefer to use a different HTTP client:

```bash
composer require omnipay/common:^3 omnipay/paypal php-http/buzz-adapter
```

This approach allows you to specify which `php-http/client-implementation` you want to use.

Sources: [README.md:67-80](), [composer.json:23-27]()

## Package Structure

```mermaid
graph TD
    A["league/omnipay<br>Metapackage"] --> B["omnipay/common v3.1+"]
    A --> C["php-http/discovery v1.14+"]
    A --> D["php-http/guzzle7-adapter v1+"]
    
    B --> E["Gateway Interfaces"]
    B --> F["Credit Card Processing"]
    B --> G["Response Handling"]
    
    H["Gateway Implementations<br>~70 individual packages"] --> B
```

Sources: [README.md:50-57](), [composer.json:23-27]()

## Basic Gateway Setup

After installation, you can create and configure a gateway instance:

```php
use Omnipay\Omnipay;

// Create a gateway instance
$gateway = Omnipay::create('PayPal_Express');

// Configure the gateway
$gateway->setUsername('your-username');
$gateway->setPassword('your-password');
$gateway->setTestMode(true); // Use sandbox/test environment
```

All gateways implement the `GatewayInterface`, which provides a consistent set of methods across different providers. You can check which configuration options are available for a specific gateway by calling:

```php
$settings = $gateway->getDefaultParameters();
```

Sources: [README.md:296-316]()

## Gateway Types

Omnipay supports different types of payment gateways:

1. **On-site gateways** - Customer enters credit card details on your site
2. **Off-site gateways** - Customer is redirected to the payment gateway's site
3. **Hybrid gateways** - Support both on-site processing and redirection for 3D Secure payments

```mermaid
sequenceDiagram
    participant M as "Merchant App"
    participant O as "Omnipay"
    participant G as "Payment Gateway"
    participant C as "Customer"
    
    Note over M,G: On-site Gateway Flow
    M->>O: $gateway->purchase(['amount'=>'10.00', 'card'=>$card])
    O->>G: API Request
    G->>O: API Response
    O->>M: ResponseInterface
    
    Note over M,C: Off-site Gateway Flow
    M->>O: $gateway->purchase(['amount'=>'10.00', 'returnUrl'=>'...'])
    O->>G: Initial Request
    G->>O: Redirect Information
    O->>M: RedirectResponse
    M->>C: Redirect to Gateway
    C->>G: Complete Payment
    C->>M: Return to Merchant Site
    M->>O: $gateway->completePurchase()
    O->>G: Verification Request
    G->>O: Confirmation
    O->>M: ResponseInterface
```

Sources: [README.md:318-326]()

## Available Gateways

Omnipay supports a wide range of payment gateways, each implemented as a separate package. Some of the popular gateways include:

- PayPal (Express and Pro)
- Stripe
- Authorize.Net
- Braintree
- Mollie
- WorldPay
- SagePay
- Many more...

For a complete list of available gateways, see the README file in the GitHub repository.

Sources: [README.md:92-294]()

## Next Steps

After installing and configuring Omnipay, you can proceed to:

1. Learn about basic usage patterns for processing payments - See [Basic Usage](#2.1)
2. Understand how to handle credit card information securely - See [Credit Card Handling](#3.2)
3. Learn how to process gateway responses - See [Response Processing](#3.3)

## Troubleshooting

If you encounter issues with installation or setup:

1. Ensure you have the correct PHP version installed
2. Verify that Composer is properly configured
3. Check that you've specified the correct gateway name when creating an instance
4. Consult the gateway-specific documentation for required parameters

Sources: [README.md:67-90](), [.github/workflows/run-tests.yml:15-43]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a practical guide to getting started with Omnipay, demonstrating the core usage patterns with examples. It covers how to create gateway instances, process payments, and handle responses. For installation instructions, see [Getting Started](#2) and for more advanced topics like token billing and notifications, see [Advanced Usage](#4).

## Gateway Initialization

The first step in using Omnipay is to create and configure a payment gateway. Omnipay uses a factory pattern to instantiate gateways.

```php
use Omnipay\Omnipay;

// Create a gateway instance
$gateway = Omnipay::create('Stripe');

// Set gateway credentials and options
$gateway->setApiKey('your-api-key');
```

You can discover available settings for a specific gateway by calling `getDefaultParameters()`:

```php
$settings = $gateway->getDefaultParameters();
// Returns an array of available settings and their default values
```

Sources: [README.md:296-317]()

## Basic Payment Flow

Omnipay provides a consistent workflow for processing payments regardless of the gateway used.

```mermaid
sequenceDiagram
    participant M as "Merchant Application"
    participant O as "Omnipay Library"
    participant G as "Payment Gateway"
    participant C as "Customer Browser"
    
    M->>O: "Create gateway instance"
    O-->>M: "Return configured gateway"
    M->>O: "Process payment request (purchase/authorize)"
    O->>G: "Send API request to gateway"
    
    alt On-site Gateway
        G-->>O: "Return transaction result"
        O-->>M: "Return ResponseInterface"
    else Off-site Gateway
        G-->>O: "Return redirect information"
        O-->>M: "Return RedirectResponseInterface"
        M->>C: "Redirect customer"
        C->>G: "Customer completes payment"
        C->>M: "Return to merchant site"
        M->>O: "Complete transaction (completePurchase)"
        O->>G: "Verify transaction status"
        G-->>O: "Confirm transaction result"
        O-->>M: "Return ResponseInterface"
    end
```

Sources: [README.md:26-45](), [README.md:404-457]()

## Processing Payments

### On-site Payments

For on-site payments, where card details are collected on your website:

```php
// Create credit card object from form data
$formData = [
    'number' => '4242424242424242', 
    'expiryMonth' => '6', 
    'expiryYear' => '2030', 
    'cvv' => '123'
];

// Process a purchase
$response = $gateway->purchase([
    'amount' => '10.00', 
    'currency' => 'USD', 
    'card' => $formData
])->send();
```

### Off-site Payments

For off-site payments, where customers are redirected to the payment gateway:

```php
// Process a purchase with redirection
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'returnUrl' => 'https://example.com/return',
    'cancelUrl' => 'https://example.com/cancel'
])->send();

// Check if redirection is required
if ($response->isRedirect()) {
    // Redirect the customer to the gateway
    $response->redirect();
}
```

Sources: [README.md:26-45](), [README.md:404-457]()

## Gateway Configuration and Parameters

```mermaid
classDiagram
    class "Omnipay" {
        +create(string gatewayName)
        +getFactory()
    }
    
    class "GatewayInterface" {
        <<interface>>
        +authorize(array options)
        +purchase(array options)
        +capture(array options)
        +refund(array options)
        +void(array options)
    }
    
    class "AbstractGateway" {
        <<abstract>>
        +getDefaultParameters()
        +initialize(array parameters)
        +createRequest()
    }
    
    class "ConcreteGateway" {
        -apiKey
        -testMode
        +setApiKey(string key)
        +setTestMode(bool mode)
    }
    
    class "RequestInterface" {
        <<interface>>
        +getData()
        +send()
    }
    
    "Omnipay" --> "GatewayInterface" : creates
    "GatewayInterface" <|-- "AbstractGateway" : implements
    "AbstractGateway" <|-- "ConcreteGateway" : extends
    "ConcreteGateway" --> "RequestInterface" : creates
```

Each gateway has its own configuration requirements. Common parameters include:

| Parameter Type | Description | Example |
|----------------|-------------|---------|
| Gateway Settings | Configuration values set directly on the gateway | `$gateway->setApiKey('xyz')` |
| Transaction Options | Parameters specific to the current transaction | `'amount' => '10.00', 'currency' => 'USD'` |
| Card Information | Customer payment details | `'card' => $card` |

Sources: [README.md:296-317](), [README.md:404-457]()

## Handling Responses

All Omnipay methods return a response object implementing `ResponseInterface`. There are two main response types:

1. **Standard response** - for successful or failed payments
2. **Redirect response** - when the customer needs to be redirected to the gateway site

### Response Handling

```php
// Process a payment and check the response
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'card' => $card
])->send();

if ($response->isSuccessful()) {
    // Payment was successful, store the transaction reference
    $transactionReference = $response->getTransactionReference();
    // Update your database, notify the customer, etc.
} elseif ($response->isRedirect()) {
    // Redirect the customer to complete payment
    $response->redirect();
} else {
    // Payment failed
    $errorMessage = $response->getMessage();
    // Display error to customer
}
```

### Key Response Methods

| Method | Description |
|--------|-------------|
| `isSuccessful()` | Returns true if the payment was successful |
| `isRedirect()` | Returns true if customer needs to be redirected |
| `getTransactionReference()` | Returns reference generated by the payment gateway |
| `getMessage()` | Returns message from the payment gateway |
| `getRedirectUrl()` | Returns URL to redirect to (for redirect responses) |
| `getRedirectData()` | Returns data needed for redirect (for form redirects) |

Sources: [README.md:459-512]()

## Error Handling

It's important to implement proper error handling in your payment code:

```php
try {
    $response = $gateway->purchase([
        'amount' => '10.00',
        'card' => $card
    ])->send();
    
    if ($response->isSuccessful()) {
        // Process successful payment
    } elseif ($response->isRedirect()) {
        $response->redirect();
    } else {
        // Display error to customer
        echo $response->getMessage();
    }
} catch (\Exception $e) {
    // Handle unexpected errors
    // Log the error and display a generic message
    echo 'Sorry, there was an error processing your payment.';
}
```

Sources: [README.md:513-538]()

## Common Gateway Operations

Omnipay supports these standard operations across most gateways:

```mermaid
flowchart LR
    A["Payment Workflow"] --> B["authorize()"]
    A --> C["purchase()"]
    B --> D["capture()"]
    
    E["Completion Flow"] --> F["completeAuthorize()"]
    E --> G["completePurchase()"]
    
    H["Post-Payment"] --> I["refund()"]
    H --> J["void()"]
    
    K["Card Management"] --> L["createCard()"]
```

| Method | Description | Common Parameters |
|--------|-------------|-------------------|
| `authorize()` | Authorize amount on card without capturing | amount, card, currency, transactionId |
| `purchase()` | Authorize and capture immediately | amount, card, currency, transactionId |
| `capture()` | Capture previously authorized amount | amount, transactionReference |
| `refund()` | Refund a processed transaction | amount, transactionReference |
| `void()` | Void/cancel a transaction | transactionReference |
| `createCard()` | Store card for future use | card |

### Test Mode

Most gateways provide a test environment for development:

```php
// Enable test mode
$gateway->setTestMode(true);

// Some gateways use different terminology
if (method_exists($gateway, 'setDeveloperMode')) {
    $gateway->setDeveloperMode(true);
}
```

Sources: [README.md:404-426](), [README.md:539-557]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page introduces the fundamental concepts that developers need to understand to use Omnipay effectively. It covers the core architecture, gateway types, payment flows, and key interfaces that make up the payment processing library. For specific implementation details, see the related pages on [Gateways](#3.1), [Credit Card Handling](#3.2), and [Response Processing](#3.3).

## Architectural Overview

Omnipay is designed with a consistent, unified API that abstracts away the differences between various payment gateways. The library follows a clear component architecture that allows developers to work with many different payment providers using the same code patterns.

```mermaid
classDiagram
    class Omnipay {
        +create(string gatewayName)
        +getFactory()
        +setFactory(GatewayFactory factory)
    }
    
    class GatewayInterface {
        <<interface>>
        +authorize(array options)
        +purchase(array options)
        +capture(array options)
        +refund(array options)
        +void(array options)
        +createCard(array options)
        +acceptNotification()
    }
    
    class AbstractGateway {
        <<abstract>>
        +getDefaultParameters()
        +initialize(array parameters)
        +createRequest(string class, array parameters)
    }
    
    class RequestInterface {
        <<interface>>
        +getData()
        +send()
    }
    
    class ResponseInterface {
        <<interface>>
        +isSuccessful()
        +isRedirect()
        +getTransactionReference()
        +getMessage()
        +getCardReference()
    }
    
    class CreditCard {
        +validate()
        +getNumber()
        +getExpiryMonth()
        +getExpiryYear()
        +getCvv()
        +getBillingDetails()
        +getShippingDetails()
    }
    
    Omnipay --> GatewayInterface : "creates"
    GatewayInterface <|-- AbstractGateway : "implements"
    AbstractGateway <|-- "ConcreteGateway" : "extends"
    GatewayInterface --> RequestInterface : "returns"
    RequestInterface --> ResponseInterface : "returns when sent"
    RequestInterface ..> CreditCard : "uses"
```

Sources: [README.md:93-96](), [README.md:404-426]()

## Gateway Types

Omnipay supports three main types of payment gateways:

```mermaid
flowchart TD
    A["Payment Gateway Types"] --> B["On-site Gateways"]
    A --> C["Off-site Gateways"]
    A --> D["Hybrid Gateways"]
    
    B --> B1["Customer enters payment details on merchant site"]
    B --> B2["Examples: Stripe, PayPal Pro, Authorize.Net"]
    
    C --> C1["Customer redirected to gateway site for payment"]
    C --> C2["Examples: PayPal Express, Mollie, 2Checkout"]
    
    D --> D1["Card details collected on merchant site"]
    D --> D2["Possible redirect for 3D Secure authentication"]
    D --> D3["Example: Sage Pay Direct"]
```

1. **On-site Gateways (Merchant-hosted)** - The customer enters credit card details directly on your website, which are then sent to the gateway behind the scenes.

2. **Off-site Gateways (Gateway-hosted)** - The customer is redirected to the payment gateway's website to complete payment, then returned to your site afterward.

3. **Hybrid Gateways** - These use elements of both approaches, typically collecting card details on your site but potentially redirecting for additional authentication.

Sources: [README.md:320-326]()

## Payment Processing Flow

The payment processing flow varies depending on the gateway type:

```mermaid
sequenceDiagram
    participant Customer
    participant Merchant as "Merchant Application"
    participant Omnipay as "Omnipay Library"
    participant Gateway as "Payment Gateway"
    
    note over Customer,Gateway: On-site Gateway Flow
    
    Customer->>Merchant: Enter card details
    Merchant->>Omnipay: gateway->purchase(options)
    Omnipay->>Gateway: API Request
    Gateway->>Omnipay: Response
    Omnipay->>Merchant: ResponseInterface
    Merchant->>Customer: Display result
    
    note over Customer,Gateway: Off-site Gateway Flow
    
    Customer->>Merchant: Initiate payment
    Merchant->>Omnipay: gateway->purchase(options)
    Omnipay->>Gateway: Initial Request
    Gateway->>Omnipay: Redirect Information
    Omnipay->>Merchant: RedirectResponse
    Merchant->>Customer: Redirect instruction
    Customer->>Gateway: Complete payment on gateway site
    Gateway->>Customer: Redirect back to merchant
    Customer->>Merchant: Return to merchant site
    Merchant->>Omnipay: gateway->completePurchase(options)
    Omnipay->>Gateway: Verification Request
    Gateway->>Omnipay: Confirmation
    Omnipay->>Merchant: ResponseInterface
    Merchant->>Customer: Display result
```

Sources: [README.md:436-451](), [README.md:490-504]()

## Core Interfaces and Classes

### Gateway Interface

All payment gateways implement `GatewayInterface`, which defines standard methods for payment operations:

| Method | Description |
|--------|-------------|
| `authorize()` | Reserve funds on a card without capturing |
| `completeAuthorize()` | Complete an authorization after redirect |
| `capture()` | Capture previously authorized funds |
| `purchase()` | Authorize and capture funds immediately |
| `completePurchase()` | Complete a purchase after redirect |
| `refund()` | Refund a previous transaction |
| `void()` | Cancel a transaction before settlement |
| `createCard()` | Store a card for future payments |
| `acceptNotification()` | Handle gateway notifications (webhooks) |

Each method (except `acceptNotification()`) takes an `$options` array with payment parameters and returns a request object.

Sources: [README.md:404-425]()

### Request and Response Objects

When you call a gateway method, it returns a request object implementing `RequestInterface`. When you send this request, it returns a response object implementing `ResponseInterface`.

#### Response Interface Methods

| Method | Purpose |
|--------|---------|
| `isSuccessful()` | Was the transaction successful? |
| `isRedirect()` | Does the customer need to be redirected? |
| `getTransactionReference()` | Get the gateway's transaction ID |
| `getMessage()` | Get any message from the gateway |
| `getCardReference()` | Get card storage reference (if applicable) |

Sources: [README.md:458-482]()

### Credit Card Object

The `CreditCard` object provides a secure way to handle payment card details:

```mermaid
classDiagram
    class CreditCard {
        -firstName
        -lastName
        -number
        -expiryMonth
        -expiryYear
        -cvv
        -issueNumber
        -billingAddress1
        -billingCity
        -billingCountry
        -shippingAddress1
        -shippingCity
        -shippingCountry
        -email
        +validate()
        +getNumber()
        +setNumber(string number)
        +getExpiryMonth()
        +getCvv()
        +getBillingCountry()
        +getShippingAddress1()
    }
```

The object supports many properties organized into logical groups:

| Property Group | Examples |
|----------------|---------|
| Card Details | number, expiryMonth, expiryYear, cvv |
| Cardholder Details | firstName, lastName, email |
| Billing Address | billingAddress1, billingCity, billingCountry |
| Shipping Address | shippingAddress1, shippingCity, shippingCountry |

Sources: [README.md:330-385]()

## Common Usage Patterns

### Creating a Gateway

```php
use Omnipay\Omnipay;

// Create a gateway instance
$gateway = Omnipay::create('Stripe');

// Configure the gateway
$gateway->setApiKey('your-secret-key');
```

Sources: [README.md:296-304]()

### Processing an On-site Payment

```php
// Process the payment
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'card' => [
        'number' => '4242424242424242',
        'expiryMonth' => '6',
        'expiryYear' => '2023',
        'cvv' => '123',
    ],
])->send();

if ($response->isSuccessful()) {
    // Payment was successful
    $transactionReference = $response->getTransactionReference();
} else {
    // Payment failed
    $errorMessage = $response->getMessage();
}
```

Sources: [README.md:26-44]()

### Processing an Off-site Payment

```php
// Initiate the payment
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'returnUrl' => 'https://www.example.com/return',
    'cancelUrl' => 'https://www.example.com/cancel',
])->send();

if ($response->isRedirect()) {
    // Redirect the customer
    $response->redirect();
}

// When the customer returns to your site
$response = $gateway->completePurchase([
    'amount' => '10.00',
    'currency' => 'USD',
])->send();

if ($response->isSuccessful()) {
    // Payment was successful
} else {
    // Payment failed
}
```

Sources: [README.md:490-504](), [README.md:448-451]()

## Token Billing

Token billing allows you to securely store a customer's card with the gateway and charge it in the future without handling the sensitive card details again:

```mermaid
sequenceDiagram
    participant Merchant as "Merchant Application"
    participant Omnipay as "Omnipay Library"
    participant Gateway as "Payment Gateway"
    
    note over Merchant,Gateway: Initial Card Storage
    
    Merchant->>Omnipay: gateway->createCard(cardDetails)
    Omnipay->>Gateway: Store Card Request
    Gateway->>Omnipay: Card Storage Response
    Omnipay->>Merchant: Response with cardReference
    Merchant->>Merchant: Store cardReference
    
    note over Merchant,Gateway: Later Billing
    
    Merchant->>Omnipay: gateway->purchase(amount, cardReference)
    Omnipay->>Gateway: Charge Request with Token
    Gateway->>Omnipay: Transaction Response
    Omnipay->>Merchant: ResponseInterface
```

Sources: [README.md:559-576]()

## Error Handling

Proper error handling is crucial for payment processing. Omnipay distinguishes between:

1. **Failed payments** where the API worked but the payment was declined
2. **System errors** where something went wrong with the API communication

```php
try {
    $response = $gateway->purchase(['amount' => '10.00', 'card' => $card])->send();
    
    if ($response->isSuccessful()) {
        // Payment completed successfully
    } elseif ($response->isRedirect()) {
        // Redirect to offsite payment gateway
        $response->redirect();
    } else {
        // Payment failed - display message to customer
        echo $response->getMessage();
    }
} catch (\Exception $e) {
    // System error - log exception and display generic message
    error_log($e->getMessage());
    echo 'Sorry, there was an error processing your payment.';
}
```

Sources: [README.md:514-538]()

## Notifications

Some gateways send server-to-server notifications about payment status changes:

```php
// Handle an incoming notification (webhook)
$notification = $gateway->acceptNotification();

// Get notification details
$transactionReference = $notification->getTransactionReference();
$status = $notification->getTransactionStatus();

// Update your database based on the status
```

Sources: [README.md:587-605]()

## Test Mode and Development

Most gateways support a test mode for development and testing:

```php
// Enable test mode
$gateway->setTestMode(true);

// Some gateways use developerMode instead
if (method_exists($gateway, 'setDeveloperMode')) {
    $gateway->setDeveloperMode(true);
} else {
    $gateway->setTestMode(true);
}
```

Sources: [README.md:540-557]()

For more detailed information on specific aspects of Omnipay, see the specialized pages on [Gateways](#3.1), [Credit Card Handling](#3.2), [Response Processing](#3.3), and [Token Billing](#3.4).

---

# Page: Gateways

# Gateways

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a detailed explanation of payment gateways in the Omnipay library, including their types, interfaces, and implementation details. It explains how gateways are structured, configured, and used within the payment processing flow. For information about handling credit card data specifically, see [Credit Card Handling](#3.2), and for processing responses from gateways, see [Response Processing](#3.3).

## Gateway Concept

In Omnipay, a gateway represents a connection to a payment service provider. Each gateway provides a consistent interface for performing payment operations regardless of the underlying provider's API differences. This abstraction allows developers to switch between payment providers with minimal code changes.

```mermaid
graph TD
    A["Merchant Application"] --> B["Omnipay Library"]
    B --> C["GatewayInterface"]
    C --> D1["On-site Gateways"]
    C --> D2["Off-site Gateways"]
    C --> D3["Hybrid Gateways"]
    
    D1 --> E1["Stripe, PayPal Pro, etc."]
    D2 --> E2["PayPal Express, etc."]
    D3 --> E3["SagePay, etc."]
    
    C -.-> F["Payment Provider APIs"]
```

**Gateway Classifications Diagram**

Sources: [README.md:319-327]()

## Gateway Types

Omnipay categorizes payment gateways into three main types based on how they handle the payment process:

| Gateway Type | Description | Examples |
|--------------|-------------|----------|
| On-site (Merchant-hosted) | Customer enters credit card details directly on the merchant's website | Stripe, PayPal Pro, Authorize.Net |
| Off-site | Customer is redirected to the payment provider's website to complete payment | PayPal Express, Mollie |
| Hybrid | Combines aspects of both; may collect details on-site but redirect for authentication | SagePay, some 3D Secure implementations |

The distinction between these types is primarily in the user experience and security responsibility, not in the Omnipay API which remains consistent regardless of gateway type.

```mermaid
sequenceDiagram
    participant Customer as "Customer"
    participant Merchant as "Merchant Site"
    participant Omnipay as "Omnipay"
    participant Gateway as "Payment Gateway"
    
    Note over Customer,Gateway: On-site Gateway Flow
    Customer->>Merchant: Enter card details
    Merchant->>Omnipay: $gateway->purchase(array('amount' => '10.00', 'card' => $card))
    Omnipay->>Gateway: API Request
    Gateway->>Omnipay: API Response
    Omnipay->>Merchant: ResponseInterface
    
    Note over Customer,Gateway: Off-site Gateway Flow
    Customer->>Merchant: Checkout
    Merchant->>Omnipay: $gateway->purchase(array('amount' => '10.00', 'returnUrl' => '...'))
    Omnipay->>Gateway: Initial Request
    Gateway->>Omnipay: Redirect Information
    Omnipay->>Merchant: RedirectResponse
    Merchant->>Customer: Redirect to Gateway
    Customer->>Gateway: Complete Payment on Gateway Site
    Customer->>Merchant: Return to Merchant Site
    Merchant->>Omnipay: $gateway->completePurchase()
    Omnipay->>Gateway: Verification Request
    Gateway->>Omnipay: Confirmation
    Omnipay->>Merchant: ResponseInterface
```

**Payment Flow Comparison Diagram**

Sources: [README.md:319-327](), [README.md:404-425]()

## Gateway Interface and Implementation

All payment gateways in Omnipay must implement the `GatewayInterface`, which defines a standard set of methods for payment operations. Most gateways extend the `AbstractGateway` class which provides common functionality.

```mermaid
classDiagram
    class GatewayInterface {
        <<interface>>
        +authorize(array options)
        +completeAuthorize(array options)
        +capture(array options)
        +purchase(array options)
        +completePurchase(array options)
        +refund(array options)
        +void(array options)
        +createCard(array options)
        +acceptNotification()
        +getDefaultParameters()
    }
    
    class AbstractGateway {
        <<abstract>>
        +getDefaultParameters()
        +initialize(array parameters)
        +getParameters()
        +setParameter(string, mixed)
        +getParameter(string)
        +createRequest(string class, array parameters)
    }
    
    GatewayInterface <|-- AbstractGateway : implements
    AbstractGateway <|-- StripeGateway : extends
    AbstractGateway <|-- PayPalExpressGateway : extends
    AbstractGateway <|-- AuthorizeNetGateway : extends
```

**Gateway Class Hierarchy Diagram**

Sources: [README.md:93-94](), [README.md:404-425]()

## Gateway Methods

The `GatewayInterface` defines several key methods that all gateways should implement (though not all gateways support all operations):

| Method | Description | Required Parameters |
|--------|-------------|---------------------|
| `authorize()` | Authorize an amount on the customer's card | amount, card/cardReference |
| `completeAuthorize()` | Handle return from off-site gateways after authorization | transactionId |
| `capture()` | Capture an amount you have previously authorized | amount, transactionReference |
| `purchase()` | Authorize and immediately capture an amount | amount, card/cardReference |
| `completePurchase()` | Handle return from off-site gateways after purchase | transactionId |
| `refund()` | Refund an already processed transaction | amount, transactionReference |
| `void()` | Cancel a transaction before it's settled | transactionReference |
| `createCard()` | Store card details for future use | card |
| `acceptNotification()` | Handle asynchronous notifications from gateways | none - accesses request data |

These methods accept an `$options` array with parameters that vary by gateway and operation. Common parameters include:

- `card` - A `CreditCard` object with payment details
- `cardReference` - A token for previously stored card details
- `amount` - The payment amount
- `currency` - The payment currency code
- `transactionId` - Your reference for the transaction
- `transactionReference` - The gateway's reference for the transaction
- `returnUrl` - URL for the gateway to return to after off-site payment
- `cancelUrl` - URL for the gateway to return to if payment is cancelled

Sources: [README.md:404-425](), [README.md:426-436]()

## Using Gateways

### Creating Gateway Instances

Gateways are created using the `Omnipay` factory class:

```php
use Omnipay\Omnipay;

$gateway = Omnipay::create('Stripe');
```

This creates an instance of the specified gateway class. The gateway name is case-insensitive and can include underscores or spaces.

Sources: [README.md:296-304]()

### Configuring Gateways

After creating a gateway instance, you need to configure it with your account details and preferences:

```php
$gateway->setApiKey('your-api-key');
$gateway->setTestMode(true);
```

You can query a gateway for its available settings:

```php
$settings = $gateway->getDefaultParameters();
```

Which returns an array describing the available parameters, their types, and default values.

Sources: [README.md:305-316]()

### Test Mode and Developer Mode

Most gateways support a test mode for development and testing:

```php
if ($isDevelopmentEnvironment) {
    if (method_exists($gateway, 'setDeveloperMode')) {
        $gateway->setDeveloperMode(true);
    } else {
        $gateway->setTestMode(true);
    }
}
```

Sources: [README.md:540-556]()

## Payment Flows in Detail

### On-site Gateway Flow

```mermaid
sequenceDiagram
    participant Customer as "Customer"
    participant Merchant as "Merchant Application"
    participant GatewayClass as "Gateway Class<br>(e.g., StripeGateway)"
    participant Request as "Request Object"
    participant API as "Payment Provider API"
    
    Customer->>Merchant: Submit payment form
    Merchant->>GatewayClass: $gateway->purchase(array('amount' => '10.00', 'card' => $card))
    GatewayClass->>Request: createRequest('PurchaseRequest', parameters)
    Request->>API: send()
    API->>Request: Response data
    Request->>GatewayClass: Response object
    GatewayClass->>Merchant: isSuccessful() = true
    Merchant->>Customer: Display confirmation
```

**On-site Payment Processing Sequence**

Sources: [README.md:26-45](), [README.md:404-425]()

### Off-site Gateway Flow

```mermaid
sequenceDiagram
    participant Customer as "Customer"
    participant Merchant as "Merchant Application"
    participant GatewayClass as "Gateway Class<br>(e.g., PayPalExpressGateway)"
    participant Request as "Request Object"
    participant API as "Payment Provider API"
    participant GatewayUI as "Gateway Payment Page"
    
    Customer->>Merchant: Initiate checkout
    Merchant->>GatewayClass: $gateway->purchase(array('amount' => '10.00', 'returnUrl' => '...'))
    GatewayClass->>Request: createRequest('PurchaseRequest', parameters)
    Request->>API: send()
    API->>Request: Redirect information
    Request->>GatewayClass: RedirectResponse object
    GatewayClass->>Merchant: isRedirect() = true
    Merchant->>Customer: Redirect browser
    Customer->>GatewayUI: Complete payment on gateway site
    GatewayUI->>Customer: Redirect back to returnUrl
    Customer->>Merchant: Return to merchant site
    Merchant->>GatewayClass: $gateway->completePurchase(array('transactionId' => '...'))
    GatewayClass->>API: Verification request
    API->>GatewayClass: Confirmation
    GatewayClass->>Merchant: ResponseInterface
    Merchant->>Customer: Display confirmation
```

**Off-site Payment Processing Sequence**

Sources: [README.md:404-425](), [README.md:460-512]()

### Token Billing Flow

```mermaid
sequenceDiagram
    participant Customer as "Customer"
    participant Merchant as "Merchant Application"
    participant GatewayClass as "Gateway Class"
    participant API as "Payment Provider API"
    
    Customer->>Merchant: Submit payment form (first time)
    Merchant->>GatewayClass: $gateway->createCard(array('card' => $card))
    GatewayClass->>API: Store card request
    API->>GatewayClass: Card storage response with token
    GatewayClass->>Merchant: Response with cardReference
    Merchant->>Merchant: Store cardReference in database
    
    Note over Customer,API: Later (recurring billing)
    
    Merchant->>GatewayClass: $gateway->purchase(array('amount' => '10.00', 'cardReference' => $storedRef))
    GatewayClass->>API: Charge request with token
    API->>GatewayClass: Transaction response
    GatewayClass->>Merchant: ResponseInterface
    Merchant->>Customer: Notify of billing
```

**Token Billing Sequence**

Sources: [README.md:559-576]()

## Available Gateways

Omnipay has a rich ecosystem of gateway implementations. As of the current version, over 100 different payment gateways are supported through official and third-party packages.

Some of the most commonly used gateways include:

| Gateway | Package Name | Description |
|---------|--------------|-------------|
| Stripe | omnipay/stripe | Popular payment processor with comprehensive API |
| PayPal | omnipay/paypal | Includes Express Checkout, Pro, and REST integrations |
| Authorize.Net | omnipay/authorizenet | Established payment gateway with various integration options |
| Mollie | omnipay/mollie | Popular European payment service provider |
| SagePay | omnipay/sagepay | UK payment gateway with multiple integration methods |
| Braintree | omnipay/braintree | PayPal-owned gateway with advanced features |

For a complete list of available gateways and their support status, refer to the Omnipay documentation.

Sources: [README.md:91-294]()

## Creating and Using a Gateway

To use a gateway, follow these general steps:

1. Install the required package
2. Create the gateway instance
3. Configure gateway settings
4. Execute the desired payment operation
5. Handle the response

Example:

```php
// Create gateway instance
$gateway = Omnipay::create('Stripe');
$gateway->setApiKey('your-api-key');

// Execute payment operation
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'card' => $card,
    'description' => 'Test Purchase',
    'returnUrl' => 'https://example.com/return'
])->send();

// Handle response
if ($response->isSuccessful()) {
    // Payment was successful
    $transactionReference = $response->getTransactionReference();
} elseif ($response->isRedirect()) {
    // Redirect to offsite payment gateway
    $response->redirect();
} else {
    // Payment failed
    echo $response->getMessage();
}
```

Sources: [README.md:26-45](), [README.md:296-304](), [README.md:514-538]()

This approach provides a consistent, predictable way to integrate with payment gateways, regardless of their underlying implementation details.

---

# Page: Credit Card Handling

# Credit Card Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how credit card information is processed and secured within the Omnipay payment processing library. It covers the `CreditCard` object's structure, validation mechanisms, and integration with payment gateways. For information about token billing and storing card references for future use, see [Token Billing](#3.4).

## Overview

Omnipay provides a structured approach to handling sensitive credit card data through a dedicated `CreditCard` class. This object serves as a container for payment details with built-in validation, allowing for secure data handling across different payment gateways.

```mermaid
flowchart TD
    A["User Form Input"] --> B["CreditCard Object"]
    B --> C{"Validation"}
    C -->|"Valid"| D["Payment Gateway"]
    C -->|"Invalid"| E["InvalidCreditCardException"]
    D --> F["Payment Processing"]
    
    style A stroke-width:1px
    style B stroke-width:2px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
```

Sources: [README.md:330-401]()

## The CreditCard Object

The `CreditCard` class is a central component in Omnipay's architecture, providing a standardized interface for handling payment information across all supported gateways.

### Structure and Fields

The `CreditCard` object contains fields for both card details and billing/shipping information:

```mermaid
classDiagram
    class CreditCard {
        +firstName: string
        +lastName: string
        +number: string
        +expiryMonth: string
        +expiryYear: string
        +startMonth: string
        +startYear: string
        +cvv: string
        +issueNumber: string
        +type: string
        +billingAddress1: string
        +billingAddress2: string
        +billingCity: string
        +billingPostcode: string
        +billingState: string
        +billingCountry: string
        +billingPhone: string
        +shippingAddress1: string
        +shippingAddress2: string
        +shippingCity: string
        +shippingPostcode: string
        +shippingState: string
        +shippingCountry: string
        +shippingPhone: string
        +company: string
        +email: string
        +validate(): bool
        +getNumber(): string
        +setNumber(string): void
        +getName(): string
        +getFirstName(): string
        +setFirstName(string): void
        +getLastName(): string
        +setLastName(string): void
        +getExpiryDate(): string
        +getExpiryMonth(): string
        +setExpiryMonth(string): void
        +getExpiryYear(): string
        +setExpiryYear(string): void
        +getCvv(): string
        +setCvv(string): void
    }
```

Sources: [README.md:335-360]()

### Required Fields

For on-site payment gateways (where card details are collected on your website), the following fields are typically required:

| Field | Description |
|-------|-------------|
| firstName | Cardholder's first name |
| lastName | Cardholder's last name |
| number | Card number |
| expiryMonth | Card expiry month (numeric) |
| expiryYear | Card expiry year (4-digit) |
| cvv | Card verification value/code |

Additional fields may be required depending on the specific gateway implementation.

Sources: [README.md:393-399]()

## Using the CreditCard Object

### Initialization

The `CreditCard` object can be initialized with an array of user input. Any fields not recognized by the class are safely ignored:

```php
$formInputData = array(
    'firstName' => 'Bobby',
    'lastName' => 'Tables',
    'number' => '4111111111111111',
    'expiryMonth' => '06',
    'expiryYear' => '2025',
    'cvv' => '123',
    'unknownField' => 'will be ignored'
);
$card = new CreditCard($formInputData);
```

Sources: [README.md:366-374]()

### Direct Gateway Integration

You can also pass the form data array directly to gateway methods, and a `CreditCard` object will be created automatically:

```mermaid
sequenceDiagram
    participant User as "User Form"
    participant App as "Application"
    participant Gateway as "Payment Gateway"
    participant Card as "CreditCard Object"
    
    User->>App: Submit form data
    App->>Gateway: $gateway->purchase(['amount' => '10.00', 'card' => $formData])
    Gateway->>Card: new CreditCard($formData)
    Card->>Card: validate()
    Card-->>Gateway: Return validated card object
    Gateway->>Gateway: Process payment
    Gateway-->>App: Return response
```

Sources: [README.md:377-378](), [README.md:438-446]()

### Accessing Card Data

Card fields can be accessed and modified using getter and setter methods:

```php
$number = $card->getNumber();
$card->setFirstName('Adrian');
$expiryDate = $card->getExpiryDate(); // Returns formatted date
```

Sources: [README.md:380-385]()

## Validation

### Automatic Validation

When a `CreditCard` object is used in a payment request, Omnipay performs validation checks automatically. If validation fails, an `InvalidCreditCardException` is thrown.

### Manual Validation

You can manually validate card details before submitting to the gateway:

1. Call the `validate()` method on the card object
2. Validate the card number using the Luhn algorithm with `Helper::validateLuhn($number)`

```php
// Validate entire card
try {
    $card->validate();
} catch (InvalidCreditCardException $e) {
    // Handle validation error
}

// Validate just the card number
if (Helper::validateLuhn($cardNumber)) {
    // Card number passes Luhn check
}
```

Sources: [README.md:387-391](), [README.md:401]()

## Integration with Payment Requests

The `CreditCard` object is used in various payment methods across Omnipay:

```mermaid
flowchart LR
    A["CreditCard Object"] --> B["Gateway Methods"]
    B --> C["authorize()"]
    B --> D["purchase()"]
    B --> E["createCard()"]
    
    F["Form Data Array"] -.-> |"Alternative input"| B
    
    C --> G["Payment Response"]
    D --> G
    E --> H["Card Reference"]
    H --> I["Future Transactions"]
    
    style A stroke-width:2px
    style B stroke-width:1px
```

Sources: [README.md:404-417](), [README.md:438-446]()

### Example Usage

```php
// Create gateway
$gateway = Omnipay::create('Stripe');
$gateway->setApiKey('secret_key');

// Process payment with card
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'card' => $card // CreditCard object
])->send();

if ($response->isSuccessful()) {
    // Payment was successful
} else {
    // Payment failed
    echo $response->getMessage();
}
```

Sources: [README.md:26-44]()

## Security Considerations

### PCI Compliance

When handling credit card data directly, your application becomes subject to PCI DSS (Payment Card Industry Data Security Standard) compliance requirements. Consider the following best practices:

1. **Minimize Data Storage**: Don't store card data unless absolutely necessary
2. **Use Token Billing**: Store card references instead of actual card data
3. **Use HTTPS**: Always use secure connections when transmitting card data
4. **Validate Input**: Sanitize and validate all user input
5. **Consider Off-Site Processing**: Use off-site gateways where possible to reduce PCI scope

### Sensitive Data Handling

The `CreditCard` object does not implement any encryption for stored card data. In memory, data is stored unencrypted. Therefore:

- Do not serialize or persist the `CreditCard` object
- Clear variables containing card data as soon as they're no longer needed
- Consider using token billing (see [Token Billing](#3.4)) for recurring payments

## Off-Site vs On-Site Gateways

Even for off-site gateways (where the customer is redirected to the payment provider's site), the `CreditCard` object is often used to pass customer billing or shipping details to the gateway.

## Card References and Token Billing

For information about token billing and storing card references for future use, see the [Token Billing](#3.4) section.

Sources: [README.md:560-576]()

## Best Practices

1. **Validate First**: Validate card details using your framework's validation library before submitting to the gateway
2. **Error Handling**: Always wrap payment processing in try-catch blocks to handle exceptions
3. **Clear Variables**: Clear card data from memory as soon as possible after use
4. **Use HTTPS**: Always use secure connections for any page that handles card data
5. **Consider Off-Site**: When possible, use off-site gateways to reduce PCI compliance requirements

Sources: [README.md:513-538]()

---

# Page: Response Processing

# Response Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains how to handle response objects returned by Omnipay gateways after payment operations. It covers how to process standard responses, redirect responses, error handling, and extracting transaction details. For information about initiating payment requests, see [Gateways](#3.1).

## Response Overview

After a payment operation is initiated (such as `purchase()`, `authorize()`, or `createCard()`), Omnipay returns a response object implementing `ResponseInterface`. Understanding how to properly parse and handle these responses is critical for completing the payment flow.

```mermaid
flowchart TD
    A["$response = $gateway->purchase(...)->send()"] --> B{"Response Type?"}
    B -->|"isSuccessful() = true"| C["Successful Response"]
    B -->|"isRedirect() = true"| D["Redirect Response"]
    B -->|"Both false"| E["Failed Response"]

    C --> C1["Process Transaction"]
    C1 --> C2["Update Order Status"]
    
    D --> D1["GET Redirect"]
    D --> D2["POST Redirect"]
    D1 --> D3["Redirect Customer"]
    D2 --> D3
    
    E --> E1["Display Error"]
    E1 --> E2["Allow Retry"]
```

Sources: [README.md:460-505]()

## Response Interface

All responses in Omnipay implement the `ResponseInterface`, which provides a consistent set of methods to interrogate the response regardless of which gateway was used.

```mermaid
classDiagram
    class ResponseInterface {
        <<interface>>
        +isSuccessful() boolean
        +isRedirect() boolean
        +getTransactionReference() string
        +getTransactionId() string
        +getMessage() string
        +getCode() string
        +getData() array
        +getCardReference() string
    }
    
    class AbstractResponse {
        <<abstract>>
        -data array
        +__construct(RequestInterface request, array data)
    }
    
    class RedirectResponseInterface {
        <<interface>>
        +getRedirectUrl() string
        +getRedirectMethod() string
        +getRedirectData() array
        +redirect()
    }
    
    ResponseInterface <|-- AbstractResponse
    ResponseInterface <|-- RedirectResponseInterface
    AbstractResponse <|-- SuccessResponse
    AbstractResponse <|-- FailureResponse
    RedirectResponseInterface <|-- RedirectResponse
    RedirectResponseInterface <|-- FormRedirectResponse
```

### Core Response Methods

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `isSuccessful()` | boolean | Indicates if the payment completed successfully |
| `isRedirect()` | boolean | Indicates if customer needs to be redirected |
| `getTransactionReference()` | string | Returns gateway's transaction ID for future reference |
| `getTransactionId()` | string | Returns your original transaction ID if provided |
| `getMessage()` | string | Returns gateway's response message (especially for errors) |
| `getCardReference()` | string | Returns token for saved card (for token billing) |
| `getData()` | array | Returns complete data from the gateway |

Sources: [README.md:466-482]()

## Processing Standard Responses

Standard responses occur when a payment operation completes immediately (typically with on-site gateways) without requiring a redirect. The key question to ask is whether the payment was successful.

### Successful Responses

When `isSuccessful()` returns `true`, the payment was processed successfully and you should:

1. Store the `transactionReference` - crucial for future operations like refunds or captures
2. Update your order status in your database
3. Proceed with order fulfillment

```php
$response = $gateway->purchase(['amount' => '10.00', 'card' => $card])->send();

if ($response->isSuccessful()) {
    // Payment completed successfully
    $transactionReference = $response->getTransactionReference();
    
    // Store this reference in your database
    // Update order status to "paid"
    // Proceed with order fulfillment
}
```

### Failed Responses

When both `isSuccessful()` and `isRedirect()` return `false`, the payment failed without requiring a redirect:

```php
if (!$response->isSuccessful() && !$response->isRedirect()) {
    // Payment failed
    $errorMessage = $response->getMessage();
    
    // Display error to customer
    echo $errorMessage;
}
```

Sources: [README.md:472-482](), [README.md:515-538]()

## Processing Redirect Responses

Many gateways (especially off-site ones) will return a redirect response, indicating that the customer needs to be redirected to complete payment.

```mermaid
sequenceDiagram
    participant Customer as "Customer"
    participant Merchant as "Merchant Application"
    participant Omnipay as "Omnipay"
    participant Gateway as "Payment Gateway"
    
    Customer->>Merchant: Submit payment form
    Merchant->>Omnipay: $gateway->purchase($options)
    Omnipay->>Gateway: Initial API request
    Gateway->>Omnipay: Redirect response
    Omnipay->>Merchant: RedirectResponse object
    
    Note over Merchant: Check $response->isRedirect()
    
    Merchant->>Customer: HTTP redirect or form
    Customer->>Gateway: Complete payment on gateway
    Customer->>Merchant: Return to merchant site
    Merchant->>Omnipay: $gateway->completePurchase($options)
    Omnipay->>Gateway: Verification request
    Gateway->>Omnipay: Completion response
    Omnipay->>Merchant: Final response
    
    Note over Merchant: Check $response->isSuccessful()
```

### Handling the Redirect

When `isRedirect()` returns `true`, you have two options:

1. **Automatic redirect**: Call the `redirect()` method to automatically forward the customer
   ```php
   if ($response->isRedirect()) {
       $response->redirect();
   }
   ```

2. **Custom redirect**: Get the URL and redirect method to implement your own redirect
   ```php
   if ($response->isRedirect()) {
       $redirectUrl = $response->getRedirectUrl();
       $redirectMethod = $response->getRedirectMethod();
       
       if ($redirectMethod === 'POST') {
           $redirectData = $response->getRedirectData();
           // Create a form with these data and submit it
       } else {
           // Redirect using HTTP header or JavaScript
           header('Location: ' . $redirectUrl);
       }
   }
   ```

### Completing the Payment

After the customer completes payment on the gateway's site and returns to your site, you must call the `completePurchase()` method with the same parameters as the original request:

```php
$response = $gateway->completePurchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'transactionId' => 'uniqueId',
    // Don't need to include 'card' again
])->send();

// Now process this response as usual
if ($response->isSuccessful()) {
    // Payment completed successfully
}
```

Sources: [README.md:486-505](), [README.md:448-451]()

## Error Handling

Proper error handling is crucial for a robust payment integration. There are two types of errors in Omnipay:

1. **Response errors** - Payment declined, insufficient funds, etc. (indicated by `isSuccessful() == false`)
2. **Exception errors** - Invalid parameters, network issues, etc. (throws PHP exceptions)

### Recommended Error Handling Pattern

```php
try {
    $response = $gateway->purchase([
        'amount' => '10.00', 
        'card' => $card
    ])->send();
    
    if ($response->isSuccessful()) {
        // Mark order as complete
    } elseif ($response->isRedirect()) {
        $response->redirect();
    } else {
        // Display user-friendly error to customer
        // This is a payment decline that should be shown to the user
        echo $response->getMessage();
    }
} catch (\Exception $e) {
    // This is a system error that should be logged but not shown to the user
    log_error($e->getMessage());
    echo 'Sorry, there was an error processing your payment. Please try again later.';
}
```

This pattern ensures that:
- Payment declines (which are normal operations) are handled gracefully
- System errors (which are exceptional) don't expose technical details to customers

Sources: [README.md:514-538]()

## Incoming Notifications

Some gateways send server-to-server notifications (webhooks) to inform merchants about payment status changes. Omnipay provides the `acceptNotification()` method to handle these notifications.

```mermaid
sequenceDiagram
    participant Gateway as "Payment Gateway"
    participant MerchantServer as "Merchant Server"
    participant Omnipay as "Omnipay Library"
    participant Database as "Merchant Database"
    
    Gateway->>MerchantServer: HTTP POST notification
    MerchantServer->>Omnipay: $gateway->acceptNotification()
    Omnipay->>MerchantServer: NotificationInterface
    
    MerchantServer->>MerchantServer: $notification->getTransactionReference()
    MerchantServer->>MerchantServer: $notification->getTransactionStatus()
    MerchantServer->>Database: Update transaction status
    MerchantServer->>Gateway: Response (typically 200 OK)
```

### Processing Notifications

To handle an incoming notification:

```php
// In your webhook handler script
$notification = $gateway->acceptNotification();

// Get notification details
$transactionReference = $notification->getTransactionReference();
$status = $notification->getTransactionStatus();
$message = $notification->getMessage();

// Update your database based on the status
switch ($status) {
    case NotificationInterface::STATUS_COMPLETED:
        // Payment completed successfully
        break;
    case NotificationInterface::STATUS_PENDING:
        // Payment is pending
        break;
    case NotificationInterface::STATUS_FAILED:
        // Payment failed
        break;
}

// Return appropriate response to gateway (usually just an HTTP 200 OK)
```

**Note**: Some older gateway implementations use `completeAuthorize()` and `completePurchase()` to handle notifications, but these are being migrated to the more consistent `acceptNotification()` approach.

Sources: [README.md:587-607]()

## Saving Card References for Future Use

When the customer opts to save their card for future payments, the response will provide a `cardReference` that can be stored and reused.

```php
// After a successful transaction or card creation request
if ($response->isSuccessful()) {
    $cardReference = $response->getCardReference();
    
    if ($cardReference) {
        // Store this card reference in your database
        // Associated with the customer
    }
}

// Later, to charge the saved card
$response = $gateway->purchase([
    'amount' => '10.00',
    'cardReference' => $savedCardReference
])->send();
```

This allows you to implement features like one-click checkout without storing sensitive card data.

Sources: [README.md:560-577]()

## Response Data and Gateway-Specific Extensions

While Omnipay provides a standardized interface, many gateways return additional data that might be useful for specific use cases. You can access this data using the `getData()` method:

```php
$allData = $response->getData();

// Accessing gateway-specific fields
if (isset($allData['specific_gateway_field'])) {
    $specificValue = $allData['specific_gateway_field'];
}
```

Additionally, many gateway implementations extend the base response classes to add gateway-specific helper methods. Refer to the documentation for your specific gateway to learn about any additional methods available.

Sources: [README.md:480-481]()

---

# Page: Token Billing

# Token Billing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Token billing is a feature in Omnipay that allows merchants to securely store customer payment information with a payment gateway for future use. Rather than requiring customers to enter their card details for every transaction, token billing enables merchants to retrieve a token (or card reference) that can be stored and used for subsequent charges.

This page documents how to implement token billing in Omnipay applications. For information about general payment processing, see [Basic Usage](#2.1). For details on handling payment responses, see [Response Processing](#3.3).

## Overview

Token billing works by storing payment card information securely at the payment gateway and providing a reference token to the merchant. This approach offers several benefits:

- **Enhanced security**: Sensitive card data is not stored in your system
- **PCI DSS compliance**: Reduces scope of compliance requirements
- **Improved customer experience**: Enables one-click payments and subscriptions
- **Simplified recurring billing**: Supports membership and subscription services

Sources: [README.md:559-577]()

## Token Billing Flow

```mermaid
sequenceDiagram
    participant "Merchant App" as merchant
    participant "Omnipay Library" as omnipay
    participant "Payment Gateway" as gateway
    
    Note over merchant, gateway: Card Storage Phase
    merchant->>omnipay: createCard(card)
    omnipay->>gateway: Store Card Request
    gateway->>omnipay: Response with Token
    omnipay->>merchant: Response with cardReference
    merchant->>merchant: Store cardReference
    
    Note over merchant, gateway: Later Billing Phase
    merchant->>omnipay: purchase(amount, cardReference)
    omnipay->>gateway: Charge Request with Token
    gateway->>omnipay: Transaction Response
    omnipay->>merchant: Payment Response
```

Sources: [README.md:559-577]()

## Supported Methods

Token billing in Omnipay is implemented through several core methods. Not all gateways support all methods, so check the documentation for your specific gateway.

| Method | Purpose | Common Parameters |
|--------|---------|-------------------|
| `createCard()` | Store card details and obtain a token | `card`, `description` |
| `updateCard()` | Update stored card information | `cardReference`, `card` |
| `deleteCard()` | Remove a stored card | `cardReference` |

When using these methods, a `ResponseInterface` object will be returned with methods like `isSuccessful()`, `getMessage()`, and most importantly, `getCardReference()`.

Sources: [README.md:565-567]()

## Implementation Example

### Storing a Card

The first step in token billing is to store a customer's card details with the gateway to obtain a card reference:

```mermaid
flowchart LR
    A["Customer Card
    Details"] --> B["createCard()"]
    B --> C["Payment
    Gateway"]
    C --> D["Card
    Reference"]
    D --> E["Merchant
    Database"]
```

The code to store a card typically looks like:

```php
// Create a credit card object
$card = new CreditCard([
    'number' => '4111111111111111',
    'expiryMonth' => '12',
    'expiryYear' => '2025',
    'cvv' => '123',
    'firstName' => 'John',
    'lastName' => 'Customer'
]);

// Send request to gateway
$response = $gateway->createCard(['card' => $card])->send();

if ($response->isSuccessful()) {
    // Store this cardReference in your database for future use
    $cardReference = $response->getCardReference();
    // Card is now stored at the gateway
} else {
    // Display error message
    echo $response->getMessage();
}
```

Sources: [README.md:565-576]()

### Using a Stored Card

Once you have stored a card reference, you can use it for future transactions:

```mermaid
flowchart LR
    A["Merchant
    Database"] --> B["cardReference"]
    B --> C["purchase() or
    authorize()"]
    C --> D["Payment
    Gateway"]
    D --> E["Transaction
    Response"]
```

The code to charge a stored card:

```php
// Retrieve the stored cardReference from your database
$cardReference = 'abc123';

// Process a payment using the card reference
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'cardReference' => $cardReference,
    'description' => 'Subscription renewal'
])->send();

if ($response->isSuccessful()) {
    // Payment was successful
    $transactionReference = $response->getTransactionReference();
    // Update your database with payment success
} else {
    // Payment failed
    echo $response->getMessage();
}
```

Sources: [README.md:569-573]()

## Initial Payment with Card Storage

Many gateways allow you to process an initial payment at the same time as you store a card. This reduces the number of API calls needed and provides a better customer experience:

```mermaid
sequenceDiagram
    participant "Merchant App" as merchant
    participant "Omnipay Library" as omnipay
    participant "Payment Gateway" as gateway
    
    merchant->>omnipay: createCard(card, amount, action='purchase')
    omnipay->>gateway: Store Card and Process Payment
    gateway->>omnipay: Response with Token and Transaction Status
    omnipay->>merchant: Response with cardReference and transactionReference
```

Implementation example:

```php
$response = $gateway->createCard([
    'card' => $card,
    'amount' => '19.99',
    'currency' => 'USD',
    'description' => 'Initial subscription payment',
    'action' => 'purchase' // or 'authorize' if you want to authorize only
])->send();

if ($response->isSuccessful()) {
    $cardReference = $response->getCardReference();
    $transactionReference = $response->getTransactionReference();
    // Store both references
}
```

Sources: [README.md:574-577]()

## Gateway Support Considerations

Token billing is not universal among payment gateways. Here are some important considerations:

1. **Gateway compatibility**: Check if your gateway supports token billing
2. **Method availability**: Some gateways support `createCard()` but not `updateCard()` or `deleteCard()`
3. **Token expiration**: Some gateways assign expiration dates to tokens
4. **Gateway-specific parameters**: Additional parameters may be required for specific gateways

The following system diagram shows how token billing integrates with the Omnipay architecture:

```mermaid
classDiagram
    class "GatewayInterface" {
        +createCard(array options)
        +updateCard(array options)
        +deleteCard(array options)
    }
    
    class "AbstractGateway" {
        +createCard(array options)
        +updateCard(array options)
        +deleteCard(array options)
    }
    
    class "ResponseInterface" {
        +isSuccessful()
        +getCardReference()
        +getMessage()
    }
    
    class "Request" {
        +send()
    }
    
    class "MerchantApp" {
        -storedCardReferences
        +initiatePayment()
    }
    
    GatewayInterface <|-- AbstractGateway : implements
    AbstractGateway <|-- ConcreteGateways : extends
    AbstractGateway --> Request : creates
    Request --> ResponseInterface : returns
    MerchantApp --> GatewayInterface : uses
    MerchantApp --> ResponseInterface : processes
```

Sources: [README.md:559-577]()

## Error Handling

When implementing token billing, you should handle both the card storage and transaction phases with appropriate error handling:

```php
try {
    // Create card token
    $response = $gateway->createCard(['card' => $card])->send();
    
    if ($response->isSuccessful()) {
        // Store card reference
        $cardReference = $response->getCardReference();
    } else {
        // Card storage failed - handle error
        echo $response->getMessage();
    }
} catch (\Exception $e) {
    // System error during card storage
    // Log the error and show generic message
    error_log($e->getMessage());
    echo 'Sorry, there was a problem storing your payment details.';
}
```

Sources: [README.md:514-538]()

## Relationship to Recurring Billing

It's important to note that token billing is distinct from automatic recurring billing, which is considered out of scope for the Omnipay library. While many payment gateways offer built-in recurring billing functionality, Omnipay focuses on token billing as a more flexible approach.

With token billing, you can:
- Implement your own recurring billing logic
- Charge different amounts at different intervals
- Have complete control over the billing schedule
- Handle failed payments with custom logic

This approach allows for greater flexibility than gateway-specific recurring billing implementations.

Sources: [README.md:578-585]()

## Security Considerations

When implementing token billing, follow these security best practices:

1. **Never store full card details** in your database - only store the card reference
2. **Implement proper access controls** to protect stored card references
3. **Use HTTPS** for all communications with payment gateways
4. **Follow PCI DSS requirements** relevant to your implementation
5. **Implement proper error logging** without exposing sensitive information

Sources: [README.md:631-632]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers advanced features and usage patterns for the Omnipay payment processing library. It is intended for developers who are already familiar with basic Omnipay concepts and want to implement more complex payment scenarios. For basic usage information, see [Basic Usage](#2.1), and for fundamental concepts, refer to [Core Concepts](#3).

## Gateway Interaction Patterns

Omnipay supports multiple gateway interaction patterns that dictate how payment information flows between your application, the customer, and the payment gateway.

```mermaid
flowchart TD
    Customer["Customer Browser"]
    MerchantApp["Merchant Application"]
    Gateway["Payment Gateway"]
    
    subgraph "On-site Pattern"
        MerchantApp -->|1. collect card data| Customer
        Customer -->|2. submit card data| MerchantApp
        MerchantApp -->|3. send card data| Gateway
        Gateway -->|4. payment result| MerchantApp
    end
    
    subgraph "Off-site Pattern"
        MerchantApp -->|1. create payment request| Gateway
        Gateway -->|2. redirect info| MerchantApp
        MerchantApp -->|3. redirect customer| Customer
        Customer -->|4. complete payment on gateway site| Gateway
        Customer -->|5. return to merchant site| MerchantApp
        MerchantApp -->|6. verify payment| Gateway
    end
    
    subgraph "Hybrid Pattern"
        MerchantApp -->|1. collect card data| Customer
        Customer -->|2. submit card data| MerchantApp
        MerchantApp -->|3. initial request| Gateway
        Gateway -->|4. needs 3D Secure?| MerchantApp
        MerchantApp -->|5. redirect if needed| Customer
        Customer -->|6. 3D authentication| Gateway
        Customer -->|7. return to merchant| MerchantApp
        MerchantApp -->|8. complete payment| Gateway
    end
```

Sources: [README.md:321-326]()

### Working with Different Gateway Types

#### On-site Gateways

On-site gateways process payments directly without redirecting the customer to another site. The merchant collects and transmits the customer's credit card details.

```php
// On-site gateway example
$gateway = Omnipay::create('Stripe');
$gateway->setApiKey('your-secret-key');

$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'card' => $cardDetails
])->send();

if ($response->isSuccessful()) {
    // Payment successful, get transaction reference
    $transactionReference = $response->getTransactionReference();
}
```

Sources: [README.md:27-44](), [README.md:321-322]()

#### Off-site Gateways

Off-site gateways redirect customers to the gateway's site to complete payment, then return them to your site.

```mermaid
sequenceDiagram
    participant Merchant as "GatewayInterface::purchase()"
    participant Gateway as "AbstractGateway"
    participant Response as "RedirectResponseInterface"
    participant Customer as "Customer Browser"
    participant PaymentSite as "Payment Gateway Site"
    
    Merchant->>Gateway: purchase(['amount'=>'10.00', 'returnUrl'=>'...'])
    Gateway->>Response: create redirect response
    Response->>Merchant: return response object
    Merchant->>Customer: check if isRedirect()
    Merchant->>Customer: call redirect()
    Customer->>PaymentSite: redirect to payment page
    Customer->>PaymentSite: complete payment
    PaymentSite->>Customer: redirect back to returnUrl
    Customer->>Merchant: return to merchant site
    Merchant->>Gateway: completePurchase()
    Gateway->>Merchant: final response
```

Sources: [README.md:35-38](), [README.md:323](), [README.md:448-450]()

#### Hybrid Gateways

Hybrid gateways (like Sage Pay Direct) collect card details on your site but may redirect for additional security steps like 3D Secure authentication.

```php
// Hybrid gateway example
$response = $gateway->purchase([
    'amount' => '10.00',
    'card' => $cardDetails,
    'returnUrl' => 'https://your-site.com/payment/complete'
])->send();

if ($response->isRedirect()) {
    // Redirect for 3D Secure
    $response->redirect();
} elseif ($response->isSuccessful()) {
    // Payment completed without redirect
}
```

Sources: [README.md:324-326]()

## Advanced Response Handling

### Handling Different Response Types

Omnipay responses implement the `ResponseInterface` and provide methods to determine the outcome of a payment request.

```mermaid
classDiagram
    class ResponseInterface {
        <<interface>>
        +isSuccessful() bool
        +isRedirect() bool
        +getTransactionReference() string
        +getTransactionId() string
        +getMessage() string
        +getCode() string
        +getData() mixed
    }
    
    class RedirectResponseInterface {
        <<interface>>
        +getRedirectUrl() string
        +getRedirectMethod() string
        +getRedirectData() array
        +redirect()
    }
    
    ResponseInterface <|-- RedirectResponseInterface
    
    class AbstractResponse {
        #data
        #request
        +getData() mixed
    }
    
    class AbstractRedirectResponse {
        +getRedirectUrl() string
        +getRedirectMethod() string
        +getRedirectData() array
        +redirect()
    }
    
    ResponseInterface <|.. AbstractResponse
    RedirectResponseInterface <|.. AbstractRedirectResponse
    AbstractResponse <|-- AbstractRedirectResponse
```

Sources: [README.md:460-487]()

### Custom Redirect Handling

When a response requires a redirect, you can customize how the redirect is presented to the customer:

```php
// Custom redirect handling
if ($response->isRedirect()) {
    // Option 1: Let Omnipay handle the redirect
    $response->redirect();
    
    // Option 2: Custom redirect implementation
    $url = $response->getRedirectUrl();
    $method = $response->getRedirectMethod();
    
    if ($method === 'POST') {
        $data = $response->getRedirectData();
        // Render a form with hidden fields
    } else {
        // Redirect using header or JavaScript
    }
}
```

Sources: [README.md:487-511]()

## Token Billing

Token billing allows you to store a customer's card details with the payment gateway and charge it later without requiring the customer to re-enter their information.

```mermaid
sequenceDiagram
    participant Merchant as "Merchant Application"
    participant Omnipay as "GatewayInterface"
    participant Gateway as "Payment Gateway"
    
    Note over Merchant,Gateway: Store Card for Future Use
    
    Merchant->>Omnipay: createCard($cardDetails)
    Omnipay->>Gateway: API Request to store card
    Gateway->>Omnipay: Response with card token
    Omnipay->>Merchant: Response with getCardReference()
    Merchant->>Merchant: Store cardReference securely
    
    Note over Merchant,Gateway: Later: Charge stored card
    
    Merchant->>Omnipay: purchase(['amount'=>'10.00', 'cardReference'=>'token'])
    Omnipay->>Gateway: API Request with token
    Gateway->>Omnipay: Transaction response
    Omnipay->>Merchant: Payment result
```

Sources: [README.md:560-577]()

### Creating Card References

To create a card reference:

```php
// Store a card for future use
$response = $gateway->createCard([
    'card' => $cardDetails
])->send();

if ($response->isSuccessful()) {
    $cardReference = $response->getCardReference();
    // Store this reference securely for future transactions
}
```

Many gateways can process a payment at the same time as creating the card reference:

```php
// Create card and make initial payment
$response = $gateway->createCard([
    'card' => $cardDetails,
    'amount' => '10.00',
    'currency' => 'USD',
    'description' => 'Initial payment',
    'action' => 'purchase' // or 'authorize'
])->send();
```

Sources: [README.md:560-576]()

### Using Card References

Once you have a card reference, you can use it instead of providing card details:

```php
// Charge a previously stored card
$response = $gateway->purchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'cardReference' => $storedCardReference
])->send();
```

Sources: [README.md:569-572]()

### Managing Stored Cards

Some gateways support updating or deleting stored card information:

```php
// Update a stored card
$gateway->updateCard([
    'cardReference' => $storedCardReference,
    'card' => $updatedCardDetails
]);

// Delete a stored card
$gateway->deleteCard([
    'cardReference' => $storedCardReference
]);
```

Sources: [README.md:566-567]()

## Test and Developer Modes

Most gateways provide test environments for development and testing:

```php
// Setting test mode
$gateway->setTestMode(true);

// Some gateways (like Authorize.net) use a different mode
if (method_exists($gateway, 'setDeveloperMode')) {
    $gateway->setDeveloperMode(true);
} else {
    $gateway->setTestMode(true);
}
```

Sources: [README.md:540-557]()

## Advanced Error Handling

Comprehensive error handling is critical for payment processing. Here's a robust approach:

```mermaid
flowchart TD
    Start["Payment Request"]
    TryCatch{"Try-Catch Block"}
    Request["gateway->purchase()->send()"]
    IsSuccessful{"isSuccessful()?"}
    IsRedirect{"isRedirect()?"}
    ProcessSuccess["Process successful payment:\n- Store transaction reference\n- Update order status"]
    ProcessRedirect["Handle redirect:\n- Redirect customer\n- Wait for return"]
    DisplayError["Display error to customer:\n- Show gateway message\n- Offer retry options"]
    LogException["Log exception:\n- Record error details\n- Alert administrators"]
    GenericError["Display generic error to customer"]
    
    Start --> TryCatch
    TryCatch -->|try| Request
    Request --> IsSuccessful
    IsSuccessful -->|Yes| ProcessSuccess
    IsSuccessful -->|No| IsRedirect
    IsRedirect -->|Yes| ProcessRedirect
    IsRedirect -->|No| DisplayError
    TryCatch -->|catch| LogException
    LogException --> GenericError
```

Sources: [README.md:513-538]()

### Handling Gateway Errors vs. System Exceptions

Omnipay differentiates between:
1. **Gateway errors** (e.g., card declined) - returned as unsuccessful responses
2. **System exceptions** (e.g., network issues) - thrown as exceptions

```php
try {
    $response = $gateway->purchase([
        'amount' => '10.00',
        'card' => $card
    ])->send();
    
    if ($response->isSuccessful()) {
        // Payment was successful
        $reference = $response->getTransactionReference();
        // Update your database
    } elseif ($response->isRedirect()) {
        // Redirect to complete payment
        $response->redirect();
    } else {
        // Payment failed - show message to customer
        echo $response->getMessage();
    }
} catch (\Exception $e) {
    // System error - log it and show generic message
    error_log($e->getMessage());
    echo 'Sorry, there was a system error. Please try again later.';
}
```

Sources: [README.md:515-537]()

## Handling Gateway Notifications

Many gateways send asynchronous notifications about payment status changes. Omnipay provides a unified way to handle these:

```mermaid
sequenceDiagram
    participant Gateway as "Payment Gateway"
    participant Server as "Merchant Server"
    participant Omnipay as "Omnipay Library"
    participant Database as "Merchant Database"
    
    Gateway->>Server: HTTP Notification
    Server->>Omnipay: acceptNotification()
    Omnipay->>Omnipay: Parse notification data
    Omnipay->>Server: Return NotificationInterface
    Server->>Server: Check getTransactionStatus()
    Server->>Database: Update payment status
    Server->>Gateway: Acknowledge notification
```

Sources: [README.md:587-605]()

### Processing Notifications

To handle gateway notifications:

```php
// In your notification endpoint
$notification = $gateway->acceptNotification();

// Get the transaction reference
$transactionReference = $notification->getTransactionReference();

// Get the payment status
$status = $notification->getTransactionStatus();

// Status will be one of these constants from NotificationInterface:
// STATUS_COMPLETED, STATUS_PENDING, STATUS_FAILED, etc.

// Update your database based on the notification
updatePaymentStatus($transactionReference, $status);

// Return acknowledgement to the gateway if required
echo $notification->getResponse();
```

Sources: [README.md:593-602]()

### Migration from Complete Methods

Older versions of Omnipay used `completeAuthorize` and `completePurchase` methods to handle notifications. These are being deprecated in favor of `acceptNotification`:

```php
// Old approach (deprecated)
$response = $gateway->completePurchase([
    'amount' => '10.00',
    'currency' => 'USD',
    'transactionId' => $originalTransactionId
])->send();

// New approach
$notification = $gateway->acceptNotification();
$status = $notification->getTransactionStatus();
```

Sources: [README.md:602-606]()

## Working with Multiple Gateways

For applications that need to support multiple payment gateways:

```mermaid
flowchart TD
    Customer["Customer"]
    PaymentForm["Payment Form"]
    GatewayFactory["Omnipay::create()"]
    GatewaySelector{"Selected Gateway"}
    
    OnSiteProcessor["On-site\nProcessor"]
    OffSiteProcessor["Off-site\nProcessor"]
    
    Customer -->|"1. Choose payment method"| PaymentForm
    PaymentForm -->|"2. Submit payment"| GatewaySelector
    GatewaySelector -->|"Stripe/PayPal Pro"| OnSiteProcessor
    GatewaySelector -->|"PayPal Express"| OffSiteProcessor
    
    subgraph "Gateway Creation"
        GatewaySelector -->|"getGateway(type)"| GatewayFactory
        GatewayFactory -->|"new Gateway"| Config["Load Gateway Config"]
    end
    
    subgraph "Gateway Processing"
        OnSiteProcessor -->|"purchase()"| DirectResponse["Process Response"]
        OffSiteProcessor -->|"purchase()"| RedirectFlow["Handle Redirect"]
        RedirectFlow -->|"completePurchase()"| FinalResponse["Process Final Response"]
    end
```

Sources: [README.md:14-20]()

### Gateway Factory Approach

Create a factory to handle multiple gateways consistently:

```php
class PaymentGatewayFactory
{
    private $config;
    
    public function __construct(array $config)
    {
        $this->config = $config;
    }
    
    public function createGateway($gatewayName)
    {
        $gateway = Omnipay::create($gatewayName);
        
        // Load config for this gateway
        if (isset($this->config[$gatewayName])) {
            $gateway->initialize($this->config[$gatewayName]);
        }
        
        // Set test mode globally during development
        $gateway->setTestMode(true);
        
        return $gateway;
    }
}
```

This approach allows you to configure multiple gateways and switch between them easily.

Sources: [README.md:296-316]()

## Conclusion

This Advanced Usage guide has covered the more complex aspects of working with Omnipay for payment processing. By utilizing these techniques, you can implement robust payment solutions that handle different gateway types, manage saved payment methods, process asynchronous notifications, and gracefully handle errors.

For more information on specific implementation details, see:
- [Error Handling](#4.1) for a deeper dive into error handling best practices
- [Notifications](#4.2) for more detailed information on processing gateway notifications

---

# Page: Error Handling

# Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide to error handling in the Omnipay payment processing library. It covers how to detect, manage, and respond to different types of errors that can occur during payment processing operations.

## Purpose and Scope

The purpose of this document is to explain the error handling mechanisms available in Omnipay and provide best practices for implementing robust error handling in your payment processing code. This includes understanding the difference between failed transactions and system exceptions, using appropriate response methods, and implementing effective error recovery strategies.

For information about handling asynchronous notifications from payment gateways, see [Notifications](#4.2).

## Overview of Error Handling in Omnipay

Omnipay differentiates between two primary types of error scenarios:

1. **Response Errors**: When a gateway processes the request successfully but returns a negative result (e.g., declined transaction)
2. **System Exceptions**: When there's a problem with the request itself or a communication issue with the gateway

This distinction is important because the first type represents normal business logic that should be handled as part of the payment flow, while the second represents exceptional conditions that require different handling.

### Error Handling Flow

**Title: Omnipay Error Handling Flow**
```mermaid
flowchart TD
    A["Payment Request"] -->|try block| B{"GatewayInterface\nProcessing"}
    B -->|"isSuccessful() == true"| C["Successful Response"]
    B -->|"isSuccessful() == false\nisRedirect() == true"| D["Redirect Response"]
    B -->|"isSuccessful() == false\nisRedirect() == false"| E["Failed Response"]
    B -->|"Exception thrown"| F["System Error"]
    
    C -->|"getTransactionReference()"| G["Update Order\nMark Payment Complete"]
    D -->|"redirect() or\ngetRedirectUrl()"| H["Redirect Customer\nto Gateway"]
    E -->|"getMessage()"| I["Display Specific Error\nto Customer"]
    F --> J["Log Exception\nDetails"]
    F --> K["Display Generic Error\nto Customer"]
```

Sources: [README.md:513-538]()

## Response Types and Error Detection

Omnipay uses a consistent approach to represent responses from payment gateways. All responses implement the `ResponseInterface`, which provides essential methods for determining the outcome of a payment operation.

### Key Response Methods

**Title: ResponseInterface Methods for Error Handling**
```mermaid
classDiagram
    class ResponseInterface {
        +isSuccessful() boolean
        +isRedirect() boolean
        +isCancelled() boolean
        +getMessage() string
        +getCode() string
        +getTransactionReference() string
        +getTransactionId() string
        +getData() array
    }
    
    class AbstractResponse {
        #data array
        +isSuccessful() boolean
        +isRedirect() boolean
        +isCancelled() boolean
        +getMessage() string
        +getCode() string
        +getTransactionReference() string
        +getTransactionId() string
        +getData() array
    }
    
    ResponseInterface <|-- AbstractResponse
    AbstractResponse <|-- GatewaySpecificResponse
```

Sources: [README.md:466-488]()

The most important methods for error handling include:

| Method | Purpose | Usage in Error Handling |
|--------|---------|-------------------------|
| `isSuccessful()` | Indicates if the payment was successful | Primary check to determine transaction success |
| `isRedirect()` | Indicates if the customer needs to be redirected | Used to handle off-site payment flows |
| `getMessage()` | Returns error message if the request failed | Display to customer when transaction fails |
| `getCode()` | Returns error code if available | For logging and conditional handling |
| `getTransactionReference()` | Returns gateway's transaction identifier | Store for future transaction references |

When a payment operation returns a response object, you should check `isSuccessful()` first to determine if the operation succeeded. If not, check `isRedirect()` to determine if the customer needs to be redirected to an off-site gateway. If neither is true, the operation failed and you should use `getMessage()` to get the error message.

## Exception Handling

When a system exception occurs during a payment operation (e.g., invalid request parameters, network issues, or gateway API changes), Omnipay will throw an exception. These exceptions should be caught and handled appropriately.

### Common Exception Types

**Title: Omnipay Exception Hierarchy**
```mermaid
classDiagram
    class Exception {
        +getMessage() string
        +getCode() int
        +getFile() string
        +getLine() int
        +getTrace() array
    }
    
    class RuntimeException {
    }
    
    class InvalidRequestException {
        +getRequest() RequestInterface
    }
    
    class InvalidResponseException {
        +getResponse() ResponseInterface
    }
    
    class InvalidCreditCardException {
    }
    
    Exception <|-- RuntimeException
    RuntimeException <|-- InvalidRequestException
    RuntimeException <|-- InvalidResponseException
    RuntimeException <|-- InvalidCreditCardException
```

Sources: [README.md:387-389]()

The most common exceptions you'll encounter include:

- `InvalidRequestException`: Thrown when a request is missing required parameters or contains invalid data
- `InvalidResponseException`: Thrown when a gateway returns an unexpected or malformed response
- `InvalidCreditCardException`: Thrown when credit card data is invalid (e.g., fails Luhn check)

## Implementing Error Handling

Here's the recommended pattern for implementing comprehensive error handling in your payment processing code:

```php
try {
    // Initialize gateway and prepare request
    $response = $gateway->purchase([
        'amount' => '10.00',
        'currency' => 'USD',
        'card' => $card,
        'returnUrl' => 'https://example.com/return'
    ])->send();
    
    // Check response status
    if ($response->isSuccessful()) {
        // Payment was successful
        $transactionReference = $response->getTransactionReference();
        // Update your database, mark order as paid
        
    } elseif ($response->isRedirect()) {
        // Redirect to off-site payment gateway
        $response->redirect();
        
    } else {
        // Payment failed
        $errorMessage = $response->getMessage();
        // Display error to customer
    }
    
} catch (\Exception $e) {
    // System error - log exception details
    error_log('Payment Error: ' . $e->getMessage());
    
    // Display generic error to customer
    // Do not expose the technical details of the exception
}
```

Sources: [README.md:523-537]()

## Error Logging and Recovery

Proper error logging is essential for diagnosing and resolving payment issues. When an exception occurs or a transaction fails, you should log the following information:

1. Transaction details (amount, currency, transaction ID)
2. Gateway name
3. Error message and code
4. Exception stack trace (for system exceptions)

For failed transactions (where `isSuccessful()` returns false), you should display the specific error message to the customer since these are typically user-actionable issues (e.g., "Card declined", "Insufficient funds").

For system exceptions, you should log the full details but display only a generic error message to the customer to avoid exposing sensitive information.

**Title: Omnipay Error Recovery Flow**
```mermaid
flowchart TD
    A["Payment Error Occurs"] --> B{"Error Type?"}
    B -->|"Failed Transaction"| C["Display Specific Error\nto Customer"]
    B -->|"System Exception"| D["Log Detailed Error\nInformation"]
    D --> E["Display Generic Error\nto Customer"]
    C --> F["Provide Recovery Options"]
    E --> F
    F --> G["Try Different Payment Method"]
    F --> H["Try Again Later"]
    F --> I["Contact Support"]
```

Sources: [README.md:513-538]()

## Common Error Scenarios and Solutions

| Error Scenario | Possible Causes | Solution |
|----------------|-----------------|----------|
| Card Declined | Insufficient funds, fraud detection | Display specific reason if provided by gateway, offer alternative payment methods |
| Invalid Card Details | User input errors, expired card | Validate card details before submission, highlight specific fields with errors |
| Gateway Communication Error | Network issues, API changes | Retry the request (with caution), implement circuit breaker pattern |
| Missing Required Parameters | Implementation bugs | Ensure all required parameters are provided, check gateway documentation |
| Gateway Configuration Error | Invalid credentials, incorrect settings | Verify gateway credentials and settings, test in sandbox environment first |

## Best Practices

1. **Validate Input Before Submission**: Validate card details and other input parameters before sending them to the gateway to avoid unnecessary API calls and improve user experience.

2. **Implement Idempotency**: For important operations like payments, implement idempotency by using unique transaction IDs to prevent duplicate transactions.

3. **Use Descriptive Error Messages**: When displaying error messages to customers, make them clear and actionable. For example, instead of "Error code 123", use "Your card was declined. Please try another payment method."

4. **Log Transaction References**: Always log the transaction reference returned by the gateway, as this will be necessary for reconciliation and troubleshooting.

5. **Implement Retry Logic Carefully**: If implementing retry logic for failed requests, use exponential backoff and limit the number of retries to avoid overloading the gateway.

**Title: Omnipay Error Handling Integration with Application Logic**
```mermaid
flowchart TD
    A["Checkout\nProcess"] --> B["Payment\nInitiation"]
    B --> C["OmnipayGateway\nprocessPayment()"]
    C -->|try| D["GatewayInterface\nOperation"]
    D -->|"Success"| E["Order\nConfirmation"]
    D -->|"Redirect"| F["Redirect to\nExternal Gateway"]
    F -->|"Return from Gateway"| G["completePurchase()\nOperation"]
    G -->|"Success"| E
    G -->|"Failure"| H["Error\nHandling"]
    D -->|"Failure"| H
    D -->|"Exception"| I["Exception\nHandler"]
    I --> J["Log Exception\nto System Log"]
    I --> H
    H --> K["Display Error\nto Customer"]
    H --> L["Offer Recovery\nOptions"]
```

Sources: [README.md:513-538](), [README.md:466-488]()

## Conclusion

Effective error handling is crucial for a robust payment processing implementation. By following the patterns and practices outlined in this document, you can create a payment system that gracefully handles both expected and unexpected errors, providing a better experience for your customers and making troubleshooting easier for developers.

Remember that different payment gateways may return different error messages and codes. Always refer to the specific gateway's documentation for details on the errors they may return and how to interpret them.

---

# Page: Notifications

# Notifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how to handle asynchronous notifications (also known as webhooks or callbacks) from payment gateways in Omnipay. For handling immediate responses to payment requests, see [Response Processing](#3.3).

## Introduction to Gateway Notifications

Many payment gateways support sending asynchronous notifications to inform merchants about payment status changes. These notifications are particularly important for:

1. Off-site payment gateways where the customer is redirected away from your site
2. Payments that may change status after initial processing (e.g., ACH transfers, delayed captures)
3. Subscription or recurring billing status updates

Notifications are typically sent as HTTP POST requests to a predefined URL in your application.

Sources: [README.md:586-604]()

## Notification Flow

The following diagram illustrates the typical notification flow:

```mermaid
sequenceDiagram
    participant "Customer" as Customer
    participant "Merchant App" as MerchantApp
    participant "Omnipay" as Omnipay
    participant "Payment Gateway" as Gateway
    
    Customer->>MerchantApp: Initiates payment
    MerchantApp->>Omnipay: Calls purchase() or authorize()
    Omnipay->>Gateway: Submits payment request
    
    alt Off-site payment
        Gateway->>Customer: Redirects to payment page
        Customer->>Gateway: Completes payment
    end
    
    Note over Gateway,MerchantApp: Asynchronous notification
    Gateway->>MerchantApp: HTTP notification (webhook)
    MerchantApp->>Omnipay: Passes request to acceptNotification()
    Omnipay->>MerchantApp: Returns NotificationInterface
    MerchantApp->>MerchantApp: Updates order status
    
    Note over MerchantApp,Gateway: Optional acknowledgment
    MerchantApp->>Gateway: Acknowledges notification receipt
```

Sources: [README.md:586-604]()

## Notification Handling in Omnipay

Omnipay provides a standardized way to handle gateway notifications through the `acceptNotification()` method implemented by gateway classes.

### Notification Interface

The following diagram shows the relationship between the key components involved in notification handling:

```mermaid
classDiagram
    class GatewayInterface {
        +acceptNotification()
        +purchase()
        +authorize()
        +...other methods()
    }
    
    class AbstractGateway {
        +acceptNotification()
    }
    
    class ConcreteGateway {
        +acceptNotification()
    }
    
    class NotificationInterface {
        +getTransactionReference()
        +getTransactionStatus()
        +getMessage()
        +getData()
    }
    
    class AbstractNotification {
        +getTransactionReference()
        +getTransactionStatus()
        +getMessage()
        +getData()
    }
    
    class ConcreteNotification {
        +getTransactionReference()
        +getTransactionStatus()
        +getMessage()
        +getData()
    }
    
    GatewayInterface <|-- AbstractGateway : implements
    AbstractGateway <|-- ConcreteGateway : extends
    NotificationInterface <|-- AbstractNotification : implements
    AbstractNotification <|-- ConcreteNotification : extends
    ConcreteGateway ..> ConcreteNotification : creates
    GatewayInterface ..> NotificationInterface : returns
```

Sources: [README.md:586-604]()

## Implementing Notification Handling

To handle notifications in your application, follow these steps:

1. Configure your payment gateway with a notification URL (sometimes called a webhook URL or callback URL)
2. Create a controller/endpoint that receives notifications from the payment gateway
3. Use the gateway's `acceptNotification()` method to process the incoming request
4. Update your order/transaction status based on the notification data

### Code Example

Here's how you would typically implement notification handling in your application:

```php
// In your notification endpoint/controller:

// 1. Get the gateway instance
$gateway = Omnipay::create('YourGateway');
$gateway->initialize([
    // your gateway configuration
]);

// 2. Process the notification
try {
    $notification = $gateway->acceptNotification();
    
    // 3. Get notification details
    $transactionReference = $notification->getTransactionReference();
    $status = $notification->getTransactionStatus();
    $message = $notification->getMessage();
    
    // 4. Update your database based on the status
    switch ($status) {
        case NotificationInterface::STATUS_COMPLETED:
            // Payment completed successfully
            updateOrderStatus($transactionReference, 'paid');
            break;
            
        case NotificationInterface::STATUS_PENDING:
            // Payment is pending
            updateOrderStatus($transactionReference, 'pending');
            break;
            
        case NotificationInterface::STATUS_FAILED:
            // Payment failed
            updateOrderStatus($transactionReference, 'failed');
            break;
            
        // Handle other statuses
    }
    
    // 5. Respond to the gateway appropriately
    // (response format varies by gateway)
    return successResponse();
    
} catch (\Exception $e) {
    // Log the error
    logError($e->getMessage());
    return errorResponse();
}
```

Sources: [README.md:592-600]()

## Notification Status Constants

The `NotificationInterface` defines standard status constants that gateways should map their specific statuses to:

| Constant | Description |
|----------|-------------|
| `STATUS_COMPLETED` | The payment was successful |
| `STATUS_PENDING` | The payment is pending/processing |
| `STATUS_FAILED` | The payment failed |
| `STATUS_CANCELED` | The payment was canceled |

Sources: [README.md:595-596]()

## Best Practices for Handling Notifications

1. **Verification**: Many gateways provide a way to verify the authenticity of notifications (signatures, IP checking, etc.)
2. **Idempotency**: Notifications might be sent multiple times - ensure your code handles duplicates gracefully
3. **Logging**: Always log the raw notification data for debugging purposes
4. **Error Handling**: Respond properly to the gateway even if you encounter errors processing the notification
5. **Timeouts**: Set appropriate timeouts for notification processing to avoid blocking

## Gateway-Specific Considerations

Different gateways implement notifications with different formats and requirements:

```mermaid
flowchart TD
    A["Gateway Notification"] --> B{"Gateway Type"}
    
    B -->|"PayPal IPN"| C["Instant Payment Notification"]
    B -->|"Stripe Webhook"| D["Event-based Webhook"]
    B -->|"Authorize.net"| E["Silent Post"]
    B -->|"Other Gateways"| F["Custom Format"]
    
    C --> G["acceptNotification()"]
    D --> G
    E --> G
    F --> G
    
    G --> H["NotificationInterface"]
    H --> I["Update Transaction Status"]
```

Sources: [README.md:586-590]()

## Transition from Legacy Methods

Some gateways previously used the `completeAuthorize()` and `completePurchase()` methods to handle notifications. These methods are being deprecated in favor of the more standardized `acceptNotification()` approach.

If you're upgrading from an older version of Omnipay, you should consider transitioning to the new notification handling method:

| Legacy Method | Modern Approach |
|---------------|----------------|
| `$gateway->completeAuthorize()->send()` | `$gateway->acceptNotification()` |
| `$gateway->completePurchase()->send()` | `$gateway->acceptNotification()` |

While the legacy methods won't be removed in Omnipay 2.x, it's recommended to switch to `acceptNotification()` for better standardization and future compatibility.

Sources: [README.md:601-604]()

## Security Considerations

When handling payment notifications:

1. **Validate the source**: Ensure notifications come from legitimate gateway IPs
2. **Verify signatures**: Most gateways provide a signature or hash to verify notification authenticity
3. **Use HTTPS**: Always use secure endpoints for receiving notifications
4. **Process asynchronously**: Consider queueing notifications for processing to avoid timeouts
5. **Re-verify status**: For high-value transactions, consider making an API call back to the gateway to confirm the notification is legitimate

## Testing Notifications

Testing notification handling can be challenging since it involves external HTTP requests. Some approaches include:

1. Use gateway sandbox environments that support test notifications
2. Use gateway-provided testing tools that can send test notifications
3. Create a mock notification service that simulates gateway behavior
4. Use the Omnipay `Dummy` gateway which can be configured to simulate notifications

## Troubleshooting

Common issues with notification handling include:

1. **Unreachable webhook URLs**: Ensure your notification endpoint is publicly accessible
2. **Firewall issues**: Check that your server allows incoming connections from the gateway's IPs
3. **Verification failures**: Ensure you're implementing the gateway's verification method correctly
4. **Timeout issues**: Make sure your endpoint responds quickly (process asynchronously if needed)
5. **Content type mismatches**: Some gateways expect specific response formats or content types

Sources: [README.md:586-604]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/OmnipayTest.php](tests/OmnipayTest.php)

</details>



This page provides comprehensive guidance for developers who want to contribute to or extend the Omnipay payment processing library. If you're looking for information on how to use Omnipay in your projects, see [Getting Started](#2) or [Core Concepts](#3). For specific information about the testing framework, see [Testing Framework](#5.1).

## Development Environment Setup

To set up your development environment for working with Omnipay, you'll need to configure your local environment and install the necessary dependencies.

### Prerequisites

- PHP 7.2 or higher (PHP 8.x recommended)
- Composer 2.x
- Git

### Installation for Development

1. Clone the repository
```bash
git clone https://github.com/thephpleague/omnipay.git
cd omnipay
```

2. Install dependencies
```bash
composer install
```

The development setup will install additional dependencies that are not required for normal usage but are necessary for development and testing.

Sources: [composer.json:23-31]()

## Project Structure

The Omnipay project is organized as a metapackage with several dependencies and a standardized directory structure for testing.

```mermaid
graph TD
    A["omnipay/omnipay<br>(Metapackage)"] --> B["Development Files"]
    A --> C["Dependencies"]
    
    B --> B1[".github/workflows<br>CI Configuration"]
    B --> B2["tests/<br>Test Cases"]
    B --> B3["phpunit.xml.dist<br>Test Configuration"]
    
    C --> C1["omnipay/common<br>Core Library"]
    C --> C2["omnipay/tests<br>Test Utilities"]
    C --> C3["HTTP Client<br>Dependencies"]
    
    C3 --> C31["php-http/discovery"]
    C3 --> C32["php-http/guzzle7-adapter"]
```

Key files and directories:
- `tests/`: Contains PHPUnit test cases
- `.github/workflows/`: Contains CI configuration
- `phpunit.xml.dist`: PHPUnit configuration template
- `composer.json`: Package definition and dependencies

Sources: [composer.json:1-45](), [.github/workflows/run-tests.yml:1-44](), [phpunit.xml.dist:1-24]()

## Testing Infrastructure

Omnipay uses PHPUnit for testing and GitHub Actions for continuous integration. The testing infrastructure is designed to ensure compatibility across multiple PHP versions and dependency configurations.

### PHPUnit Configuration

The PHPUnit configuration is defined in `phpunit.xml.dist` and includes:
- Test suite definition pointing to the `tests/` directory
- Code coverage configuration for the `src/` directory
- Error handling settings

```mermaid
graph LR
    A["phpunit.xml.dist"] --> B["Test Suite Configuration"]
    A --> C["Code Coverage Settings"]
    A --> D["Error Handling Options"]
    
    B --> B1["Test Directory: ./tests/"]
    C --> C1["Coverage Source: ./src/"]
    D --> D1["Convert Errors to Exceptions"]
    D --> D2["Convert Notices to Exceptions"]
    D --> D3["Convert Warnings to Exceptions"]
```

Sources: [phpunit.xml.dist:1-24]()

### Running Tests

You can run the test suite using Composer:

```bash
composer test
```

This command is configured in `composer.json` and executes PHPUnit with the configuration from `phpunit.xml.dist`.

Sources: [composer.json:40-42]()

### Continuous Integration

Omnipay uses GitHub Actions for continuous integration testing. The workflow is defined in `.github/workflows/run-tests.yml` and runs tests against multiple PHP versions and dependency configurations.

```mermaid
flowchart TD
    A["GitHub Actions Workflow"] --> B["Matrix Configuration"]
    A --> C["Set Up Steps"]
    A --> D["Test Execution"]
    
    B --> B1["PHP Versions: 7.3-8.3"]
    B --> B2["Dependency Versions:<br>prefer-lowest, prefer-stable"]
    
    C --> C1["Checkout Code"]
    C --> C2["Setup PHP"]
    C --> C3["Install Dependencies"]
    
    D --> D1["Run: composer test"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The CI workflow triggers on:
- Pushes to the master branch
- Pull requests to any branch
- Daily scheduled runs

This ensures that the codebase remains compatible with all supported PHP versions and dependency combinations.

Sources: [.github/workflows/run-tests.yml:1-44]()

## Writing Tests

When contributing to Omnipay or creating an extension, you should include comprehensive tests. The testing framework provides utilities to facilitate payment gateway testing.

### Test Structure

Tests should be placed in the `tests/` directory and follow the namespace convention `Omnipay\Tests`. Here's an example test from the repository:

```mermaid
classDiagram
    class TestCase {
        <<abstract>>
        +setUp()
        +tearDown()
    }
    
    class OmnipayTest {
        +tearDown()
        +testGetFactory()
        +testNewClient()
    }
    
    TestCase <|-- OmnipayTest : extends
```

This diagram shows the relationship between the base `TestCase` and a specific test class. Test methods typically begin with the word "test" and should focus on testing a single unit of functionality.

Sources: [tests/OmnipayTest.php:1-35]()

### Testing Gateway Implementations

When developing a new gateway implementation, you should test:

1. Proper initialization of gateway parameters
2. Request formatting and validation
3. Response parsing and error handling
4. Gateway-specific functionality

Test cases should cover both successful and error scenarios to ensure robust error handling.

Sources: [tests/OmnipayTest.php:17-34]()

## Contribution Guidelines

### Pull Request Process

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

All pull requests are automatically tested using GitHub Actions to ensure they pass tests on all supported PHP versions and dependency configurations.

Sources: [.github/workflows/run-tests.yml:4-9]()

### Coding Standards

While the repository doesn't explicitly define coding standards in the provided files, Omnipay follows PHP-FIG standards including:

- PSR-4 for autoloading (as seen in the `composer.json` autoload configuration)
- Clean, readable code with proper documentation

Sources: [composer.json:32-34]()

## Licensing

Omnipay is released under the MIT License, which allows for:

- Commercial use
- Modification
- Distribution
- Private use

The license requires preservation of copyright and license notices. It also includes a limitation of liability and offers no warranty.

```mermaid
graph TD
    A["MIT License"] --> B["Permissions"]
    A --> C["Limitations"]
    A --> D["Conditions"]
    
    B --> B1["Commercial Use"]
    B --> B2["Modification"]
    B --> B3["Distribution"]
    B --> B4["Private Use"]
    
    C --> C1["Liability"]
    C --> C2["Warranty"]
    
    D --> D1["License and Copyright Notice"]
```

Sources: [LICENSE:1-21]()

## Extending Omnipay

Omnipay is designed to be extensible, allowing developers to create new payment gateway implementations. When creating a new gateway, you should:

1. Create a new repository following the naming convention `omnipay/omnipay-{gateway}`
2. Implement the required interfaces from `omnipay/common`
3. Write comprehensive tests using the testing framework
4. Add appropriate documentation

The structure of a gateway extension should mirror the core Omnipay structure, with separate classes for the gateway, requests, and responses.

Sources: [composer.json:25-27]()

## Backward Compatibility Considerations

When developing for Omnipay, maintain backward compatibility where possible. The project supports PHP versions from 7.2 to the latest, and tests run against both the lowest and highest compatible dependency versions to ensure broad compatibility.

The CI pipeline automatically tests your changes against multiple PHP versions and dependency configurations, helping to catch compatibility issues before they reach production.

```mermaid
graph LR
    A["Backward Compatibility"] --> B["PHP Version<br>Compatibility"]
    A --> C["Dependency<br>Compatibility"]
    A --> D["API<br>Stability"]
    
    B --> B1["PHP 7.2-8.3"]
    C --> C1["prefer-lowest"]
    C --> C2["prefer-stable"]
    D --> D1["Interfaces"]
    D --> D2["Method Signatures"]
```

Sources: [.github/workflows/run-tests.yml:20-23](), [composer.json:24]()

## Conclusion

This page has covered the essentials of development and testing for the Omnipay payment processing library. By following these guidelines, you can effectively contribute to the project or extend it with new gateway implementations.

For more specific information about the testing framework, see [Testing Framework](#5.1). For licensing and contribution details, see [Licensing and Contributing](#5.2).

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/OmnipayTest.php](tests/OmnipayTest.php)

</details>



## Purpose and Scope

This document details the testing infrastructure used in the Omnipay payment processing library. It covers how to run existing tests, write new tests, and understand the overall testing architecture. The testing framework is designed to ensure the reliability and correctness of Omnipay's payment gateway implementations across multiple PHP versions and dependency configurations.

For information about contributing code changes to Omnipay, see [Licensing and Contributing](#5.2).

## Testing Architecture

Omnipay employs a comprehensive testing framework based on PHPUnit. The test suite is organized to validate both the core functionality in the common package and the specific gateway implementations.

### Testing Structure Diagram

```mermaid
graph TD
    subgraph "Testing Components"
        A["omnipay/tests Package"] --> B["Test Base Classes"]
        A --> C["Mock HTTP Client"]
        A --> D["Test Fixtures"]
        
        B --> E["GatewayTestCase"]
        B --> F["RequestTestCase"]
        
        G["PHPUnit"] --> H["Test Runner"]
        
        I["GitHub Actions"] --> J["CI Pipeline"]
    end
    
    subgraph "Test Organization"
        K["Unit Tests"] --> L["Core Components Tests"]
        K --> M["Gateway Implementation Tests"]
        
        L --> N["Omnipay Class Tests"]
        L --> O["GatewayFactory Tests"]
        L --> P["Message Tests"]
    end
    
    A -.-> G
    H -.-> K
    G -.-> I
```

Sources: [composer.json:29-31](), [phpunit.xml.dist:18-22](), [.github/workflows/run-tests.yml:12-43]()

## Test Dependencies

Omnipay's testing infrastructure relies on the following key dependencies:

| Dependency | Purpose | Version |
|------------|---------|---------|
| omnipay/tests | Common test classes and fixtures | ^3\|^4 |
| phpunit | Test execution framework | (via omnipay/tests) |

The `omnipay/tests` package contains shared testing resources that gateway implementations can depend on to ensure consistent testing methodology across all Omnipay components.

Sources: [composer.json:29-31]()

### Test Configuration

The PHPUnit configuration defines the test suite structure and coverage settings:

```mermaid
graph LR
    A["phpunit.xml.dist"] --> B["Test Suite Configuration"]
    A --> C["Coverage Settings"]
    
    B --> D["Test Directory: ./tests/"]
    
    C --> E["Coverage Includes: ./src"]
```

Sources: [phpunit.xml.dist:1-23]()

## Running Tests

Omnipay provides easy-to-use commands for executing tests both locally and in continuous integration environments.

### Local Test Execution

To run the test suite locally, use Composer's test script:

```
composer test
```

This command executes PHPUnit with the configuration defined in `phpunit.xml.dist`.

Sources: [composer.json:40-42]()

### Continuous Integration

Omnipay uses GitHub Actions to automatically run tests on:
- Pull requests
- Pushes to the master branch
- Daily scheduled runs

The CI pipeline tests the codebase against multiple PHP versions (7.3 through 8.3) and dependency configurations to ensure compatibility.

```mermaid
flowchart TD
    A["GitHub Action Trigger"] --> B["Test Job Matrix"]
    
    B --> C["PHP 7.3<br>prefer-lowest"]
    B --> D["PHP 7.3<br>prefer-stable"]
    B --> E["PHP 7.4<br>prefer-lowest"]
    B --> F["PHP 7.4<br>prefer-stable"]
    B --> G["..."]
    B --> H["PHP 8.3<br>prefer-lowest"]
    B --> I["PHP 8.3<br>prefer-stable"]
    
    C & D & E & F & G & H & I --> J["Checkout Code"]
    J --> K["Setup PHP"]
    K --> L["Install Dependencies"]
    L --> M["Run Tests<br>composer test"]
```

Sources: [.github/workflows/run-tests.yml:1-43]()

## Writing Tests

When writing tests for Omnipay components, the following structure and conventions should be followed.

### Test Case Hierarchy

```mermaid
classDiagram
    class PHPUnit_TestCase {
        <<PHPUnit>>
    }
    
    class TestCase {
        <<Omnipay\Tests>>
        +setUp()
        +tearDown()
        +getMockRequest()
        +getMockClient()
    }
    
    class GatewayTestCase {
        <<Omnipay\Tests>>
        +getGateway()
        +getMockGateway()
        +assertGatewayParameters()
    }
    
    class RequestTestCase {
        <<Omnipay\Tests>>
        +getRequest()
        +assertRequestParameters()
    }
    
    PHPUnit_TestCase <|-- TestCase
    TestCase <|-- GatewayTestCase
    TestCase <|-- RequestTestCase
    
    GatewayTestCase <|-- ConcreteGatewayTest
    RequestTestCase <|-- ConcreteRequestTest
```

Sources: [tests/OmnipayTest.php:8-35]()

### Example Gateway Test Structure

When testing gateway implementations, extend the appropriate test case class from the `omnipay/tests` package:

1. **Gateway Tests** - Test the gateway's initialization, default parameters, and creation of request objects
2. **Request Tests** - Test individual request classes for proper parameter handling and data generation
3. **Response Tests** - Test response parsing and data extraction

### Mock HTTP Client

The `omnipay/tests` package provides a mock HTTP client that can be used to simulate API responses without making actual HTTP requests. This is essential for reliable and predictable tests.

### Test Naming Conventions

Tests should follow these naming conventions:
- Test class names should match the class being tested with "Test" appended
- Test method names should start with "test" and describe the behavior being tested
- Use camelCase for test method names

## Test Coverage

The test suite is configured to track code coverage for the `src/` directory. When contributing new features or fixing bugs, ensure that your changes include appropriate test coverage.

Tests are run on pull requests to ensure that code changes maintain or improve the quality and reliability of the codebase.

Sources: [phpunit.xml.dist:13-17]()

## Example Test

Here's an example of a simple test from the Omnipay codebase:

```php
// Example from OmnipayTest.php
public function testGetFactory()
{
    Omnipay::setFactory(null);

    $factory = Omnipay::getFactory();
    $this->assertInstanceOf('Omnipay\Common\GatewayFactory', $factory);
}
```

This test verifies that the `Omnipay::getFactory()` method correctly returns an instance of `GatewayFactory`.

Sources: [tests/OmnipayTest.php:17-23]()

## Gateway Testing Flow

When testing a payment gateway implementation, the flow typically looks like this:

```mermaid
sequenceDiagram
    participant Test as "Gateway Test"
    participant Gateway as "Gateway Implementation"
    participant MockClient as "Mock HTTP Client"
    participant Response as "Response Object"
    
    Test->>Gateway: Create gateway instance
    Test->>Gateway: Set test credentials
    Test->>Gateway: Initialize purchase request
    Gateway->>Gateway: Create request object
    Test->>Gateway: Send purchase request
    Gateway->>MockClient: Make API request
    MockClient->>MockClient: Return mock response
    MockClient->>Gateway: HTTP response
    Gateway->>Response: Parse response
    Gateway->>Test: Return response object
    Test->>Test: Assert response properties
```

Sources: [tests/OmnipayTest.php:8-35]()

## Best Practices for Testing

1. **Isolate Tests**: Each test should be independent and not rely on state from other tests
2. **Mock External Services**: Use the mock HTTP client to avoid real API calls
3. **Test Edge Cases**: Include tests for failure conditions and edge cases
4. **Consistent Fixtures**: Use consistent test fixtures for predictable results
5. **Clear Assertions**: Make clear assertions that verify specific behaviors

By following these testing practices, contributors can help maintain the high quality and reliability of the Omnipay payment processing library.

---

# Page: Licensing and Contributing

# Licensing and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/run-tests.yml](.github/workflows/run-tests.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [composer.json](composer.json)
- [phpunit.xml.dist](phpunit.xml.dist)
- [tests/OmnipayTest.php](tests/OmnipayTest.php)

</details>



This document outlines the licensing terms for the Omnipay payment processing library and provides guidelines for contributing to the project. For information about testing frameworks and methodologies, see [Testing Framework](#5.1).

## License

Omnipay is licensed under the MIT License, a permissive open-source license that allows for great flexibility in using and modifying the software.

### MIT License Terms

The MIT License grants the following permissions without restriction:

- Use the software for commercial purposes
- Modify the source code
- Distribute the original or modified software
- Sublicense the software
- Private use

The only requirements are:

- The original copyright notice must be included
- The license must be included with all copies or substantial portions of the software

### Copyright Notice

Omnipay's copyright is held by Adrian Macneil (2012-2018) as indicated in the LICENSE file.

Sources: [LICENSE:1-20](), [composer.json:12]()

## Contributing to Omnipay

Omnipay welcomes contributions from the community. This section outlines the process and requirements for contributing to the project.

### Contribution Workflow

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Your Fork"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Tests Pass?"]
    F -->|No| D
    F -->|Yes| G["Submit Pull Request"]
    G --> H["CI Tests Run"]
    H --> I["Review Process"]
    I --> J["Merged to master"]
```

Sources: [.github/workflows/run-tests.yml:3-11]()

### Development Environment Setup

To set up a development environment for contributing:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Install dependencies:

```
composer install
```

To run tests:

```
composer test
```

Sources: [composer.json:40-42](), [phpunit.xml.dist:1-23]()

### PHP Version Compatibility

Omnipay supports multiple PHP versions. Contributors must ensure their code is compatible with all supported versions:

| PHP Version | Support Status |
|-------------|---------------|
| 7.2 - 7.4   | Supported     |
| 8.0 - 8.3   | Supported     |

The CI/CD pipeline tests your code against all supported PHP versions automatically when you submit a pull request.

Sources: [composer.json:24](), [.github/workflows/run-tests.yml:22]()

### Testing Requirements

```mermaid
flowchart TD
    A["New Code or Feature"] --> B["Write Tests"]
    B --> C["Run Local Tests"]
    C --> D{"Tests Pass?"}
    D -->|No| C
    D -->|Yes| E["Submit PR"]
    E --> F["Automated CI/CD Testing"]
    F --> G{"All PHP Versions Pass?"}
    G -->|No| B
    G -->|Yes| H["Code Review"]

    style A fill:#f5f5f5,stroke:#000
    style E fill:#f5f5f5,stroke:#000
    style H fill:#f5f5f5,stroke:#000
```

All contributions must include appropriate tests. The project uses PHPUnit for testing. Key testing considerations:

- Tests should be written for all new features and bug fixes
- All tests must pass before a pull request will be considered
- The continuous integration system runs tests on multiple PHP versions and dependency configurations

Sources: [phpunit.xml.dist:18-22](), [.github/workflows/run-tests.yml:21-23]()

### Dependency Management

The project has specific dependency requirements that must be maintained:

- PHP: ^7.2|^8.0
- omnipay/common: ^3.1
- php-http/discovery: ^1.14
- php-http/guzzle7-adapter: ^1

Development dependencies:
- omnipay/tests: ^3|^4

When adding new features, be mindful of these dependencies and ensure compatibility.

Sources: [composer.json:23-31]()

## Project Structure Overview for Contributors

Understanding the project structure is essential for effective contributions. Omnipay follows a metapackage architecture that brings together several components.

### Repository Organization

```mermaid
graph TD
    A["league/omnipay"] -->|"metapackage"| B["omnipay/common"]
    A --> C["HTTP Client Dependencies"]
    B --> D["Core Interfaces"]
    B --> E["Abstract Classes"]
    E --> F["Gateway Implementations"]
    
    C --> G["php-http/discovery"]
    C --> H["php-http/guzzle7-adapter"]
    
    I["Tests"] --> J["PHPUnit Tests"]
```

Sources: [composer.json:2-3](), [composer.json:25-27]()

### Continuous Integration

Contributions are automatically tested through GitHub Actions. The workflow:

1. Triggers on:
   - Push to master branch
   - Any pull request to any branch
   - Daily schedule (midnight UTC)

2. Tests against matrix of:
   - PHP versions (7.3, 7.4, 8.0, 8.1, 8.2, 8.3)
   - Dependency versions (lowest, stable)

This ensures that all code maintains compatibility across supported environments.

```mermaid
flowchart TD
    A["GitHub Actions Trigger"] --> B{{"Trigger Type"}}
    B -->|"Push to master"| C["Run Tests"]
    B -->|"Pull Request"| C
    B -->|"Daily Schedule"| C
    
    C --> D["Matrix Testing"]
    D --> E["PHP 7.3 lowest deps"]
    D --> F["PHP 7.3 stable deps"]
    D --> G["..."]
    D --> H["PHP 8.3 stable deps"]
    
    E & F & G & H --> I["Test Results"]
    I --> J["Report Status"]
```

Sources: [.github/workflows/run-tests.yml:3-43]()

## Files to Exclude When Contributing

When contributing, certain files should not be committed to the repository:

- `/vendor` directory
- `composer.lock`
- `composer.phar`
- `phpunit.xml` (use `phpunit.xml.dist` as a template)
- `.idea/*` (PhpStorm IDE files)

Sources: [.gitignore:1-5]()

## Licensing Considerations for Gateway Implementations

When implementing new gateway integrations, be mindful of these considerations:

1. Your code contribution will be licensed under MIT
2. Avoid including proprietary or copyrighted material from payment gateways
3. Document the API version supported by your implementation
4. Include necessary attribution if referencing gateway documentation

## Getting Help

For questions about contributing:

1. Open an issue on GitHub with your question
2. Reference the appropriate section of the codebase in your question
3. Provide context about what you're trying to accomplish

Remember that all contributions and communications should follow good open source community practices, with respect for all participants.