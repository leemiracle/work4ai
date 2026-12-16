<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 18 Push Notifications and Order Reviews · fetched 2026-11-17 -->

# Push Notifications and Order Reviews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/js/experimental-products-app/changelog/64845-wooplug-6696-gate-the-customer-review-request-feature-behind-a](packages/js/experimental-products-app/changelog/64845-wooplug-6696-gate-the-customer-review-request-feature-behind-a)
- [plugins/woocommerce/client/legacy/css/order-review.scss](plugins/woocommerce/client/legacy/css/order-review.scss)
- [plugins/woocommerce/client/legacy/js/frontend/order-review.js](plugins/woocommerce/client/legacy/js/frontend/order-review.js)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-review-request.php](plugins/woocommerce/includes/emails/class-wc-email-customer-review-request.php)
- [plugins/woocommerce/src/Internal/OrderReviews/Endpoint.php](plugins/woocommerce/src/Internal/OrderReviews/Endpoint.php)
- [plugins/woocommerce/src/Internal/OrderReviews/ItemEligibility.php](plugins/woocommerce/src/Internal/OrderReviews/ItemEligibility.php)
- [plugins/woocommerce/src/Internal/OrderReviews/Meta.php](plugins/woocommerce/src/Internal/OrderReviews/Meta.php)
- [plugins/woocommerce/src/Internal/OrderReviews/Scheduler.php](plugins/woocommerce/src/Internal/OrderReviews/Scheduler.php)
- [plugins/woocommerce/src/Internal/OrderReviews/SubmissionHandler.php](plugins/woocommerce/src/Internal/OrderReviews/SubmissionHandler.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Controllers/NotificationPreferencesRestController.php](plugins/woocommerce/src/Internal/PushNotifications/Controllers/NotificationPreferencesRestController.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Controllers/PushNotificationRestController.php](plugins/woocommerce/src/Internal/PushNotifications/Controllers/PushNotificationRestController.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Dispatchers/InternalNotificationDispatcher.php](plugins/woocommerce/src/Internal/PushNotifications/Dispatchers/InternalNotificationDispatcher.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Notifications/NewOrderNotification.php](plugins/woocommerce/src/Internal/PushNotifications/Notifications/NewOrderNotification.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Notifications/NewReviewNotification.php](plugins/woocommerce/src/Internal/PushNotifications/Notifications/NewReviewNotification.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Notifications/Notification.php](plugins/woocommerce/src/Internal/PushNotifications/Notifications/Notification.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Notifications/StockNotification.php](plugins/woocommerce/src/Internal/PushNotifications/Notifications/StockNotification.php)
- [plugins/woocommerce/src/Internal/PushNotifications/PushNotifications.php](plugins/woocommerce/src/Internal/PushNotifications/PushNotifications.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationPreferencesService.php](plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationPreferencesService.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationProcessor.php](plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationProcessor.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationRetryHandler.php](plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationRetryHandler.php)
- [plugins/woocommerce/src/Internal/PushNotifications/Services/PendingNotificationStore.php](plugins/woocommerce/src/Internal/PushNotifications/Services/PendingNotificationStore.php)
- [plugins/woocommerce/templates/order/customer-review-order-empty.php](plugins/woocommerce/templates/order/customer-review-order-empty.php)
- [plugins/woocommerce/templates/order/customer-review-order-row.php](plugins/woocommerce/templates/order/customer-review-order-row.php)
- [plugins/woocommerce/templates/order/customer-review-order.php](plugins/woocommerce/templates/order/customer-review-order.php)
- [plugins/woocommerce/templates/order/star-rating.php](plugins/woocommerce/templates/order/star-rating.php)
- [plugins/woocommerce/tests/php/helpers/LoggerSpyTrait.php](plugins/woocommerce/tests/php/helpers/LoggerSpyTrait.php)
- [plugins/woocommerce/tests/php/includes/emails/class-wc-email-customer-review-request-test.php](plugins/woocommerce/tests/php/includes/emails/class-wc-email-customer-review-request-test.php)
- [plugins/woocommerce/tests/php/src/Internal/OrderReviews/EndpointTest.php](plugins/woocommerce/tests/php/src/Internal/OrderReviews/EndpointTest.php)
- [plugins/woocommerce/tests/php/src/Internal/OrderReviews/ItemEligibilityTest.php](plugins/woocommerce/tests/php/src/Internal/OrderReviews/ItemEligibilityTest.php)
- [plugins/woocommerce/tests/php/src/Internal/OrderReviews/SchedulerTest.php](plugins/woocommerce/tests/php/src/Internal/OrderReviews/SchedulerTest.php)
- [plugins/woocommerce/tests/php/src/Internal/OrderReviews/SubmissionHandlerTest.php](plugins/woocommerce/tests/php/src/Internal/OrderReviews/SubmissionHandlerTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Controllers/NotificationPreferencesRestControllerTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Controllers/NotificationPreferencesRestControllerTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Dispatchers/InternalNotificationDispatcherTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Dispatchers/InternalNotificationDispatcherTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Dispatchers/WpcomNotificationDispatcherTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Dispatchers/WpcomNotificationDispatcherTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/NewOrderNotificationTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/NewOrderNotificationTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/NewReviewNotificationTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/NewReviewNotificationTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/NotificationTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/NotificationTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/StockNotificationTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Notifications/StockNotificationTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/PushNotificationsTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/PushNotificationsTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/NotificationPreferencesServiceTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/NotificationPreferencesServiceTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/NotificationProcessorTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/NotificationProcessorTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/NotificationRetryHandlerTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/NotificationRetryHandlerTest.php)
- [plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/PendingNotificationStoreTest.php](plugins/woocommerce/tests/php/src/Internal/PushNotifications/Services/PendingNotificationStoreTest.php)

</details>



This section provides a high-level overview of two distinct but related systems in WooCommerce designed to increase merchant engagement and customer feedback: the **Push Notification** system for mobile applications and the **Order Reviews** feature for post-purchase feedback collection.

## Overview

The Push Notification system enables real-time alerts for merchants regarding store events (orders, reviews, stock changes) via the WooCommerce mobile app. The Order Reviews system automates the collection of product reviews by sending scheduled emails to customers after a purchase, providing a dedicated landing page for feedback.

Both systems leverage the [Action Scheduler](https://github.com/woocommerce/woocommerce/wiki/3.3-Installation-and-Update-System) for reliability and are gated by the WooCommerce Feature Management system [plugins/woocommerce/src/Internal/PushNotifications/PushNotifications.php:140-143]().

---

## Push Notifications

The push notification infrastructure is built to bridge local WordPress events with the WordPress.com (WPCOM) notification service, which then delivers alerts to mobile devices. It requires an active Jetpack connection to function [plugins/woocommerce/src/Internal/PushNotifications/PushNotifications.php:148-151]().

### System Architecture

The system uses a "collect and dispatch" pattern. Notifications are triggered by store events, stored in a `PendingNotificationStore`, and dispatched during the WordPress `shutdown` hook to avoid blocking the main request [plugins/woocommerce/src/Internal/PushNotifications/Services/PendingNotificationStore.php:105-108]().

### Key Components
| Component | Responsibility |
|---|---|
| `PushNotifications` | Main entry point; registers triggers and controllers [plugins/woocommerce/src/Internal/PushNotifications/PushNotifications.php:33-65](). |
| `NotificationProcessor` | Orchestrates the delivery logic, including preference filtering and WPCOM dispatching [plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationProcessor.php:26-57](). |
| `Notification` | Abstract base class for types like `NewOrderNotification`, `NewReviewNotification`, and `StockNotification` [plugins/woocommerce/src/Internal/PushNotifications/Notifications/Notification.php:19-29](). |
| `PushTokenRestController` | Manages device tokens via REST API for mobile app registration [plugins/woocommerce/src/Internal/PushNotifications/PushNotifications.php:83](). |

### Code-to-Entity Mapping: Push Notification Flow

This diagram illustrates how code entities interact to move a notification from a local trigger to the external dispatcher.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Trigger["Store Event (New Order)"]
        Filter["User Preferences"]
        Queue["Pending Queue"]
        Retry["Retry Logic"]
    end

    subgraph "Code Entity Space"
        T1["NewOrderNotificationTrigger"]
        N1["NewOrderNotification"]
        PNS["PendingNotificationStore"]
        NP["NotificationProcessor"]
        NRH["NotificationRetryHandler"]
        WND["WpcomNotificationDispatcher"]
    end

    Trigger --> T1
    T1 -- "instantiates" --> N1
    N1 -- "added to" --> PNS
    PNS -- "shutdown hook" --> NP
    NP -- "calls" --> WND
    WND -- "failure" --> NRH
    NRH -- "Action Scheduler" --> NP
    NP -- "consults" --> Filter
```
**Sources:** [plugins/woocommerce/src/Internal/PushNotifications/PushNotifications.php:86-93](), [plugins/woocommerce/src/Internal/PushNotifications/Services/PendingNotificationStore.php:90-109](), [plugins/woocommerce/src/Internal/PushNotifications/Services/NotificationProcessor.php:125-189]()

For deep technical details on tokens, data stores, and notification types, see [Push Notifications](#18.1).

---

## Order Reviews

The Order Reviews feature automates the process of requesting product reviews from customers. It replaces the standard "completed order" workflow with a delayed, dedicated request for feedback.

### Feedback Loop Lifecycle
1.  **Scheduling**: When an order reaches a specific status, a `Scheduler` queues a `WC_Email_Customer_Review_Request` [plugins/woocommerce/includes/emails/class-wc-email-customer-review-request.php:41]().
2.  **Email**: The customer receives an email with a unique link containing an order key for authentication [plugins/woocommerce/includes/emails/class-wc-email-customer-review-request.php:136-149]().
3.  **Landing Page**: The link leads to a WooCommerce-managed `Endpoint` (shortcode-based) where customers can rate and review multiple items from their order [plugins/woocommerce/src/Internal/OrderReviews/Endpoint.php:41-56]().
4.  **Submission**: The `SubmissionHandler` processes the feedback and creates standard WordPress comments/reviews [plugins/woocommerce/templates/order/customer-review-order.php:130-140]().

### Key Components
| Component | Responsibility |
|---|---|
| `ItemEligibility` | Determines if a specific product in an order is eligible for review (e.g., not already reviewed) [plugins/woocommerce/templates/order/customer-review-order.php:51-55](). |
| `Endpoint` | Manages the custom rewrite rules and host page for the review form [plugins/woocommerce/src/Internal/OrderReviews/Endpoint.php:68-82](). |
| `WC_Email_Customer_Review_Request` | Handles email template rendering and configurable delays [plugins/woocommerce/includes/emails/class-wc-email-customer-review-request.php:91-107](). |

### Code-to-Entity Mapping: Review Request System

```mermaid
graph LR
    subgraph "Natural Language Space"
        Purchase["Customer Purchase"]
        Delay["Wait Period (e.g. 7 days)"]
        Form["Review Form"]
        Storage["Review Database"]
    end

    subgraph "Code Entity Space"
        S1["OrderReviews\Scheduler"]
        E1["WC_Email_Customer_Review_Request"]
        EP["OrderReviews\Endpoint"]
        SH["OrderReviews\SubmissionHandler"]
        WPC["WP_Comment"]
    end

    Purchase --> S1
    S1 -- "schedules" --> E1
    E1 -- "links to" --> EP
    EP -- "POST to" --> SH
    SH -- "creates" --> WPC
```
**Sources:** [plugins/woocommerce/src/Internal/OrderReviews/Endpoint.php:41-82](), [plugins/woocommerce/includes/emails/class-wc-email-customer-review-request.php:136-149](), [plugins/woocommerce/templates/order/customer-review-order.php:130-140]()

For details on item eligibility, submission handling, and the frontend review interface, see [Order Reviews](#18.2).

---

