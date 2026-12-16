<!-- source: DeepWiki mcp.deepwiki.com · repo invoiceninja/invoiceninja · page 7 Communication System · fetched 2026-11-17 -->

# Communication System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [_ide_helper_custom.php](_ide_helper_custom.php)
- [app/DataMapper/Settings/SettingsData.php](app/DataMapper/Settings/SettingsData.php)
- [app/Http/Controllers/VendorPortal/DocumentController.php](app/Http/Controllers/VendorPortal/DocumentController.php)
- [app/Jobs/Mail/NinjaMailerJob.php](app/Jobs/Mail/NinjaMailerJob.php)
- [app/Jobs/Mail/NinjaMailerObject.php](app/Jobs/Mail/NinjaMailerObject.php)
- [app/Mail/Engine/BaseEmailEngine.php](app/Mail/Engine/BaseEmailEngine.php)
- [app/Mail/Engine/CreditEmailEngine.php](app/Mail/Engine/CreditEmailEngine.php)
- [app/Mail/Engine/EngineInterface.php](app/Mail/Engine/EngineInterface.php)
- [app/Mail/Engine/InvoiceEmailEngine.php](app/Mail/Engine/InvoiceEmailEngine.php)
- [app/Mail/Engine/PaymentEmailEngine.php](app/Mail/Engine/PaymentEmailEngine.php)
- [app/Mail/Engine/PurchaseOrderEmailEngine.php](app/Mail/Engine/PurchaseOrderEmailEngine.php)
- [app/Mail/Engine/QuoteEmailEngine.php](app/Mail/Engine/QuoteEmailEngine.php)
- [app/Mail/TemplateEmail.php](app/Mail/TemplateEmail.php)
- [app/Mail/VendorTemplateEmail.php](app/Mail/VendorTemplateEmail.php)
- [app/Models/Account.php](app/Models/Account.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [app/Services/Email/AdminEmail.php](app/Services/Email/AdminEmail.php)
- [app/Services/Email/Email.php](app/Services/Email/Email.php)
- [app/Services/Email/EmailDefaults.php](app/Services/Email/EmailDefaults.php)
- [app/Services/Email/EmailMailable.php](app/Services/Email/EmailMailable.php)
- [app/Services/Email/EmailObject.php](app/Services/Email/EmailObject.php)
- [app/Services/Pdf/Markdown.php](app/Services/Pdf/Markdown.php)
- [app/Services/PdfMaker/Designs/Utilities/BaseDesign.php](app/Services/PdfMaker/Designs/Utilities/BaseDesign.php)
- [app/Utils/HtmlEngine.php](app/Utils/HtmlEngine.php)
- [app/Utils/Traits/MakesInvoiceHtml.php](app/Utils/Traits/MakesInvoiceHtml.php)
- [app/Utils/Traits/MakesInvoiceValues.php](app/Utils/Traits/MakesInvoiceValues.php)
- [app/Utils/VendorHtmlEngine.php](app/Utils/VendorHtmlEngine.php)
- [config/services.php](config/services.php)
- [resources/views/email/template/admin.blade.php](resources/views/email/template/admin.blade.php)
- [resources/views/email/template/client.blade.php](resources/views/email/template/client.blade.php)
- [resources/views/email/template/text.blade.php](resources/views/email/template/text.blade.php)
- [resources/views/portal/ninja2020/components/entity-documents.blade.php](resources/views/portal/ninja2020/components/entity-documents.blade.php)
- [resources/views/portal/ninja2020/documents/vendor_show.blade.php](resources/views/portal/ninja2020/documents/vendor_show.blade.php)

</details>



The Communication System in Invoice Ninja enables automated message delivery to clients, vendors, and users. It primarily handles email notifications for invoices, quotes, payments, and other business documents. The system provides flexible templating, variable replacement, and integrates with multiple email delivery services.

For information about document generation, see [Document Generation](#6).

## System Overview

The Communication System has several key components that work together to create, format, and deliver emails:

```mermaid
flowchart TD
    subgraph "Communication System"
        HtmlEngine["HtmlEngine"]
        EmailDefaults["EmailDefaults"]
        TemplateEmail["TemplateEmail"]
        EmailMailable["EmailMailable"]
        NinjaMailerJob["NinjaMailerJob"]
        EmailEngine["Entity-specific Email Engines"]
    end

    subgraph "Triggering Events"
        InvoiceEvents["Invoice Events"]
        QuoteEvents["Quote Events"]
        PaymentEvents["Payment Events"]
        ManualNotification["Manual Notification"]
    end

    subgraph "Email Templates"
        ClientTemplate["Client Templates"]
        AdminTemplate["Admin Templates"]
        CustomTemplate["Custom Templates"]
    end

    subgraph "Mail Providers"
        DefaultMailer["Laravel Default"]
        SMTP["SMTP"]
        MailGun["Mailgun"]
        PostMark["Postmark"]
        Gmail["Gmail API"]
        Office365["Office365 API"]
        Brevo["Brevo"]
    end

    InvoiceEvents --> HtmlEngine
    QuoteEvents --> HtmlEngine
    PaymentEvents --> HtmlEngine
    ManualNotification --> HtmlEngine
    
    HtmlEngine --> EmailDefaults
    EmailDefaults --> TemplateEmail
    TemplateEmail --> EmailMailable
    EmailEngine --> EmailMailable
    EmailMailable --> NinjaMailerJob
    
    ClientTemplate --> TemplateEmail
    AdminTemplate --> TemplateEmail
    CustomTemplate --> TemplateEmail
    
    NinjaMailerJob --> DefaultMailer
    NinjaMailerJob --> SMTP
    NinjaMailerJob --> MailGun
    NinjaMailerJob --> PostMark
    NinjaMailerJob --> Gmail
    NinjaMailerJob --> Office365
    NinjaMailerJob --> Brevo
```

Sources:
- [app/Utils/HtmlEngine.php]()
- [app/Jobs/Mail/NinjaMailerJob.php]()
- [app/Mail/TemplateEmail.php]()
- [app/Services/Email/EmailDefaults.php]()
- [app/Services/Email/Email.php]()
- [app/Mail/Engine/BaseEmailEngine.php]()

## Email Component Architecture

The email system is organized around several key components that handle different aspects of the email generation and delivery process:

```mermaid
classDiagram
    class HtmlEngine {
        +buildEntityDataArray()
        +makeValues()
        +makeLabels()
    }
    
    class VendorHtmlEngine {
        +buildEntityDataArray()
        +makeValues()
        +makeLabels()
    }
    
    class BaseEmailEngine {
        +setTemplate()
        +setBody()
        +setSubject()
        +setFooter()
        +setAttachments()
    }
    
    class InvoiceEmailEngine {
        +build()
    }
    
    class QuoteEmailEngine {
        +build()
    }
    
    class PaymentEmailEngine {
        +build()
        +makePaymentVariables()
    }
    
    class NinjaMailerJob {
        +handle()
        +setMailDriver()
        +preFlightChecksFail()
        +entityEmailFailed()
    }
    
    class TemplateEmail {
        +build()
    }
    
    class EmailObject {
        +to
        +from
        +cc
        +bcc
        +subject
        +body
        +template
    }
    
    BaseEmailEngine <|-- InvoiceEmailEngine
    BaseEmailEngine <|-- QuoteEmailEngine
    BaseEmailEngine <|-- PaymentEmailEngine
    BaseEmailEngine <|-- CreditEmailEngine
    BaseEmailEngine <|-- PurchaseOrderEmailEngine
    
    NinjaMailerJob --> TemplateEmail : sends
    EmailObject --> NinjaMailerJob : configures
    HtmlEngine --> TemplateEmail : provides data for
    VendorHtmlEngine --> TemplateEmail : provides data for
```

Sources:
- [app/Utils/HtmlEngine.php]()
- [app/Utils/VendorHtmlEngine.php]()
- [app/Jobs/Mail/NinjaMailerJob.php]()
- [app/Mail/Engine/BaseEmailEngine.php]()
- [app/Mail/Engine/InvoiceEmailEngine.php]()
- [app/Mail/Engine/QuoteEmailEngine.php]()
- [app/Mail/Engine/PaymentEmailEngine.php]()
- [app/Mail/Engine/CreditEmailEngine.php]()
- [app/Services/Email/EmailObject.php]()

## Email Generation Process

The email generation process follows a consistent flow regardless of the entity type (invoice, quote, payment, etc.):

```mermaid
sequenceDiagram
    participant Event as Trigger Event
    participant Engine as Entity Email Engine
    participant HtmlEngine as HTML Engine
    participant Template as Email Template
    participant Job as NinjaMailerJob
    participant Provider as Mail Provider
    
    Event->>Engine: Initiate email for entity
    Engine->>HtmlEngine: Generate data variables
    HtmlEngine->>Engine: Return processed variables
    Engine->>Template: Apply variables to template
    Template->>Engine: Return populated template
    Engine->>Job: Create email job with content
    Job->>Job: Select appropriate mail driver
    Job->>Job: Apply pre-flight checks
    Job->>Provider: Send email
    Provider-->>Job: Delivery status
    Job-->>Event: Success/failure notification
```

Sources:
- [app/Services/Email/Email.php]()
- [app/Mail/Engine/InvoiceEmailEngine.php]()
- [app/Jobs/Mail/NinjaMailerJob.php]()
- [app/Utils/HtmlEngine.php]()

## HTML Engine

The `HtmlEngine` class is a critical component that transforms entity data into variables that can be used in email templates. It handles variable preparation for invoices, quotes, credits, and other document types.

### Key Functions

- **Variable Generation**: Creates an array of variables to be used in templates based on entity data
- **Label Generation**: Generates labels for entity data fields
- **Tax Calculations**: Computes tax information for display in emails
- **Formatting**: Applies proper number and date formatting based on client locale

### Sample Variable Generation

The HTML Engine creates a structured array of variables in the format:

```
$data['$variable_name'] = [
    'value' => 'Actual value to display',
    'label' => 'Label to display for this field'
]
```

Sources:
- [app/Utils/HtmlEngine.php:120-893]()
- [app/Utils/Traits/MakesInvoiceValues.php]()

## Template System

The template system provides flexible email templates with variable placeholders that are replaced with actual data during email generation.

### Template Types

| Template Type | Purpose | File Location |
|---------------|---------|--------------|
| Client | Default client-facing email template | resources/views/email/template/client.blade.php |
| Admin | Template for administrative notifications | resources/views/email/template/admin.blade.php |
| Plain | Simple plain-text template | resources/views/email/template/plain.blade.php |
| Custom | User-defined custom templates | Stored in company settings |

### Template Styles

- **Light**: Default light theme
- **Dark**: Dark theme with inverted colors
- **Custom**: User-defined HTML template with variable placeholders

### Template Customization

Templates can be customized at several levels:

1. **Company Level**: Default templates set in company settings
2. **Client Level**: Client-specific templates
3. **Per Email**: Custom templates for specific emails

Sources:
- [resources/views/email/template/client.blade.php]()
- [resources/views/email/template/admin.blade.php]()
- [app/Mail/TemplateEmail.php]()
- [app/Services/Email/EmailDefaults.php]()

## Mail Delivery System

The mail delivery system handles the actual sending of emails through various providers and manages retries, errors, and quotas.

```mermaid
flowchart TD
    subgraph "NinjaMailerJob"
        Handle["handle()"]
        SetMailDriver["setMailDriver()"]
        PreFlightChecks["preFlightChecksFail()"]
        SendEmail["Send Email"]
        HandleError["Error Handling"]
        LogError["logMailError()"]
    end
    
    subgraph "Mail Providers"
        DefaultProvider["Default Laravel Mail"]
        SMTP["SMTP"]
        Mailgun["Mailgun API"]
        Postmark["Postmark API"]
        Gmail["Gmail OAuth"]
        Office365["Office365 OAuth"]
        Brevo["Brevo API"]
    end
    
    Handle --> SetMailDriver
    SetMailDriver --> PreFlightChecks
    PreFlightChecks -- "Pass" --> SendEmail
    PreFlightChecks -- "Fail" --> LogError
    SendEmail -- "Success" --> Success
    SendEmail -- "Error" --> HandleError
    HandleError --> Retry
    HandleError --> LogError
    
    SendEmail --> DefaultProvider
    SendEmail --> SMTP
    SendEmail --> Mailgun
    SendEmail --> Postmark
    SendEmail --> Gmail
    SendEmail --> Office365
    SendEmail --> Brevo
    
    Retry --> Handle
```

### Mail Provider Configuration

The system supports multiple mail providers that can be configured at the company level:

1. **Default**: Uses the system's default mail configuration
2. **SMTP**: Custom SMTP server configuration
3. **Mailgun**: Mailgun API integration
4. **Postmark**: Postmark API integration
5. **Gmail**: Gmail API with OAuth integration
6. **Office365**: Microsoft Office 365 with OAuth integration
7. **Brevo**: Brevo (formerly Sendinblue) API integration

### Error Handling and Retries

The mail delivery system includes sophisticated error handling and retry mechanisms:

- **Retry Strategy**: Exponential backoff with randomized intervals
- **Error Logging**: Detailed error logging to system logs
- **Failure Notifications**: Entity-specific failure notifications
- **Quota Management**: Email quota tracking and enforcement on hosted plans

Sources:
- [app/Jobs/Mail/NinjaMailerJob.php:76-280]()
- [app/Jobs/Mail/NinjaMailerJob.php:319-614]()
- [app/Providers/AppServiceProvider.php:91-147]()
- [config/services.php]()
- [app/Models/Account.php:496-570]()

## Email Content Processing

### Variable Replacement

The system replaces placeholders in templates with actual data using a replacement process:

1. HtmlEngine or appropriate Engine class generates variables
2. Variables are applied to templates using `strtr()` for string replacement
3. Markdown is processed for formatting (when applicable)
4. Attachments are added to the email

### Markdown Support

The system supports Markdown in email content, which is processed into HTML before sending:

```php
$this->email_object->body = \App\Services\Pdf\Markdown::parse($this->email_object->body);
```

Sources:
- [app/Services/Email/EmailDefaults.php:239-251]()
- [app/Mail/TemplateEmail.php:96-98]()
- [app/Services/Pdf/Markdown.php]()

## Attachments and Documents

The email system can automatically attach relevant documents to emails:

- **PDF Invoices**: Attached when configured in settings
- **Large Documents**: For large files, links are generated instead of attachments
- **UBL Documents**: Structured electronic invoice formats for e-invoicing
- **Custom Attachments**: User-specified attachments

Sources:
- [app/Mail/Engine/InvoiceEmailEngine.php:131-166]()
- [app/Mail/Engine/PaymentEmailEngine.php:102-166]()
- [app/Mail/TemplateEmail.php:153-210]()
- [resources/views/portal/ninja2020/components/entity-documents.blade.php]()

## Email Quota and Limitations

The system includes quota management for the hosted version of Invoice Ninja:

- **Free Plan**: Limited daily email quota (20 emails initially, grows slowly)
- **Paid Plans**: Higher email quotas (300 emails initially, grows faster)
- **Quota Checking**: Pre-flight checks prevent exceeding quota
- **Notification**: Users are notified when approaching quota limits

Sources:
- [app/Models/Account.php:496-570]()
- [app/Jobs/Mail/NinjaMailerJob.php:716-779]()
- [app/Services/Email/Email.php:417-454]()

## Customization Points

The Communication System provides several customization points:

1. **Email Templates**: Custom HTML templates with variable placeholders
2. **Email Styles**: Light, dark, or custom styling
3. **Reply-To Settings**: Configurable reply-to email addresses
4. **Mail Provider**: Selection of preferred mail provider
5. **Company Branding**: Logo and company details in emails
6. **BCC Recipients**: Optional BCC recipients for all emails

Sources:
- [app/DataMapper/Settings/SettingsData.php]()
- [app/Services/Email/EmailDefaults.php:110-117]()
- [app/Services/Email/EmailDefaults.php:216-230]()

## Security and Compliance

The system implements several security measures:

- **Email Validation**: Validates email addresses before sending
- **Rate Limiting**: Prevents abuse through rate limiting
- **OAuth Security**: Secure authentication for Gmail and Office 365
- **Token Refresh**: Automatic refresh of expired OAuth tokens
- **Suppression Handling**: Handles suppressed email addresses to maintain deliverability

Sources:
- [app/Jobs/Mail/NinjaMailerJob.php:168-184]()
- [app/Jobs/Mail/NinjaMailerJob.php:619-707]()
- [app/Services/Email/Email.php:303-361]()

---

