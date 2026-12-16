<!-- source: DeepWiki mcp.deepwiki.com · repo thephpleague/omnipay · page 2 Getting Started · fetched 2026-11-17 -->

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

