<!-- source: DeepWiki mcp.deepwiki.com · repo thephpleague/omnipay · page 3 Core Concepts · fetched 2026-11-17 -->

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

