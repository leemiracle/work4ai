<!-- source: DeepWiki mcp.deepwiki.com · repo invoiceninja/invoiceninja · page 5 Payment System · fetched 2026-11-17 -->

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/ClientPortal/PaymentController.php](app/Http/Controllers/ClientPortal/PaymentController.php)
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php](app/Http/Controllers/ClientPortal/PaymentMethodController.php)
- [app/Jobs/Ledger/UpdateLedger.php](app/Jobs/Ledger/UpdateLedger.php)
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php](app/PaymentDrivers/Authorize/AuthorizeCreditCard.php)
- [app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php](app/PaymentDrivers/Authorize/AuthorizePaymentMethod.php)
- [app/PaymentDrivers/AuthorizePaymentDriver.php](app/PaymentDrivers/AuthorizePaymentDriver.php)
- [app/PaymentDrivers/BaseDriver.php](app/PaymentDrivers/BaseDriver.php)
- [app/PaymentDrivers/Stripe/ACH.php](app/PaymentDrivers/Stripe/ACH.php)
- [app/PaymentDrivers/Stripe/BrowserPay.php](app/PaymentDrivers/Stripe/BrowserPay.php)
- [app/PaymentDrivers/Stripe/Charge.php](app/PaymentDrivers/Stripe/Charge.php)
- [app/PaymentDrivers/Stripe/CreditCard.php](app/PaymentDrivers/Stripe/CreditCard.php)
- [app/PaymentDrivers/StripePaymentDriver.php](app/PaymentDrivers/StripePaymentDriver.php)
- [app/Services/Credit/ApplyPayment.php](app/Services/Credit/ApplyPayment.php)
- [app/Services/Invoice/AddGatewayFee.php](app/Services/Invoice/AddGatewayFee.php)
- [app/Services/Invoice/ApplyPayment.php](app/Services/Invoice/ApplyPayment.php)
- [app/Services/Invoice/ApplyPaymentAmount.php](app/Services/Invoice/ApplyPaymentAmount.php)
- [app/Services/Invoice/AutoBillInvoice.php](app/Services/Invoice/AutoBillInvoice.php)
- [app/Services/Invoice/InvoiceService.php](app/Services/Invoice/InvoiceService.php)
- [app/Services/Invoice/MarkPaid.php](app/Services/Invoice/MarkPaid.php)
- [app/Services/Invoice/MarkSent.php](app/Services/Invoice/MarkSent.php)
- [app/Services/Payment/UpdateInvoicePayment.php](app/Services/Payment/UpdateInvoicePayment.php)
- [public/js/clients/payments/stripe-browserpay.js](public/js/clients/payments/stripe-browserpay.js)
- [resources/js/clients/payment_methods/authorize-authorize-card.js](resources/js/clients/payment_methods/authorize-authorize-card.js)
- [resources/js/clients/payments/authorize-credit-card-payment.js](resources/js/clients/payments/authorize-credit-card-payment.js)
- [resources/js/clients/payments/stripe-browserpay.js](resources/js/clients/payments/stripe-browserpay.js)
- [resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php](resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php)
- [tests/Unit/EncryptionSettingsTest.php](tests/Unit/EncryptionSettingsTest.php)

</details>



The Payment System in Invoice Ninja manages the entire lifecycle of payment processing, from offering payment options to clients through handling transactions with various payment gateways and ensuring invoices are properly updated after payments. This page covers the architecture and key components of the payment system, payment flows, gateway integrations, and core processes.

For information about specific invoice operations, see [Invoice Management](#4.2), and for subscription-related payments, see [Subscription Management](#4.4).

## Architecture Overview

The Payment System is built on a flexible driver-based architecture that allows for easy integration with different payment gateways. Each payment gateway is implemented as a driver with specific implementations for different payment methods.

```mermaid
graph TD
    subgraph "Client Interfaces"
        ClientPortal["Client Portal Interface"]
        AdminPanel["Admin Panel"]
    end
    
    subgraph "Controllers"
        PaymentController["PaymentController"]
        PaymentMethodController["PaymentMethodController"]
    end
    
    subgraph "Payment Drivers"
        BaseDriver["BaseDriver"]
        StripeDriver["StripePaymentDriver"]
        AuthorizeDriver["AuthorizePaymentDriver"]
    end
    
    subgraph "Payment Methods"
        CreditCard["CreditCard"]
        ACH["ACH"]
        BrowserPay["BrowserPay/ApplePay"]
        SEPA["SEPA"]
    end
    
    subgraph "Invoice Services"
        InvoiceService["InvoiceService"]
        MarkPaid["MarkPaid"]
        AddGatewayFee["AddGatewayFee"]
        AutoBillInvoice["AutoBillInvoice"]
    end
    
    subgraph "Gateway APIs"
        StripeAPI["Stripe API"]
        AuthorizeAPI["Authorize.net API"]
    end
    
    ClientPortal --> PaymentController
    AdminPanel --> PaymentController
    ClientPortal --> PaymentMethodController
    
    PaymentController --> BaseDriver
    PaymentMethodController --> BaseDriver
    
    BaseDriver --> StripeDriver
    BaseDriver --> AuthorizeDriver
    
    StripeDriver --> CreditCard
    StripeDriver --> ACH
    StripeDriver --> BrowserPay
    StripeDriver --> SEPA
    AuthorizeDriver --> CreditCard
    
    PaymentController --> InvoiceService
    StripeDriver --> StripeAPI
    AuthorizeDriver --> AuthorizeAPI
    
    InvoiceService --> MarkPaid
    InvoiceService --> AddGatewayFee
    InvoiceService --> AutoBillInvoice
```

Sources:
- [app/PaymentDrivers/BaseDriver.php]()
- [app/PaymentDrivers/StripePaymentDriver.php]()
- [app/PaymentDrivers/AuthorizePaymentDriver.php]()
- [app/Http/Controllers/ClientPortal/PaymentController.php]()
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php]()

## Core Components

### BaseDriver

The `BaseDriver` class serves as the foundation for all payment drivers and provides common functionality for payment processing, error handling, and gateway interactions.

```mermaid
classDiagram
    class BaseDriver {
        +company_gateway: CompanyGateway
        +client: Client
        +invitation: Invitation
        +payment_hash: PaymentHash
        +helpers: Helpers
        +refundable: bool
        +token_billing: bool
        +can_authorise_credit_card: bool
        +payment_method
        +init()
        +updateCustomer()
        +authorizeView(data)
        +authorizeResponse(request)
        +processPaymentView(data)
        +processPaymentResponse(request)
        +refund(Payment, amount, return_client_response)
        +tokenBilling(ClientGatewayToken, PaymentHash)
        +detach(ClientGatewayToken)
        +setPaymentMethod(payment_method_id)
        +createPayment(data, status)
        +confirmGatewayFee(data)
        +unWindGatewayFees(PaymentHash)
        +getContact()
        +storeGatewayToken(data, additional)
        +processInternallyFailedPayment(gateway, e)
        +sendFailureMail(error)
    }
```

Sources:
- [app/PaymentDrivers/BaseDriver.php:47-99]()
- [app/PaymentDrivers/BaseDriver.php:304-386]()

### Payment Drivers

Payment drivers extend the `BaseDriver` class and implement gateway-specific logic for interacting with payment gateways.

#### StripePaymentDriver

The Stripe Payment Driver handles all interactions with the Stripe API.

```mermaid
classDiagram
    class StripePaymentDriver {
        +stripe: StripeClient
        +stripe_connect: bool
        +stripe_connect_auth: array
        +init()
        +setPaymentMethod(payment_method_id)
        +gatewayTypes(): array
        +createPaymentIntent(data): PaymentIntent
        +getPaymentIntent(payment_intent_id): PaymentIntent
        +getSetupIntent(): SetupIntent
        +getPublishableKey(): string
        +getCustomer(customer_id): Customer
        +findOrCreateCustomer(): Customer
        +refund(Payment, amount, return_client_response)
        +processWebhookRequest(request)
        +tokenBilling(ClientGatewayToken, PaymentHash)
    }
    
    BaseDriver <|-- StripePaymentDriver
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:65-138]()
- [app/PaymentDrivers/StripePaymentDriver.php:468-485]()

#### AuthorizePaymentDriver

The Authorize.net Payment Driver handles all interactions with the Authorize.net API.

```mermaid
classDiagram
    class AuthorizePaymentDriver {
        +merchant_authentication: MerchantAuthenticationType
        +token_billing: bool
        +can_authorise_credit_card: bool
        +init()
        +setPaymentMethod(payment_method_id)
        +gatewayTypes(): array
        +getClientRequiredFields(): array
        +authorizeView(payment_method)
        +authorizeResponse(request)
        +processPaymentView(data)
        +processPaymentResponse(request)
        +refund(Payment, refund_amount, return_client_response)
        +tokenBilling(ClientGatewayToken, PaymentHash)
        +getPublicClientKey()
        +mode()
    }
    
    BaseDriver <|-- AuthorizePaymentDriver
```

Sources:
- [app/PaymentDrivers/AuthorizePaymentDriver.php:32-149]()
- [app/PaymentDrivers/AuthorizePaymentDriver.php:175-206]()

### Payment Methods

Payment methods are specific implementations for handling different types of payments (credit card, ACH, etc.) through a particular gateway.

#### Stripe Credit Card

```mermaid
classDiagram
    class CreditCard {
        +stripe: StripePaymentDriver
        +constructor(StripePaymentDriver)
        +authorizeView(data)
        +authorizeResponse(request)
        +paymentData(data): array
        +paymentView(data)
        +livewirePaymentView(data): string
        +paymentResponse(request)
        +processSuccessfulPayment()
        +processUnsuccessfulPayment(response)
        +storePaymentMethod(method, payment_method_id, customer)
    }
```

Sources:
- [app/PaymentDrivers/Stripe/CreditCard.php:28-105]()
- [app/PaymentDrivers/Stripe/CreditCard.php:104-228]()

#### Stripe ACH

```mermaid
classDiagram
    class ACH {
        +stripe: StripePaymentDriver
        +constructor(StripePaymentDriver)
        +authorizeView(data)
        +authorizeResponse(request)
        +verificationView(ClientGatewayToken)
        +processVerification(request, ClientGatewayToken)
        +paymentView(data)
        +livewirePaymentView(data): string
        +tokenBilling(ClientGatewayToken, PaymentHash)
    }
```

Sources:
- [app/PaymentDrivers/Stripe/ACH.php:39-213]()

### Payment Processing Services

Several services handle different aspects of payment processing and invoice updating.

#### InvoiceService

The `InvoiceService` is responsible for managing invoice operations related to payments.

```mermaid
classDiagram
    class InvoiceService {
        -invoice: Invoice
        +markPaid(reference): self
        +applyPaymentAmount(amount, reference): self
        +applyNumber(): self
        +setExchangeRate(force = false): self
        +applyPayment(Payment, amount): self
        +addGatewayFee(CompanyGateway, gateway_type_id, amount, payment_hash_string): self
        +updateBalance(balance_adjustment, is_draft = false): self
        +updatePaidToDate(adjustment): self
        +markSent(fire_event = false): self
        +toggleFeesPaid(payment_hash_string): self
        +removeUnpaidGatewayFees(): self
        +checkReminderStatus(): self
        +workFlow(): self
        +save(): Invoice
    }
```

Sources:
- [app/Services/Invoice/InvoiceService.php:35-152]()
- [app/Services/Invoice/InvoiceService.php:380-411]()
- [app/Services/Invoice/InvoiceService.php:455-494]()

#### MarkPaid

`MarkPaid` is a service that marks an invoice as paid and creates a payment record.

```mermaid
classDiagram
    class MarkPaid {
        -invoice: Invoice
        -reference: string
        -payable_balance
        +run(): Invoice
    }
```

Sources:
- [app/Services/Invoice/MarkPaid.php:25-152]()

#### AutoBillInvoice

`AutoBillInvoice` handles automatic billing of invoices using saved payment methods.

```mermaid
classDiagram
    class AutoBillInvoice {
        -invoice: Invoice
        -db: string
        -client: Client
        -used_credit: array
        -is_partial_amount: bool
        +run()
        -finalizePaymentUsingCredits(): Invoice
        +applyCreditPayment(): self
        +applyUnappliedPayment(): self
        +getGateway(amount): ClientGatewayToken|bool
    }
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:36-477]()

#### AddGatewayFee

`AddGatewayFee` adds payment gateway fees to invoices when processing payments.

```mermaid
classDiagram
    class AddGatewayFee {
        -company_gateway: CompanyGateway
        -gateway_type_id: int
        -invoice: Invoice
        -amount: float
        -payment_hash_string: string
        +run(): Invoice
        -processGatewayFee(gateway_fee): Invoice
        -processGatewayDiscount(gateway_fee): Invoice
    }
```

Sources:
- [app/Services/Invoice/AddGatewayFee.php:24-134]()

## Payment Flows

The Payment System supports several payment flows to accommodate different payment scenarios.

### Client Portal Payment Flow

This flow occurs when a client makes a payment through the client portal.

```mermaid
sequenceDiagram
    participant Client
    participant PaymentController
    participant PaymentDriver
    participant Gateway
    participant InvoiceService
    
    Client->>PaymentController: Select invoice(s) and payment method
    PaymentController->>PaymentController: Create PaymentHash
    PaymentController->>PaymentDriver: Initialize driver for selected method
    PaymentDriver->>Gateway: Create payment intent/transaction
    Gateway-->>PaymentDriver: Return payment intent/transaction
    PaymentDriver-->>PaymentController: Return payment view
    PaymentController-->>Client: Display payment form
    Client->>PaymentController: Submit payment
    PaymentController->>PaymentDriver: Process payment response
    PaymentDriver->>Gateway: Complete payment
    Gateway-->>PaymentDriver: Payment result
    alt Payment Successful
        PaymentDriver->>InvoiceService: Create payment and update invoice
        InvoiceService->>PaymentDriver: Return updated invoice
        PaymentDriver-->>PaymentController: Return success response
        PaymentController-->>Client: Redirect to payment confirmation
    else Payment Failed
        PaymentDriver-->>PaymentController: Return error
        PaymentController-->>Client: Display error message
    end
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentController.php:108-218]()
- [app/PaymentDrivers/Stripe/CreditCard.php:104-206]()

### Auto-Bill Payment Flow

This flow is triggered automatically for invoices configured for auto-billing.

```mermaid
sequenceDiagram
    participant System
    participant AutoBillInvoice
    participant PaymentDriver
    participant Gateway
    participant InvoiceService
    
    System->>AutoBillInvoice: Process invoice for auto-billing
    AutoBillInvoice->>AutoBillInvoice: Apply available credits
    AutoBillInvoice->>AutoBillInvoice: Apply unapplied payments
    
    alt Credits/Unapplied covered full amount
        AutoBillInvoice->>InvoiceService: Update invoice status
        InvoiceService-->>AutoBillInvoice: Return updated invoice
    else Need to charge payment method
        AutoBillInvoice->>AutoBillInvoice: Find suitable saved payment method
        AutoBillInvoice->>InvoiceService: Add gateway fee
        InvoiceService-->>AutoBillInvoice: Return invoice with fee
        AutoBillInvoice->>PaymentDriver: Token billing with saved method
        PaymentDriver->>Gateway: Process payment
        Gateway-->>PaymentDriver: Payment result
        alt Payment Successful
            PaymentDriver->>InvoiceService: Create payment and update invoice
            InvoiceService-->>PaymentDriver: Return updated invoice
        else Payment Failed
            PaymentDriver->>AutoBillInvoice: Increment auto_bill_tries
            AutoBillInvoice->>InvoiceService: Log failure
        end
    end
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:52-189]()
- [app/Services/Invoice/AutoBillInvoice.php:292-366]()
- [app/Services/Invoice/AutoBillInvoice.php:374-434]()

### Token Billing Flow

Token billing is the process of charging a previously saved payment method (token).

```mermaid
sequenceDiagram
    participant Initiator
    participant PaymentDriver
    participant Charge
    participant Gateway
    participant PaymentHash
    
    Initiator->>PaymentDriver: Token billing request
    PaymentDriver->>Charge: Process charge
    Charge->>Gateway: Create payment intent/transaction
    Gateway-->>Charge: Return result
    alt Payment Successful
        Charge->>PaymentHash: Update with payment data
        Charge->>PaymentDriver: Create payment record
        PaymentDriver-->>Initiator: Return success
    else Payment Failed
        Charge->>PaymentDriver: Handle error
        PaymentDriver->>PaymentDriver: Send failure notification
        PaymentDriver-->>Initiator: Return error
    end
```

Sources:
- [app/PaymentDrivers/Stripe/Charge.php:49-178]()
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:151-201]()

## Payment Hash and Tracking

The Payment System uses `PaymentHash` to track payment attempts and store metadata about payments being processed.

```mermaid
classDiagram
    class PaymentHash {
        +hash: string
        +data: object
        +fee_total: float
        +fee_invoice_id: int
        +payment_id: int
        +invoices(): array
        +credits_total(): float
        +amount_with_fee(): float
    }
```

Payment hash is created when a payment is initiated and is used throughout the payment process to:
1. Track which invoices are being paid
2. Store gateway fees
3. Link the payment attempt to the final payment record
4. Store gateway-specific metadata

Sources:
- [app/PaymentDrivers/BaseDriver.php:304-386]()
- [app/Http/Controllers/ClientPortal/PaymentController.php:122-175]()
- [app/Services/Invoice/AutoBillInvoice.php:139-154]()

## Gateway Fee Handling

Gateway fees are additional charges added to invoices to cover payment processing costs.

```mermaid
flowchart TD
    A["Payment Initiated"] --> B["Calculate Gateway Fee"]
    B --> C{"Fee > 0?"}
    C -->|Yes| D["Add as Surcharge"]
    C -->|No| E["Add as Discount"]
    D --> F["Add Line Item to Invoice"]
    E --> F
    F --> G["Recalculate Invoice Totals"]
    G --> H["Update Client Balance"]
```

Fees are added as line items to invoices with type_id = 3 (unpaid fee) and later updated to type_id = 4 (paid fee) after successful payment.

Sources:
- [app/Services/Invoice/AddGatewayFee.php:40-94]()
- [app/Services/Invoice/InvoiceService.php:380-411]()
- [app/PaymentDrivers/BaseDriver.php:394-480]()

## Credit Application

Before charging a payment method, the system checks for available credits that can be applied to the invoice.

```mermaid
flowchart TD
    A["AutoBill Process"] --> B["Check for Available Credits"]
    B --> C{"Credits Available?"}
    C -->|Yes| D["Calculate Applicable Amount"]
    C -->|No| J["Proceed to Payment Method"]
    D --> E["Apply to Partial First"]
    E --> F["Apply to Balance"]
    F --> G["Update Credit Balance"]
    G --> H["Create Payment Record"]
    H --> I["Update Invoice Status"]
    I --> K{"Invoice Fully Paid?"}
    K -->|Yes| L["Complete Process"]
    K -->|No| J
```

Sources:
- [app/Services/Invoice/AutoBillInvoice.php:374-434]()
- [app/Services/Invoice/AutoBillInvoice.php:191-281]()

## Client Payment Method Management

The system allows clients to save and manage payment methods for future use.

```mermaid
flowchart TD
    A["Client Adds Payment Method"] --> B["PaymentMethodController"]
    B --> C["Determine Available Gateways"]
    C --> D["Initialize Payment Driver"]
    D --> E["Display Authorization Form"]
    E --> F["Client Submits Card Details"]
    F --> G["Process with Gateway"]
    G --> H["Create Token"]
    H --> I["Store ClientGatewayToken"]
    I --> J["Verify if Required"]
    J -->|Verification Required| K["Verification Process"]
    J -->|No Verification| L["Payment Method Ready"]
    K --> L
```

Sources:
- [app/Http/Controllers/ClientPortal/PaymentMethodController.php:52-188]()
- [app/PaymentDrivers/Stripe/CreditCard.php:37-67]()
- [app/PaymentDrivers/Stripe/ACH.php:53-123]()

## Webhook Handling

Payment gateways send webhooks to notify the system about payment status changes and other events.

```mermaid
flowchart TD
    A["Gateway Sends Webhook"] --> B["Process Webhook Request"]
    B --> C{"Identify Event Type"}
    C -->|payment_intent.succeeded| D["Update Payment Status"]
    C -->|payment_intent.processing| E["Mark Payment as Processing"]
    C -->|payment_intent.payment_failed| F["Handle Payment Failure"]
    C -->|charge.refunded| G["Process Refund"]
    C -->|source.chargeable| H["Create Charge"]
    C -->|mandate.updated| I["Update Mandate Status"]
    D --> J["Update Invoice Status"]
    E --> J
    F --> K["Send Failure Notification"]
    G --> L["Update Payment Record"]
    H --> J
    I --> M["Update Payment Method"]
```

Sources:
- [app/PaymentDrivers/StripePaymentDriver.php:706-858]()

## Error Handling

The Payment System includes robust error handling for payment failures and gateway errors.

```mermaid
flowchart TD
    A["Payment Error Occurs"] --> B["Unwind Gateway Fees"]
    B --> C["Create Error Message"]
    C --> D["Log Error in System Log"]
    D --> E["Send Failure Email"]
    E --> F["Throw PaymentFailed Exception"]
```

The system provides several methods for handling errors:
- `processInternallyFailedPayment`: Handles internal failures
- `sendFailureMail`: Sends failure notifications to clients
- `clientPaymentFailureMailer`: Sends detailed failure reports

Sources:
- [app/PaymentDrivers/BaseDriver.php:544-570]()
- [app/PaymentDrivers/BaseDriver.php:573-611]()
- [app/PaymentDrivers/BaseDriver.php:629-673]()

## JavaScript Client Components

The Payment System includes client-side JavaScript components that facilitate payment form interaction.

### Stripe Browser Pay Integration

```mermaid
flowchart TD
    A["Initialize StripeBrowserPay"] --> B["Set up Stripe with publishable key"]
    B --> C["Create Payment Request"]
    C --> D["Create Payment Request Button"]
    D --> E["Mount Button to DOM"]
    E --> F["Listen for Payment Events"]
    F --> G["Create Payment Method"]
    G --> H["Submit Form with Payment Data"]
```

This component enables Apple Pay, Google Pay, and other browser-based payment methods.

Sources:
- [resources/js/clients/payments/stripe-browserpay.js:13-41]()
- [resources/views/portal/ninja2020/gateways/stripe/browser_pay/pay.blade.php:1-32]()

### Authorize.net Credit Card Integration

```mermaid
flowchart TD
    A["Initialize AuthorizeAuthorizeCard"] --> B["Set up Accept.js"]
    B --> C["Mount Card Form Fields"]
    C --> D["Handle Authorization Request"]
    D --> E["Validate Card Data"]
    E --> F["Generate Payment Nonce"]
    F --> G["Submit Form with Payment Data"]
```

This component handles secure credit card data collection for Authorize.net.

Sources:
- [resources/js/clients/payments/authorize-credit-card-payment.js:13-57]()
- [app/PaymentDrivers/Authorize/AuthorizeCreditCard.php:69-103]()

## Security Considerations

The Payment System is designed with security in mind:

1. Card data is never stored on the server
2. All payment data is transmitted securely to gateways
3. Tokens are used instead of direct payment details
4. Payment attempts are throttled to prevent abuse
5. Sensitive data is stored encrypted when necessary

## Extending the Payment System

The Payment System can be extended by:

1. Adding new payment drivers for additional gateways
2. Implementing new payment methods for existing drivers
3. Creating custom payment flows for specific business needs
4. Adding webhook handlers for additional gateway events

Any new payment driver must extend `BaseDriver` and implement the required methods to handle authorization, payment processing, and other operations.

Sources:
- [app/PaymentDrivers/BaseDriver.php:47-99]()
- [app/PaymentDrivers/StripePaymentDriver.php:87-105]()

---

