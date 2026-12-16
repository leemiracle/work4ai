<!-- source: DeepWiki mcp.deepwiki.com · repo thephpleague/omnipay · page 4 Advanced Usage · fetched 2026-11-17 -->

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

