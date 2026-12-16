<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 3 Subscription System · fetched 2026-11-17 -->

# Subscription System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/cron/subscription.php](upload/admin/controller/cron/subscription.php)
- [upload/admin/controller/mail/subscription.php](upload/admin/controller/mail/subscription.php)
- [upload/admin/controller/sale/order.php](upload/admin/controller/sale/order.php)
- [upload/admin/controller/sale/subscription.php](upload/admin/controller/sale/subscription.php)
- [upload/admin/language/en-gb/sale/order.php](upload/admin/language/en-gb/sale/order.php)
- [upload/admin/language/en-gb/sale/subscription.php](upload/admin/language/en-gb/sale/subscription.php)
- [upload/admin/model/sale/order.php](upload/admin/model/sale/order.php)
- [upload/admin/model/sale/returns.php](upload/admin/model/sale/returns.php)
- [upload/admin/model/sale/subscription.php](upload/admin/model/sale/subscription.php)
- [upload/admin/view/template/sale/order_info.twig](upload/admin/view/template/sale/order_info.twig)
- [upload/admin/view/template/sale/order_invoice.twig](upload/admin/view/template/sale/order_invoice.twig)
- [upload/admin/view/template/sale/order_shipping.twig](upload/admin/view/template/sale/order_shipping.twig)
- [upload/admin/view/template/sale/subscription_info.twig](upload/admin/view/template/sale/subscription_info.twig)
- [upload/catalog/controller/account/download.php](upload/catalog/controller/account/download.php)
- [upload/catalog/controller/account/order.php](upload/catalog/controller/account/order.php)
- [upload/catalog/controller/account/returns.php](upload/catalog/controller/account/returns.php)
- [upload/catalog/controller/account/reward.php](upload/catalog/controller/account/reward.php)
- [upload/catalog/controller/account/subscription.php](upload/catalog/controller/account/subscription.php)
- [upload/catalog/controller/account/transaction.php](upload/catalog/controller/account/transaction.php)
- [upload/catalog/controller/api/cart.php](upload/catalog/controller/api/cart.php)
- [upload/catalog/controller/api/customer.php](upload/catalog/controller/api/customer.php)
- [upload/catalog/controller/api/order.php](upload/catalog/controller/api/order.php)
- [upload/catalog/controller/mail/subscription.php](upload/catalog/controller/mail/subscription.php)
- [upload/catalog/language/en-gb/account/order.php](upload/catalog/language/en-gb/account/order.php)
- [upload/catalog/language/en-gb/account/subscription.php](upload/catalog/language/en-gb/account/subscription.php)
- [upload/catalog/model/account/subscription.php](upload/catalog/model/account/subscription.php)
- [upload/catalog/model/checkout/order.php](upload/catalog/model/checkout/order.php)
- [upload/catalog/model/checkout/subscription.php](upload/catalog/model/checkout/subscription.php)
- [upload/system/helper/db_schema.php](upload/system/helper/db_schema.php)

</details>



The OpenCart Subscription System enables merchants to sell products with recurring payments, supporting services like memberships, software-as-a-service (SaaS), and installment plans. This system integrates with the order processing system, payment gateways, and customer account management to provide a complete subscription lifecycle management solution.

## Subscription System Architecture

The Subscription System is built around several key components that manage plan definitions, the active subscription records, and the automated renewal logic.

### Core Components and Code Entities

The following diagram maps natural language concepts to the specific PHP classes and database structures used in the codebase.

```mermaid
flowchart TD
    subgraph "Logic Layer (Code Entities)"
        AdminSub["Opencart\Admin\Controller\Sale\Subscription"]
        CatalogSub["Opencart\Catalog\Model\Checkout\Subscription"]
        CronSub["Opencart\Admin\Controller\Cron\Subscription"]
        CatalogOrderModel["Opencart\Catalog\Model\Checkout\Order"]
        AdminOrderController["Opencart\Admin\Controller\Sale\Order"]
        AdminOrderModel["Opencart\Admin\Model\Sale\Order"]
        CatalogApiOrder["Opencart\Catalog\Controller\Api\Order"]
        CatalogApiCart["Opencart\Catalog\Controller\Api\Cart"]
    end

    subgraph "Data Layer (Database Tables)"
        T_Sub["oc_subscription"]
        T_Plan["oc_subscription_plan"]
        T_Prod["oc_subscription_product"]
        T_Hist["oc_subscription_history"]
        T_Order["oc_order"]
    end

    subgraph "Concepts"
        Plan["Subscription Plan (Terms)"]
        ActiveSub["Active Subscription Instance"]
        Renewal["Cron-based Renewal"]
        OrderCreation["Order Creation"]
        CartManagement["Cart Management"]
    end

    Plan <--> T_Plan
    Plan <--> AdminSub
    ActiveSub <--> T_Sub
    ActiveSub <--> CatalogSub
    Renewal <--> CronSub
    T_Sub -- "has many" --> T_Prod
    T_Sub -- "logs to" --> T_Hist
    OrderCreation <--> CatalogOrderModel
    OrderCreation <--> AdminOrderController
    OrderCreation <--> AdminOrderModel
    OrderCreation <--> CatalogApiOrder
    CartManagement <--> CatalogApiCart
    T_Order -- "links to" --> T_Sub : "subscription_id"
    T_Sub -- "created from" --> T_Order : "order_id"
```

Sources:
- [upload/admin/controller/sale/subscription.php:8-10]()
- [upload/catalog/model/checkout/subscription.php:10-12]()
- [upload/admin/controller/cron/subscription.php:1-10]()
- [upload/system/helper/db_schema.php:1100-1154]()
- [upload/catalog/model/checkout/order.php:10-12]()
- [upload/admin/controller/sale/order.php:8-10]()
- [upload/admin/model/sale/order.php:8-10]()
- [upload/catalog/controller/api/order.php:9-11]()
- [upload/catalog/controller/api/cart.php:9-11]()
- [upload/system/helper/db_schema.php:92-93]()

### Key Data Structures

| Field | Description | Source |
|-------|-------------|--------|
| `trial_price` | Price charged during the trial period. | [upload/system/helper/db_schema.php:1113-1113]() |
| `trial_frequency` | Unit of time for trial (day, week, month, year). | [upload/system/helper/db_schema.php:1115-1115]() |
| `trial_cycle` | Number of frequency units between trial payments. | [upload/system/helper/db_schema.php:1116-1116]() |
| `trial_duration` | Total number of trial payments to be made. | [upload/system/helper/db_schema.php:1117-1117]() |
| `date_next` | The calculated date for the next automated billing attempt. | [upload/system/helper/db_schema.php:1126-1126]() |
| `remaining` | Number of non-trial payments left in the subscription. | [upload/system/helper/db_schema.php:1125-1125]()
| `subscription_id` | Primary key for the subscription record. | [upload/system/helper/db_schema.php:1100-1100]()
| `order_id` | The ID of the initial order that created the subscription. | [upload/system/helper/db_schema.php:1101-1101]()
| `subscription_plan_id` | The ID of the associated subscription plan. | [upload/system/helper/db_schema.php:1108-1108]()
| `price` | The regular price of the subscription. | [upload/system/helper/db_schema.php:1121-1121]()
| `frequency` | Unit of time for regular billing (day, week, month, year). | [upload/system/helper/db_schema.php:1123-1123]()
| `cycle` | Number of frequency units between regular payments. | [upload/system/helper/db_schema.php:1124-1124]()
| `duration` | Total number of regular payments to be made. | [upload/system/helper/db_schema.php:1125-1125]()

Sources:
- [upload/system/helper/db_schema.php:1100-1154]()

## Subscription Lifecycle and Billing Logic

Subscriptions transition through various states (Active, Expired, Canceled) based on payment success and duration limits.

### Creation Flow
When a product with a subscription plan is purchased, `Opencart\Catalog\Model\Checkout\Subscription::addSubscription` is called [upload/catalog/model/checkout/subscription.php:58-58](). This method calculates the initial `date_next` and sets the `trial_remaining` or `remaining` counters based on the plan definition [upload/catalog/model/checkout/subscription.php:59-75](). The `subscription_id` is then stored in the `oc_order` table for the initial order [upload/catalog/model/checkout/order.php:92-93]().

### Automated Renewal (Cron)
The system relies on a background task to process renewals. The `Opencart\Admin\Controller\Cron\Subscription` controller [upload/admin/controller/cron/subscription.php:1-10]() is responsible for identifying subscriptions where `date_next <= NOW()`. This controller would typically be invoked by a system cron job.

```mermaid
sequenceDiagram
    participant CronJob as "System Cron Job"
    participant CronController as "Opencart\Admin\Controller\Cron\Subscription"
    participant SubModel as "Opencart\Admin\Model\Sale\Subscription"
    participant OrderModel as "Opencart\Catalog\Model\Checkout\Order"
    participant PaymentExtension as "Payment Gateway Extension"

    CronJob->>CronController: Execute `index()`
    CronController->>SubModel: `getSubscriptions()` (filter by `date_next <= NOW()`)
    activate SubModel
    SubModel-->>CronController: List of due subscriptions
    deactivate SubModel

    loop For each due subscription
        CronController->>OrderModel: `addOrder()` (create new order for renewal)
        activate OrderModel
        OrderModel-->>CronController: `order_id` of new renewal order
        deactivate OrderModel

        CronController->>PaymentExtension: `recurringPayment()` (attempt payment)
        activate PaymentExtension
        alt Payment Successful
            PaymentExtension-->>CronController: Success
            CronController->>SubModel: `editDateNext()` (update next billing date)
            CronController->>SubModel: `editRemaining()` (decrement remaining cycles)
            CronController->>SubModel: `addHistory()` (log success)
        else Payment Failed
            PaymentExtension-->>CronController: Failure
            CronController->>SubModel: `addHistory()` (log failure)
            CronController->>SubModel: Update subscription status (e.g., "Failed")
        end
    end
```

Sources:
- [upload/catalog/model/checkout/subscription.php:198-240]()
- [upload/admin/model/sale/subscription.php:50-72]()
- [upload/catalog/model/checkout/order.php:92-93]()
- [upload/admin/controller/cron/subscription.php:1-10]()

## Trial Periods and Billing Cycles

The billing logic distinguishes between "Trial" and "Regular" phases.

1.  **Trial Phase**: If `trial_status` is enabled and `trial_duration > 0`, the system uses `trial_price`, `trial_frequency`, and `trial_cycle` to calculate intervals [upload/catalog/model/checkout/subscription.php:59-61](). The `trial_remaining` field tracks the number of trial payments left [upload/catalog/model/checkout/subscription.php:60-60]().
2.  **Transition**: Once `trial_remaining` reaches 0, the system switches to the regular `price`, `frequency`, and `cycle` settings [upload/catalog/model/checkout/subscription.php:62-64](). The `remaining` field tracks the number of regular payments left [upload/catalog/model/checkout/subscription.php:63-63]().
3.  **Calculation**: Next dates are calculated using PHP's `strtotime` with the frequency and cycle (e.g., `+1 month`) [upload/catalog/model/checkout/subscription.php:71-73]().

Sources:
- [upload/catalog/model/checkout/subscription.php:58-85]()
- [upload/system/helper/db_schema.php:1113-1123]()

## Administrative Management

Administrators manage subscriptions via `Admin\Controller\Sale\Subscription` [upload/admin/controller/sale/subscription.php:8-10]().

### Key Admin Functions
*   **Filtering**: Subscriptions can be filtered by `subscription_id`, `order_id`, `customer`, and `subscription_status_id` [upload/admin/controller/sale/subscription.php:17-52](). The `getList()` method in `Opencart\Admin\Controller\Sale\Subscription` constructs the filter data for retrieving subscriptions [upload/admin/controller/sale/subscription.php:124-208]().
*   **History**: Every automated action or manual status change is recorded in the history table via `addHistory` [upload/admin/model/sale/subscription.php:30-30]().
*   **Order Linking**: Subscriptions are tied to specific order products. The admin view uses `getSubscriptionByOrderProductId` to link a line item in an order to its recurring profile [upload/admin/model/sale/subscription.php:137-148](). The `admin/view/template/sale/order_info.twig` template displays subscription information within an order, including a link to edit the subscription [upload/admin/view/template/sale/order_info.twig:131-136]().

### Subscription Info View
The `sale/subscription_info.twig` template [upload/admin/view/template/sale/subscription_info.twig:1-15065]() displays the current state of a subscription, including the calculated next payment date and the payment method details stored as JSON [upload/admin/model/sale/subscription.php:113-114](). It also allows administrators to view and potentially modify subscription details.

Sources:
- [upload/admin/controller/sale/subscription.php:14-105]()
- [upload/admin/model/sale/subscription.php:108-119]()
- [upload/admin/view/template/sale/order_info.twig:131-136]()
- [upload/admin/view/template/sale/subscription_info.twig:1-15065]()
- [upload/admin/controller/sale/subscription.php:124-208]()

## Customer Self-Service

Customers can view and manage their subscriptions through their account dashboard.

*   **List View**: Handled by `Opencart\Catalog\Controller\Account\Subscription::index` [upload/catalog/controller/account/subscription.php:14-14](). This controller loads the `account/subscription` language file [upload/catalog/controller/account/subscription.php:15-15]() and retrieves subscriptions using `Opencart\Catalog\Model\Account\Subscription::getSubscriptions` [upload/catalog/model/account/subscription.php:1-50]().
*   **Detail View**: Shows payment history and terms [upload/catalog/controller/account/subscription.php:116-116]().
*   **Cancellation**: If the payment extension supports it, customers can trigger a cancellation which updates the status in `oc_subscription` to the configured "Canceled" status ID.

Sources:
- [upload/catalog/controller/account/subscription.php:14-132]()
- [upload/catalog/model/account/subscription.php:1-50]()
- [upload/catalog/controller/account/subscription.php:15-15]()

---

