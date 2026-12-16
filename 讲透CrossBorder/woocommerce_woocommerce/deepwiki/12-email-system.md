<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 12 Email System · fetched 2026-11-17 -->

# Email System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce/includes/class-wc-background-emailer.php](plugins/woocommerce/includes/class-wc-background-emailer.php)
- [plugins/woocommerce/includes/class-wc-emails.php](plugins/woocommerce/includes/class-wc-emails.php)
- [plugins/woocommerce/includes/emails/class-wc-email-cancelled-order.php](plugins/woocommerce/includes/emails/class-wc-email-cancelled-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-cancelled-order.php](plugins/woocommerce/includes/emails/class-wc-email-customer-cancelled-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-completed-order.php](plugins/woocommerce/includes/emails/class-wc-email-customer-completed-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-failed-order.php](plugins/woocommerce/includes/emails/class-wc-email-customer-failed-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-invoice.php](plugins/woocommerce/includes/emails/class-wc-email-customer-invoice.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-note.php](plugins/woocommerce/includes/emails/class-wc-email-customer-note.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-on-hold-order.php](plugins/woocommerce/includes/emails/class-wc-email-customer-on-hold-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-processing-order.php](plugins/woocommerce/includes/emails/class-wc-email-customer-processing-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-customer-refunded-order.php](plugins/woocommerce/includes/emails/class-wc-email-customer-refunded-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-failed-order.php](plugins/woocommerce/includes/emails/class-wc-email-failed-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email-new-order.php](plugins/woocommerce/includes/emails/class-wc-email-new-order.php)
- [plugins/woocommerce/includes/emails/class-wc-email.php](plugins/woocommerce/includes/emails/class-wc-email.php)
- [plugins/woocommerce/src/Internal/Email/DeferredEmailQueue.php](plugins/woocommerce/src/Internal/Email/DeferredEmailQueue.php)
- [plugins/woocommerce/src/Internal/EmailEditor/WCTransactionalEmails/WCTransactionalEmails.php](plugins/woocommerce/src/Internal/EmailEditor/WCTransactionalEmails/WCTransactionalEmails.php)
- [plugins/woocommerce/templates/emails/block/customer-review-request.php](plugins/woocommerce/templates/emails/block/customer-review-request.php)
- [plugins/woocommerce/templates/emails/customer-review-request.php](plugins/woocommerce/templates/emails/customer-review-request.php)
- [plugins/woocommerce/templates/emails/plain/customer-review-request.php](plugins/woocommerce/templates/emails/plain/customer-review-request.php)
- [plugins/woocommerce/tests/legacy/unit-tests/email/emails.php](plugins/woocommerce/tests/legacy/unit-tests/email/emails.php)
- [plugins/woocommerce/tests/php/src/Internal/Email/DeferredEmailQueueTest.php](plugins/woocommerce/tests/php/src/Internal/Email/DeferredEmailQueueTest.php)

</details>



The WooCommerce Email System is responsible for generating and delivering transactional emails to both customers and administrators. It has evolved from a traditional PHP template-based system into a modern architecture that supports deferred sending via Action Scheduler and a block-based email editor.

## System Overview

The email system is orchestrated by the `WC_Emails` class, which loads individual email types (represented by subclasses of `WC_Email`) and hooks them into WooCommerce lifecycle events.

### Core Architecture
- **`WC_Emails`**: The main controller that initializes the mailer, manages the collection of available emails, and handles the triggering of notifications [plugins/woocommerce/includes/class-wc-emails.php:26-33]().
- **`WC_Email`**: The abstract base class that provides common functionality for all emails, including settings management, template rendering, CSS inlining, and recipient handling [plugins/woocommerce/includes/emails/class-wc-email.php:33-144]().
- **Deferred Sending**: To prevent email delivery from slowing down web requests, WooCommerce can defer sending using the `DeferredEmailQueue`. This system schedules tasks via Action Scheduler [plugins/woocommerce/src/Internal/Email/DeferredEmailQueue.php:11-19]().

### Transactional Email Workflow

The following diagram illustrates how a system event (like an order status change) traverses the email system to result in a sent message.

```mermaid
graph TD
    subgraph "Event Layer"
        A["woocommerce_order_status_pending_to_processing"] --> B["WC_Emails::init_transactional_emails"]
    end

    subgraph "Dispatch Layer"
        B -- "if deferred" --> C["DeferredEmailQueue::push"]
        C --> D["Action Scheduler (AS_HOOK)"]
        D --> E["DeferredEmailQueue::send_queued_transactional_email"]
        B -- "if synchronous" --> F["WC_Emails::send_transactional_email"]
        E --> G["do_action(filter_notification)"]
        F --> G
    end

    subgraph "Email Entity Layer"
        G --> H["WC_Email_New_Order::trigger"]
        H --> I["WC_Email::send"]
        I --> J["wp_mail()"]
    end
```

**Sources:** [plugins/woocommerce/includes/class-wc-emails.php:91-148](), [plugins/woocommerce/src/Internal/Email/DeferredEmailQueue.php:71-89](), [plugins/woocommerce/includes/emails/class-wc-email-new-order.php:43-55]()

---

## Classic Email System

The classic system relies on PHP templates located in `templates/emails/`. Each email type is a standalone class that defines its own triggers and content.

- **Email Types**: Includes `WC_Email_New_Order` [plugins/woocommerce/includes/emails/class-wc-email-new-order.php:26](), `WC_Email_Customer_Invoice` [plugins/woocommerce/includes/emails/class-wc-email-customer-invoice.php:29](), and `WC_Email_Customer_Refunded_Order` [plugins/woocommerce/includes/emails/class-wc-email-customer-refunded-order.php:26]().
- **Templates**: Supports HTML, Plain Text, and Multipart formats. Styles are automatically inlined using the `CssInliner` utility [plugins/woocommerce/includes/emails/class-wc-email.php:11-13]().

For details, see [Classic Email System](#12.1).

---

## Email Editor Integration

WooCommerce is transitioning to a block-based email editor, allowing merchants to customize transactional emails using the WordPress Block Editor interface.

- **`WCTransactionalEmails`**: Manages the registration of core email types for the block editor, such as `cancelled_order`, `customer_invoice`, and `new_order` [plugins/woocommerce/src/Internal/EmailEditor/WCTransactionalEmails/WCTransactionalEmails.php:22-39]().
- **`BlockEmailRenderer`**: Responsible for converting block content into email-safe HTML [plugins/woocommerce/includes/emails/class-wc-email.php:8]().
- **Personalization**: The `TransactionalEmailPersonalizer` handles the replacement of dynamic placeholders (e.g., `{order_number}`) within block-based content [plugins/woocommerce/includes/emails/class-wc-email.php:9]().

For details, see [Email Editor Integration](#12.2).

---

## Email Settings and Preview

Email configuration is managed through the WooCommerce Settings API, while previews allow developers and merchants to visualize emails without triggering real transactions.

- **Settings**: Handled by `WC_Settings_Emails`, which integrates into the "Emails" tab in WooCommerce settings.
- **Preview Engine**: Uses a REST API controller to render email content into an iframe for safe viewing within the admin UI.
- **Placeholders**: The system supports extensive string replacement via `WC_Email::format_string`, processing both modern placeholders and legacy find/replace arrays [plugins/woocommerce/includes/emails/class-wc-email.php:251-264]().

For details, see [Email Settings and Preview](#12.3).

---

## Code Entity Map

The following diagram maps high-level system concepts to the specific PHP classes and hooks used in the codebase.

```mermaid
classDiagram
    class WC_Emails {
        <<Singleton>>
        +instance()
        +init_transactional_emails()
        +send_transactional_email()
    }
    class WC_Email {
        <<Abstract>>
        +id: string
        +recipient: string
        +trigger()
        +send()
        +get_content_html()
    }
    class DeferredEmailQueue {
        +push(filter, args)
        +dispatch()
    }
    class WCTransactionalEmails {
        +get_core_transactional_emails()
        +init_email_templates()
    }

    WC_Emails "1" *-- "many" WC_Email : loads
    WC_Emails ..> DeferredEmailQueue : uses for async
    WC_Email <|-- WC_Email_New_Order
    WC_Email <|-- WC_Email_Customer_Invoice
    WCTransactionalEmails ..> WC_Email : enables block editor for
```

**Sources:** [plugins/woocommerce/includes/class-wc-emails.php:26-40](), [plugins/woocommerce/includes/emails/class-wc-email.php:33-47](), [plugins/woocommerce/src/Internal/Email/DeferredEmailQueue.php:19-41](), [plugins/woocommerce/src/Internal/EmailEditor/WCTransactionalEmails/WCTransactionalEmails.php:15-22]()

---

