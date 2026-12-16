<!-- source: DeepWiki mcp.deepwiki.com · repo thephpleague/omnipay · page 1 Overview · fetched 2026-11-17 -->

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

