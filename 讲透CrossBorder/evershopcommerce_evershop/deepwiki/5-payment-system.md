<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 5 Payment System · fetched 2026-11-17 -->

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js)
- [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts](packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts)
- [packages/evershop/src/modules/checkout/services/index.ts](packages/evershop/src/modules/checkout/services/index.ts)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/paypal/bootstrap.js](packages/evershop/src/modules/paypal/bootstrap.js)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)
- [packages/evershop/src/modules/stripe/bootstrap.js](packages/evershop/src/modules/stripe/bootstrap.js)
- [packages/evershop/tsconfig.json](packages/evershop/tsconfig.json)

</details>



This document provides an overview of the payment system architecture in Evershop, including payment method registration, validation, and integration with the checkout flow. The payment system is designed to support multiple payment gateways through a consistent registration and validation pattern.

## Overview

Evershop's payment system follows a modular, extensible architecture where payment methods register themselves during application bootstrap. Each payment method provides an initialization function and an optional validator function. The system integrates with the cart field resolution system to validate payment method selection during checkout and manages payment status transitions throughout the order lifecycle.

## Payment Method Registration

### Registration Pattern

Payment methods register themselves using the `registerPaymentMethod` function provided by the `checkout` module. Each payment method must provide a factory object with two key functions:

| Function | Type | Required | Description |
|----------|------|----------|-------------|
| `init` | `() => PaymentMethodInfo \| Promise<PaymentMethodInfo>` | Yes | Returns payment method code and display name |
| `validator` | `() => boolean \| Promise<boolean>` | No | Determines if payment method is available |

**Registration Flow Diagram**

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        ModuleLoad["Module Bootstrap"]
        ModuleLoad --> RegisterCall["registerPaymentMethod(factory)"]
    end
    
    subgraph "Payment Method Factory"
        RegisterCall --> InitFunc["init() function"]
        RegisterCall --> ValidatorFunc["validator() function"]
        InitFunc --> MethodInfo["Return {code, name}"]
        ValidatorFunc --> IsEnabled["Return enabled status"]
    end
    
    subgraph "Processor Registry"
        MethodInfo --> AddToRegistry["addProcessor('checkoutPaymentMethods')"]
        IsEnabled --> AddToRegistry
        AddToRegistry --> MethodsArray["Payment Methods Array"]
    end
    
    subgraph "Runtime Resolution"
        CartBuild["Cart.build()"]
        CartBuild --> GetMethods["getAvailablePaymentMethods()"]
        GetMethods --> CheckValidator["For each method: await validator()"]
        CheckValidator --> FilterMethods["Filter enabled methods"]
        FilterMethods --> ReturnMethods["Return PaymentMethodInfo[]"]
    end
```

Sources: [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:1-60](), [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

### Example Registration

The following code demonstrates how the Stripe payment method registers itself in its bootstrap file:

```javascript
// From stripe/bootstrap.js
registerPaymentMethod({
  init: async () => ({
    code: 'stripe',
    name: await getSetting('stripeDisplayName', 'Stripe')
  }),
  validator: async () => {
    const stripeConfig = getConfig('system.stripe', {});
    let stripeStatus;
    if (stripeConfig.status) {
      stripeStatus = stripeConfig.status;
    } else {
      stripeStatus = await getSetting('stripePaymentStatus', 0);
    }
    if (parseInt(stripeStatus, 10) === 1) {
      return true;
    } else {
      return false;
    }
  }
});
```

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

## Cart Integration

### Payment Method Field

The payment system integrates with the cart through the `payment_method` field defined in the cart base fields registry. This field validates that the selected payment method is available before allowing checkout to proceed.

**Payment Method Field Definition**

| Field Key | Dependencies | Validation Behavior |
|-----------|--------------|---------------------|
| `payment_method` | None | Validates method code against available methods from `getAvailablePaymentMethods()` |
| `payment_method_name` | `payment_method` | Resolves human-readable name from method code |

**Cart Payment Field Resolution Diagram**

```mermaid
graph LR
    subgraph "Cart Field Resolution"
        SetPaymentMethod["cart.setData('payment_method', code)"]
        SetPaymentMethod --> TriggerBuild["cart.build()"]
        TriggerBuild --> ResolveField["Resolve 'payment_method' field"]
    end
    
    subgraph "Field Resolver Logic"
        ResolveField --> GetAvailable["getAvailablePaymentMethods()"]
        GetAvailable --> CheckCode["Check if code in available methods"]
        CheckCode -->|Valid| SetValue["Return code"]
        CheckCode -->|Invalid| SetError["setError('payment_method', 'not available')"]
        CheckCode -->|Null| SetRequiredError["setError('payment_method', 'required')"]
    end
    
    subgraph "Dependent Fields"
        SetValue --> ResolveMethodName["Resolve 'payment_method_name'"]
        ResolveMethodName --> FindMethod["Find method by code"]
        FindMethod --> ReturnName["Return method.name"]
    end
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:679-718]()

### Validation Logic

The payment method field resolver performs the following validation:

1. Retrieves all available payment methods by calling `getAvailablePaymentMethods()`
2. Checks if the provided payment method code exists in the available methods
3. Sets an error if the method is not available or if no method is provided
4. Returns the validated payment method code or `null`

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-705]()

## Payment Status Lifecycle

### Status Transitions

Payment status is managed at the order level and transitions through various states based on payment gateway responses and administrative actions. The core payment statuses are defined in the system configuration and can be extended by payment modules.

**Core Payment Status States**

| Status Code | Name | Badge | Progress | Description |
|-------------|------|-------|----------|-------------|
| `pending` | Pending | attention | incomplete | Payment initiated but not completed |
| `paid` | Paid | success | complete | Payment successfully captured |
| `authorized` | Authorized | attention | incomplete | Payment authorized but not captured |
| `failed` | Failed | critical | failed | Payment attempt failed |
| `refunded` | Refunded | critical | complete | Payment fully refunded |
| `partial_refunded` | Partial Refunded | critical | incomplete | Payment partially refunded |
| `canceled` | Canceled | default | failed | Payment canceled |

**Payment Status Transition Diagram**

```mermaid
stateDiagram-v2
    [*] --> pending: Order created
    pending --> authorized: Authorization webhook
    pending --> paid: Capture webhook
    pending --> failed: Payment failed
    pending --> canceled: Order canceled
    
    authorized --> paid: Manual/auto capture
    authorized --> canceled: Cancel order
    
    paid --> partial_refunded: Partial refund
    paid --> refunded: Full refund
    
    partial_refunded --> refunded: Refund remaining amount
    
    failed --> [*]
    canceled --> [*]
    refunded --> [*]
```

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:10-42](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:72-85](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:19-26]()

### Payment Status Configuration

Payment modules can extend the default payment status configuration by modifying the system configuration during bootstrap. For example, the Stripe module adds support for `authorized`, `failed`, `refunded`, and `partial_refunded` statuses:

```javascript
// From stripe/bootstrap.js
const authorizedPaymentStatus = {
  order: {
    paymentStatus: {
      authorized: {
        name: 'Authorized',
        badge: 'attention',
        progress: 'incomplete'
      },
      // ... other statuses
    }
  }
};
config.util.setModuleDefaults('oms', authorizedPaymentStatus);
```

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:10-42]()

## Payment Transaction Recording

### Transaction Table

Payment transactions are recorded in the `payment_transaction` table, which maintains a log of all payment operations including authorizations, captures, and refunds.

**Payment Transaction Fields**

| Field | Type | Description |
|-------|------|-------------|
| `payment_transaction_id` | Integer | Primary key |
| `payment_transaction_order_id` | Integer | Foreign key to order |
| `transaction_id` | String | External payment gateway transaction ID |
| `amount` | Decimal | Transaction amount |
| `transaction_type` | String | Type: 'online', 'offline' |
| `payment_action` | String | Action: 'authorize', 'capture', 'refund' |

**Transaction Recording Flow**

```mermaid
graph TB
    subgraph "Webhook Event"
        WebhookReceived["Webhook received"]
        WebhookReceived --> ParseEvent["Parse event data"]
        ParseEvent --> ExtractPaymentIntent["Extract payment intent/order"]
    end
    
    subgraph "Transaction Recording"
        ExtractPaymentIntent --> FindOrder["Find order by UUID"]
        FindOrder --> CheckExisting["Check existing transaction"]
        CheckExisting -->|Not exists| CreateTxn["insertOnUpdate payment_transaction"]
        CheckExisting -->|Exists| SkipCreate["Skip duplicate"]
    end
    
    subgraph "Order Update"
        CreateTxn --> UpdateStatus["updatePaymentStatus(order_id, status)"]
        UpdateStatus --> AddActivity["addOrderActivityLog()"]
        AddActivity --> EmitEvent["emit('order_placed')"]
    end
```

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:46-93]()

### Webhook Handling

Payment gateways communicate payment status changes through webhooks. The webhook handlers parse events, verify signatures, record transactions, and update order payment status.

**Common Webhook Processing Steps:**

1. Verify webhook signature using gateway-specific secrets
2. Parse event type and payment data
3. Locate corresponding order using metadata
4. Check for duplicate transactions
5. Record transaction in `payment_transaction` table
6. Update order payment status
7. Add activity log entry
8. Emit `order_placed` event if first successful transaction

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148]()

## Supported Payment Methods

Evershop includes two payment gateway integrations out of the box:

### Stripe

Stripe provides credit card payment processing through the Stripe Elements UI and Payment Intents API. It supports both immediate capture and deferred authorization/capture workflows.

**Key Features:**
- Secure client-side payment form using Stripe Elements
- Webhook-based status updates
- Authorization and capture separation
- Refund support

See page **5.2 Stripe Integration** for detailed implementation.

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:55-74]()

### PayPal

PayPal enables customers to pay using their PayPal accounts through redirect-based authentication and payment approval.

**Key Features:**
- Redirect to PayPal for payment approval
- Authorization and capture workflows
- Webhook support for status updates
- Void and refund operations

See page **5.3 PayPal Integration** for detailed implementation.

Sources: [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

## Cash on Delivery

Evershop also includes a built-in cash on delivery (COD) payment method that does not require external gateway integration. This method allows orders to be placed without immediate payment, typically used for pay-on-delivery scenarios.

Sources: [packages/evershop/src/modules/cod/]()

## Order Payment Information

### Payment Data Storage

Order payment information is stored in multiple tables to track both the current state and historical transactions.

**Order Payment Fields**

| Field | Type | Description |
|-------|------|-------------|
| `payment_method` | String | Payment method code (e.g., 'stripe', 'paypal') |
| `payment_method_name` | String | Display name of payment method |
| `payment_status` | String | Current payment status code |
| `integration_order_id` | String | External gateway order/payment ID |
| `grand_total` | Decimal | Total order amount |
| `currency` | String | ISO currency code |

**Database Relationship Diagram**

```mermaid
erDiagram
    order ||--o{ payment_transaction : "has"
    order ||--o{ order_activity : "has"
    
    order {
        int order_id PK
        string uuid
        string payment_method
        string payment_method_name
        string payment_status
        string integration_order_id
        decimal grand_total
        string currency
    }
    
    payment_transaction {
        int payment_transaction_id PK
        int payment_transaction_order_id FK
        string transaction_id
        decimal amount
        string transaction_type
        string payment_action
    }
    
    order_activity {
        int order_activity_id PK
        int order_activity_order_id FK
        string comment
        boolean customer_notified
        timestamp created_at
    }
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:7-99](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:46-78]()

## 4. Payment Processing Workflow

### 4.1 Checkout Process

The checkout process is managed through the checkout context, which handles payment method selection and order placement.

1. Payment methods are loaded from the server via the `getPaymentMethods` function
2. The customer selects a payment method, which is stored in the checkout context
3. When all checkout steps are completed, the order is placed via the `placeOrder` function
4. After order placement, payment processing begins based on the selected payment method

Sources: [packages/evershop/src/components/common/context/checkout.jsx]()

### 4.2 Stripe Payment Processing

Stripe payments use Elements for secure payment form rendering and client-side processing:

1. The `CheckoutForm` component renders Stripe Elements after order placement
2. A payment intent is created through the `createPaymentIntentApi`
3. Payment is confirmed with customer billing details
4. Payment status updates are handled through webhooks
   - `payment_intent.succeeded` for captured payments
   - `payment_intent.amount_capturable_updated` for authorized payments

The authorization/capture flow is controlled by the `stripePaymentMode` setting, which can be configured as either "capture" (automatic capture) or "authorize" (manual capture).

Sources: [packages/evershop/src/components/frontStore/stripe/checkout/CheckoutForm.jsx](), [packages/evershop/src/modules/stripe/api/createPaymentIntent/createPaymentIntent.js](), [packages/evershop/src/modules/stripe/pages/frontStore/checkout/Stripe.jsx]()

### 4.3 PayPal Payment Processing

PayPal payments involve redirecting the customer to PayPal to approve the payment:

1. A PayPal order is created with the order details through `paypalCreateOrder`
2. The customer is redirected to PayPal to approve the payment
3. Upon return, the payment is either authorized or captured based on the `paypalPaymentIntent` setting
4. Payment transactions are recorded in the database

The authorization/capture flow is controlled by the `paypalPaymentIntent` setting, which can be set to "CAPTURE" or "AUTHORIZE".

Sources: [packages/evershop/src/modules/paypal/api/paypalCreateOrder/[bodyParser]createOrder.js](), [packages/evershop/src/modules/paypal/api/paypalAuthorizePayment/[bodyParser]authorize.js](), [packages/evershop/src/modules/paypal/api/paypalCapturePayment/[bodyParser]capture.js]()

## 5. Admin Payment Management

### 5.1 Capturing Authorized Payments

For payments that were initially authorized but not captured, administrators can capture them later:

1. **PayPal**: The `PaypalCaptureButton` component allows capturing previously authorized PayPal payments
2. **Stripe**: Authorized Stripe payments can be captured through the admin interface

Sources: [packages/evershop/src/modules/paypal/pages/admin/orderEdit/PaypalCaptureButton.jsx](), [packages/evershop/src/modules/stripe/api/capturePaymentIntent/capturePaymentIntent.js]()

### 5.2 Refunding Payments

For completed payments, administrators can process refunds:

1. **Stripe**: The `StripeRefundButton` component provides a refund interface for processing refunds

Sources: [packages/evershop/src/modules/paypal/pages/admin/orderEdit/StripeRefundButton.jsx]()

## 6. Webhook Handling

Payment webhooks are crucial for asynchronous payment status updates:

### 6.1 Stripe Webhooks

The Stripe webhook handler ([packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js]()) processes several event types:

- `payment_intent.succeeded`: Updates the order status to "paid" and records the transaction
- `payment_intent.amount_capturable_updated`: Updates the order status to "authorized"
- `payment_intent.canceled`: Updates the order status to "canceled"

The webhook endpoint is secured using the `stripe-signature` header and the endpoint secret.

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js]()

## 7. Configuration

Payment gateways require proper configuration to function:

### 7.1 Stripe Configuration

- `stripePublishableKey`: The publishable API key from Stripe
- `stripeSecretKey`: The secret API key for server-side operations
- `stripeEndpointSecret`: Secret for validating webhook signatures
- `stripePaymentMode`: Payment mode ("capture" or "authorize")

### 7.2 PayPal Configuration

- `paypalPaymentStatus`: Enabled status (1 for enabled)
- `paypalPaymentIntent`: Payment intent ("CAPTURE" or "AUTHORIZE")
- Paypal API credentials (managed through the PayPal service)

## 8. Extending Payment System

The payment system can be extended to add new payment gateways or customize existing ones:

1. Create a new module in the `packages/evershop/src/modules/` directory
2. Implement the necessary APIs for payment processing
3. Create frontend components for payment method selection and form rendering
4. Register the payment method through the module bootstrap process

The PayPal module's bootstrap ([packages/evershop/src/modules/paypal/bootstrap.js]()) demonstrates how to register and validate a payment method.

Sources: [packages/evershop/src/modules/paypal/bootstrap.js]()

## 9. Error Handling

Payment integrations include robust error handling:

1. API responses follow consistent error status codes:
   - `INVALID_PAYLOAD` (400) for invalid requests
   - `INTERNAL_SERVER_ERROR` (500) for server errors
   
2. Frontend components display errors to customers using toast notifications

3. Transaction recording includes error states to maintain an audit trail

Sources: [packages/evershop/src/modules/paypal/api/paypalCreateOrder/[bodyParser]createOrder.js](), [packages/evershop/src/components/frontStore/stripe/checkout/CheckoutForm.jsx]()

## Related Pages

- For information about the overall checkout process, see [Checkout System](#3.2)
- For order management details, see [Order Management System](#3.3)

---

