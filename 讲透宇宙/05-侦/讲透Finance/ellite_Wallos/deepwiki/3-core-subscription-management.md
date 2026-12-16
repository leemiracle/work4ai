<!-- source: DeepWiki mcp.deepwiki.com · repo ellite/Wallos · page 3 Core Subscription Management · fetched 2026-11-12 -->

# Core Subscription Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/payment_methods/set_payment_methods.php](api/payment_methods/set_payment_methods.php)
- [api/subscriptions/set_subscriptions.php](api/subscriptions/set_subscriptions.php)
- [endpoints/payments/add.php](endpoints/payments/add.php)
- [endpoints/subscription/add.php](endpoints/subscription/add.php)
- [endpoints/subscription/get.php](endpoints/subscription/get.php)
- [endpoints/subscriptions/get.php](endpoints/subscriptions/get.php)
- [endpoints/user/save_user.php](endpoints/user/save_user.php)
- [includes/list_subscriptions.php](includes/list_subscriptions.php)
- [index.php](index.php)
- [scripts/dashboard.js](scripts/dashboard.js)
- [scripts/i18n/nl.js](scripts/i18n/nl.js)
- [scripts/subscriptions.js](scripts/subscriptions.js)
- [stats.php](stats.php)
- [subscriptions.php](subscriptions.php)

</details>



The Core Subscription Management module is the central component of Wallos that handles the creation, modification, tracking, and visualization of subscription data. This document covers the main functionality, data structures, and processes related to managing subscriptions within the system.

For details on the primary subscription interface, see [Subscription Dashboard](#3.1). For information about how subscriptions are visualized in the calendar, see [Calendar View](#3.2). For details on subscription statistics, see [Statistics & Reports](#3.3).

## Overview and Purpose

The Core Subscription Management system provides the foundation for tracking recurring payments across different services. It allows users to:

- Add, edit, delete, and clone subscription records.
- Track payment cycles and renewal dates.
- Organize subscriptions by categories, payment methods, and household members.
- Filter and sort subscriptions based on various criteria.
- Handle both automatic and manual renewals.
- Track active and inactive subscriptions.

```mermaid
graph TD
    subgraph "Core Subscription Management System"
        A["Subscription Entity"] --> B["CRUD Operations"]
        A --> C["Display & Listing"]
        A --> D["Calculation Engine"]
        
        B --> B1["endpoints/subscription/add.php"]
        B --> B2["endpoints/subscription/get.php"]
        B --> B3["endpoints/subscription/renew.php"]
        B --> B4["scripts/subscriptions.js"]
        
        C --> C1["includes/list_subscriptions.php"]
        C --> C2["index.php (Dashboard)"]
        C --> C3["endpoints/subscriptions/get.php (Filtering)"]
        
        D --> D1["getBillingCycle()"]
        D --> D2["getSubscriptionProgress()"]
        D --> D3["getPricePerMonth()"]
        D --> D4["getPriceConverted()"]
    end
    
    E["User Interface (scripts/subscriptions.js)"] --> A
    A --> F["SQLite Database (subscriptions table)"]
    A --> G["includes/stats_calculations.php"]
```

Sources: [index.php:1-104](), [includes/list_subscriptions.php:1-161](), [endpoints/subscription/add.php:1-180]()

## Subscription Data Model

The subscription entity is the core data structure in Wallos. It captures all essential information about a recurring service payment stored in the `subscriptions` table.

### Key Attributes

```mermaid
classDiagram
    class Subscription {
        +id: Integer
        +name: String
        +logo: String
        +price: Float
        +currency_id: Integer
        +next_payment: Date
        +auto_renew: Boolean
        +start_date: Date
        +frequency: Integer
        +cycle: Integer
        +notes: String
        +payment_method_id: Integer
        +payer_user_id: Integer
        +category_id: Integer
        +notify: Boolean
        +notify_days_before: Integer
        +inactive: Boolean
        +url: String
        +cancellation_date: Date
        +replacement_subscription_id: Integer
    }
```

Sources: [endpoints/subscription/get.php:16-37](), [endpoints/subscriptions/get.php:175-210]()

### Field Descriptions

| Field | Description | Usage |
|-------|-------------|-------|
| `name` | Name of the subscription service | Required [endpoints/subscription/get.php:17]() |
| `logo` | Path to the subscription logo image | Optional [endpoints/subscription/get.php:18]() |
| `price` | Cost of the subscription | Required [endpoints/subscription/get.php:21]() |
| `currency_id` | Reference to the currency used | Required [endpoints/subscription/get.php:22]() |
| `next_payment` | Date when the next payment is due | Required [endpoints/subscription/get.php:25]() |
| `auto_renew` | Whether the subscription automatically renews | Boolean [endpoints/subscription/get.php:23]() |
| `frequency` | Number of time units in the billing cycle | Integer [endpoints/subscription/get.php:26]() |
| `cycle` | Type of time unit (1:Day, 2:Week, 3:Month, 4:Year, 5:One-time) | Required [includes/list_subscriptions.php:7-18]() |
| `payment_method_id` | Reference to the payment method used | Required [endpoints/subscription/get.php:29]() |
| `category_id` | Reference to the subscription category | Required [endpoints/subscription/get.php:31]() |
| `inactive` | Whether the subscription is no longer active | Boolean [endpoints/subscription/get.php:33]() |
| `replacement_subscription_id` | Reference to a replacement subscription | Optional [endpoints/subscription/get.php:37]() |

Sources: [endpoints/subscription/get.php:1-48](), [includes/list_subscriptions.php:5-19]()

## Subscription Creation and Modification

### Adding and Editing Subscriptions

Subscriptions are managed via the `subscriptions.js` frontend script which interacts with backend endpoints. The `addSubscription()` and `openEditSubscription()` functions handle the modal UI [scripts/subscriptions.js:140-174]().

```mermaid
sequenceDiagram
    participant User
    participant JS as "scripts/subscriptions.js"
    participant Endpoint as "endpoints/subscription/add.php" 
    participant DB as "SQLite Database"
    
    User->>JS: Click "Add" or "Edit"
    JS->>JS: fillEditFormFields() or resetForm()
    User->>JS: Submit Form
    JS->>Endpoint: POST data
    Endpoint->>Endpoint: resizeAndUploadLogo()
    Endpoint->>DB: INSERT/UPDATE subscriptions
    DB-->>Endpoint: Success
    Endpoint-->>JS: JSON response
```

Sources: [scripts/subscriptions.js:140-174](), [endpoints/subscription/add.php:142-191]()

### Logo Management

The system provides robust logo handling during subscription creation:
- **Logo Fetching**: `getLogoFromUrl` uses cURL with SSRF protection to download logos and validates IP addresses against private ranges [endpoints/subscription/add.php:29-89]().
- **Image Processing**: Logos are resized to standard dimensions (135x42), can have backgrounds removed via GD, and are cropped of transparent margins [endpoints/subscription/add.php:91-140]().

Sources: [endpoints/subscription/add.php:29-160]()

### Manual Renewal

For subscriptions where `auto_renew` is set to 0, the system tracks them as manual renewals. Overdue subscriptions are specifically identified on the dashboard if they are not set to auto-renew and the `next_payment` date has passed [index.php:84-91]().

Sources: [index.php:84-91](), [scripts/subscriptions.js:106-109]()

## Subscription Display and Organization

### Dashboard Listing

The main dashboard (`index.php`) fetches upcoming and overdue subscriptions. Overdue subscriptions are defined as enabled manual renewal subscriptions where `next_payment < date('now')` [index.php:84-91]().

For a detailed breakdown of the dashboard features, see [Subscription Dashboard](#3.1).

### Filtering and Sorting

The `endpoints/subscriptions/get.php` endpoint handles dynamic filtering and sorting:
- **Filters**: Categories, payment methods, household members, and active/inactive states [endpoints/subscriptions/get.php:41-115]().
- **Sorting**: Supported criteria include `name`, `next_payment`, `price`, and `renewal_type` [endpoints/subscriptions/get.php:121-135]().
- **Ordering**: The system can be configured to push disabled subscriptions to the bottom of the list [endpoints/subscriptions/get.php:138-151]().

Sources: [endpoints/subscriptions/get.php:33-157](), [index.php:75-91]()

## Subscription Calculations

The logic for calculating subscription metrics is centralized in `includes/list_subscriptions.php`.

### Billing and Progress

- **Billing Cycle String**: `getBillingCycle` returns localized strings like "Monthly" or "2 weeks" [includes/list_subscriptions.php:5-19]().
- **Progress Tracking**: `getSubscriptionProgress` calculates the percentage of the current billing period elapsed by walking back cycles from the next payment date [includes/list_subscriptions.php:21-62]().

### Financial Normalization

To compare subscriptions with different frequencies, Wallos normalizes costs:
- **Monthly Cost**: `getPricePerMonth` calculates the cost per 30-day period based on the billing cycle [includes/list_subscriptions.php:64-82]().
- **Currency Conversion**: `getPriceConverted` uses the `rate` stored in the `currencies` table to convert amounts to the user's main currency [includes/list_subscriptions.php:85-99]().

Sources: [includes/list_subscriptions.php:5-120]()

## Integration with Other Systems

- **Statistics**: Data is aggregated in `includes/stats_calculations.php` to generate reports on monthly/yearly spending [index.php:94](). For details, see [Statistics & Reports](#3.3).
- **Calendar**: The `next_payment` field is used to populate the calendar view [index.php:75](). For details, see [Calendar View](#3.2).
- **AI Recommendations**: Subscriptions are analyzed to generate savings recommendations, which can be viewed and managed on the dashboard [index.php:96-102](), [scripts/dashboard.js:17-48]().
- **Currency Updates**: Exchange rates are updated via `endpoints/user/save_user.php` using external providers like Fixer [endpoints/user/save_user.php:11-55]().

Sources: [index.php:93-102](), [endpoints/user/save_user.php:11-55](), [scripts/dashboard.js:17-48]()

---

