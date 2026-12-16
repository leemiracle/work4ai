<!-- source: DeepWiki mcp.deepwiki.com · repo invoiceninja/invoiceninja · page 6 Document Generation · fetched 2026-11-17 -->

# Document Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/DesignUpdate.php](app/Console/Commands/DesignUpdate.php)
- [app/Http/Controllers/PreviewController.php](app/Http/Controllers/PreviewController.php)
- [app/Jobs/Util/ProcessBulk.php](app/Jobs/Util/ProcessBulk.php)
- [app/Models/Credit.php](app/Models/Credit.php)
- [app/Models/Expense.php](app/Models/Expense.php)
- [app/Models/Invoice.php](app/Models/Invoice.php)
- [app/Models/Payment.php](app/Models/Payment.php)
- [app/Models/Product.php](app/Models/Product.php)
- [app/Models/PurchaseOrder.php](app/Models/PurchaseOrder.php)
- [app/Models/Quote.php](app/Models/Quote.php)
- [app/Models/RecurringInvoice.php](app/Models/RecurringInvoice.php)
- [app/Models/RecurringQuote.php](app/Models/RecurringQuote.php)
- [app/Models/Task.php](app/Models/Task.php)
- [app/Services/Client/Statement.php](app/Services/Client/Statement.php)
- [app/Services/Pdf/DesignExtractor.php](app/Services/Pdf/DesignExtractor.php)
- [app/Services/Pdf/PdfBuilder.php](app/Services/Pdf/PdfBuilder.php)
- [app/Services/Pdf/PdfConfiguration.php](app/Services/Pdf/PdfConfiguration.php)
- [app/Services/Pdf/PdfMock.php](app/Services/Pdf/PdfMock.php)
- [app/Services/Pdf/PdfService.php](app/Services/Pdf/PdfService.php)
- [app/Services/Pdf/Purify.php](app/Services/Pdf/Purify.php)
- [app/Services/PdfMaker/Design.php](app/Services/PdfMaker/Design.php)
- [app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php](app/Services/PdfMaker/Designs/Utilities/DesignHelpers.php)
- [app/Services/PdfMaker/PdfMaker.php](app/Services/PdfMaker/PdfMaker.php)
- [app/Services/PdfMaker/PdfMakerUtilities.php](app/Services/PdfMaker/PdfMakerUtilities.php)
- [app/Services/Template/TemplateMock.php](app/Services/Template/TemplateMock.php)
- [app/Services/Template/TemplateService.php](app/Services/Template/TemplateService.php)
- [app/Transformers/CreditTransformer.php](app/Transformers/CreditTransformer.php)
- [app/Transformers/ExpenseTransformer.php](app/Transformers/ExpenseTransformer.php)
- [app/Transformers/InvoiceTransformer.php](app/Transformers/InvoiceTransformer.php)
- [app/Transformers/PaymentTransformer.php](app/Transformers/PaymentTransformer.php)
- [app/Transformers/ProductTransformer.php](app/Transformers/ProductTransformer.php)
- [app/Transformers/PurchaseOrderTransformer.php](app/Transformers/PurchaseOrderTransformer.php)
- [app/Transformers/QuoteTransformer.php](app/Transformers/QuoteTransformer.php)
- [app/Transformers/RecurringInvoiceTransformer.php](app/Transformers/RecurringInvoiceTransformer.php)
- [app/Transformers/RecurringQuoteTransformer.php](app/Transformers/RecurringQuoteTransformer.php)
- [app/Utils/Traits/BulkOptions.php](app/Utils/Traits/BulkOptions.php)
- [app/Utils/Traits/GeneratesConvertedQuoteCounter.php](app/Utils/Traits/GeneratesConvertedQuoteCounter.php)
- [app/Utils/Traits/GeneratesCounter.php](app/Utils/Traits/GeneratesCounter.php)
- [app/Utils/Traits/Pdf/PdfMaker.php](app/Utils/Traits/Pdf/PdfMaker.php)
- [database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php](database/migrations/2020_08_18_140557_add_is_public_to_documents_table.php)
- [database/seeders/DesignSeeder.php](database/seeders/DesignSeeder.php)
- [tests/Feature/Template/TemplateTest.php](tests/Feature/Template/TemplateTest.php)
- [tests/Pdf/PdfServiceTest.php](tests/Pdf/PdfServiceTest.php)
- [tests/Pdf/PdfmockTest.php](tests/Pdf/PdfmockTest.php)
- [tests/Unit/GeneratesCounterTest.php](tests/Unit/GeneratesCounterTest.php)

</details>



The Invoice Ninja system provides comprehensive document generation capabilities, allowing users to create professional-looking invoices, quotes, credits, purchase orders, statements, and delivery notes as PDFs. This page explains the architecture, components, and workflow of the document generation system.

For information on Email Templates, see [Email Templating System](#7.1). For information on PDF customization options, see [Custom Designs](#6.3).

## Overview

The document generation system transforms data from the application's models (invoices, quotes, etc.) into formatted PDF documents using customizable templates. The system handles various document types and supports features such as custom designs, localization, and dynamic content generation.

```mermaid
flowchart TB
    subgraph "Document Generation System"
        PdfService["PdfService"]
        PdfConfig["PdfConfiguration"]
        PdfDesigner["PdfDesigner"]
        PdfBuilder["PdfBuilder"]
        TemplateService["TemplateService"]
        HtmlEngine["HtmlEngine"]
    end

    subgraph "Input"
        Models["Entity Models\n(Invoice, Quote, Credit, etc.)"]
        Designs["Design Templates"]
        Settings["Company/Client Settings"]
    end

    subgraph "Output"
        PDF["PDF Document"]
        HTMLOutput["HTML Output"]
    end

    Models --> PdfService
    Designs --> PdfDesigner
    Settings --> PdfConfig

    PdfService --> PdfConfig
    PdfService --> PdfDesigner
    PdfService --> PdfBuilder
    PdfDesigner --> PdfBuilder
    PdfBuilder --> HTMLOutput
    HTMLOutput --> PDF
    TemplateService --> HTMLOutput
    HtmlEngine --> TemplateService
```

Sources: [app/Services/Pdf/PdfService.php:60-81](app/Services/Pdf/PdfService.php:60-81), [app/Services/Pdf/PdfBuilder.php:70-81](app/Services/Pdf/PdfBuilder.php:70-81)

## Core Components

The document generation system consists of several key components that work together to produce the final PDF document.

### PdfService

The central service that orchestrates the PDF generation process. It initializes other components, processes the HTML, and generates the final PDF.

### PdfConfiguration

Responsible for configuring the PDF generation settings, including entity details, design templates, currency formats, and other visual aspects.

### PdfDesigner

Handles the design aspects of the document, including building from template partials and arranging document sections.

### PdfBuilder

Builds the HTML document structure by processing template sections, parsing variables, and organizing content.

### TemplateService

Used for template processing, including variable replacement, Twig template rendering, and HTML-to-PDF conversion.

```mermaid
classDiagram
    class PdfService {
        +invitation
        +company
        +config
        +builder
        +designer
        +html_variables
        +document_type
        +options
        +boot()
        +getPdf()
        +getHtml()
        +init()
    }
    
    class PdfBuilder {
        +service
        +sections
        +document
        +build()
        +getCompiledHTML()
        +getTemplate()
        +parseTwigElements()
        +removeEmptyElements()
        +buildSections()
    }
    
    class PdfDesigner {
        +service
        +template
        +build()
        +buildFromPartials()
    }
    
    class PdfConfiguration {
        +service
        +entity
        +entity_string
        +client
        +vendor
        +design
        +settings
        +init()
        +setPdfVariables()
        +setCountry()
        +setCurrency()
    }
    
    class TemplateService {
        +template
        +document
        +twig
        +build()
        +compose()
        +getHtml()
        +getPdf()
        +parseNinjaBlocks()
        +parseVariables()
    }
    
    PdfService --> PdfConfiguration
    PdfService --> PdfDesigner
    PdfService --> PdfBuilder
    PdfBuilder --> TemplateService
```

Sources: [app/Services/Pdf/PdfService.php:32-58](app/Services/Pdf/PdfService.php:32-58), [app/Services/Pdf/PdfBuilder.php:26-57](app/Services/Pdf/PdfBuilder.php:26-57), [app/Services/Template/TemplateService.php:48-83](app/Services/Template/TemplateService.php:48-83)

## Document Generation Process

The document generation process follows a specific workflow, from initializing the service to producing the final PDF.

```mermaid
sequenceDiagram
    participant Controller
    participant PdfService
    participant PdfConfig as PdfConfiguration
    participant PdfDesigner
    participant PdfBuilder
    participant TemplateService
    participant PdfEngine as "PDF Engine (Snappdf)"
    
    Controller->>PdfService: Create(invitation, document_type, options)
    Controller->>PdfService: boot()
    PdfService->>PdfConfig: init()
    PdfConfig-->>PdfService: configured service
    
    PdfService->>PdfDesigner: build() or buildFromPartials()
    PdfDesigner-->>PdfService: template design
    
    PdfService->>PdfBuilder: build()
    PdfBuilder->>PdfBuilder: getTemplate()
    PdfBuilder->>PdfBuilder: buildSections()
    PdfBuilder->>PdfBuilder: parseTwigElements()
    PdfBuilder->>PdfBuilder: removeEmptyElements()
    PdfBuilder-->>PdfService: built document
    
    Controller->>PdfService: getPdf()
    PdfService->>PdfService: getHtml()
    PdfService->>PdfEngine: generate(html)
    PdfEngine-->>PdfService: pdf document
    PdfService-->>Controller: return pdf
```

Sources: [app/Services/Pdf/PdfService.php:74-116](app/Services/Pdf/PdfService.php:74-116), [app/Http/Controllers/PreviewController.php:84-105](app/Http/Controllers/PreviewController.php:84-105)

## Supported Document Types

The system supports several document types, each with its own specific requirements and configurations:

| Document Type | Description | Main Entity | Controller |
|---------------|-------------|-------------|------------|
| Invoice | Standard billing document | Invoice | InvoiceController |
| Quote | Pre-sale document that can be converted to invoice | Quote | QuoteController |
| Credit | Document for issuing credit to clients | Credit | CreditController |
| Purchase Order | Document for ordering from vendors | PurchaseOrder | PurchaseOrderController |
| Statement | Summary of client transactions | N/A (Uses Invoice) | ClientController |
| Delivery Note | Document for product shipments | N/A (Uses Invoice) | N/A |
| Recurring Invoice | Template for recurring invoices | RecurringInvoice | RecurringInvoiceController |

Sources: [app/Services/Pdf/PdfService.php:56-59](app/Services/Pdf/PdfService.php:56-59), [app/Models/Invoice.php:140-145](app/Models/Invoice.php:140-145), [app/Models/Quote.php:118-128](app/Models/Quote.php:118-128), [app/Models/Credit.php:30-40](app/Models/Credit.php:30-40), [app/Models/RecurringInvoice.php:129-137](app/Models/RecurringInvoice.php:129-137)

## Design Templates

Document designs are managed through the `Design` model. Each design consists of HTML templates for different sections:

- **Header**: Contains company information, logo, and document title
- **Body**: The main content including tables for products/services
- **Footer**: Document notes, terms, and additional information
- **Includes**: CSS styles and other resources

Templates can be customized and created through the UI, with changes stored in the database. The system provides several built-in design templates.

```mermaid
flowchart TD
    subgraph "Design Structure"
        Header["Header Section"]
        Body["Body Section"]
        Footer["Footer Section"]
        Includes["Includes (CSS/JS)"]
    end
    
    subgraph "Content Sections"
        CompanyDetails["Company Details"]
        ClientDetails["Client Details"]
        EntityDetails["Entity Details (Invoice, Quote, etc.)"]
        ProductTable["Product/Service Table"]
        TaskTable["Task Table"]
        TableTotals["Table Totals"]
    end
    
    Header --> CompanyDetails
    Header --> ClientDetails
    Body --> EntityDetails
    Body --> ProductTable
    Body --> TaskTable
    Body --> TableTotals
    
    Design["Design Object"] --> Header
    Design --> Body
    Design --> Footer
    Design --> Includes
```

Sources: [app/Services/PdfMaker/Design.php:76-87](app/Services/PdfMaker/Design.php:76-87), [app/Services/Template/TemplateService.php:433-477](app/Services/Template/TemplateService.php:433-477)

## HTML Generation and Processing

The system generates HTML before converting it to PDF. This involves several steps:

1. **Template Composition**: Combining design sections (header, body, footer)
2. **Variable Replacement**: Replacing placeholders with actual data
3. **Twig Template Processing**: Rendering Twig templates for dynamic content
4. **HTML Cleaning**: Ensuring the HTML is valid and secure

The HTML generation leverages the Twig templating engine for powerful template features including conditionals, loops, and filters.

Sources: [app/Services/Template/TemplateService.php:173-182](app/Services/Template/TemplateService.php:173-182), [app/Services/Pdf/PdfBuilder.php:194-230](app/Services/Pdf/PdfBuilder.php:194-230)

## PDF Conversion

The final HTML is converted to PDF using one of several available engines:

1. **Snappdf**: Default PDF engine using Chromium headless browser
2. **Ninja PDF**: Hosted PDF service (for InvoiceNinja hosted version)

The PDF conversion process includes additional features like page numbering and handling special document types like e-invoices.

Sources: [app/Utils/Traits/Pdf/PdfMaker.php:29-104](app/Utils/Traits/Pdf/PdfMaker.php:29-104), [app/Services/Template/TemplateService.php:277-292](app/Services/Template/TemplateService.php:277-292)

## Variable System

The document generation system uses a sophisticated variable system to populate templates with dynamic data. Variables are prefixed with a dollar sign (e.g., `$invoice.number`, `$client.name`).

The main categories of variables include:

- **Entity Variables**: Specific to the document type (invoice, quote, etc.)
- **Client Variables**: Client information and settings
- **Company Variables**: Company details and settings
- **Product/Task Variables**: Line item details
- **Custom Variables**: User-defined custom fields

Variables are processed and replaced during HTML generation, allowing for highly customizable document designs.

```mermaid
flowchart LR
    subgraph "Variable Sources"
        EntityData["Entity Data\n(Invoice, Quote, etc.)"]
        ClientData["Client Data"]
        CompanyData["Company Data"]
        LineItems["Line Items\n(Products/Tasks)"]
        Settings["Settings"]
    end
    
    subgraph "Variable Processing"
        HtmlEngine["HtmlEngine/\nVendorHtmlEngine"]
        VariableGeneration["generateLabelsAndValues()"]
        VariableReplacement["Variable Replacement"]
    end
    
    EntityData --> HtmlEngine
    ClientData --> HtmlEngine
    CompanyData --> HtmlEngine
    LineItems --> HtmlEngine
    Settings --> HtmlEngine
    
    HtmlEngine --> VariableGeneration
    VariableGeneration --> VariableReplacement
    VariableReplacement --> Template["Template with\nReplaced Variables"]
```

Sources: [app/Services/Template/TemplateService.php:487-513](app/Services/Template/TemplateService.php:487-513), [app/Services/PdfMaker/Design.php:141-224](app/Services/PdfMaker/Design.php:141-224)

## Special Document Types

### Statements

Statements are special documents that summarize a client's financial activity over a period. They include:

- Invoice history
- Payment history
- Credit history
- Aging information (outstanding balances by time period)
- Unapplied credits and payments

Statements require additional processing to gather and organize the relevant data before generating the PDF.

Sources: [app/Services/Client/Statement.php:46-125](app/Services/Client/Statement.php:46-125), [app/Services/Pdf/PdfBuilder.php:328-391](app/Services/Pdf/PdfBuilder.php:328-391)

### Delivery Notes

Delivery notes focus on product shipment information rather than financial details. They typically include:

- Shipping address
- Product details without prices
- Quantity information
- Custom product fields

Delivery notes use a simplified template that omits financial information such as totals, taxes, and payment terms.

Sources: [app/Services/PdfMaker/Design.php:432-467](app/Services/PdfMaker/Design.php:432-467)

## PDF Preview and Generation

The system provides functionality for previewing documents before finalizing them, which is useful for design customization. The preview function generates temporary PDFs based on:

1. **Live data**: Using actual entity data
2. **Mock data**: Using placeholder data for design previews

The `PreviewController` handles different preview scenarios, including design previews and template customization.

Sources: [app/Http/Controllers/PreviewController.php:57-107](app/Http/Controllers/PreviewController.php:57-107), [app/Http/Controllers/PreviewController.php:117-138](app/Http/Controllers/PreviewController.php:117-138)

## Number Generation

Document numbers are generated using the `GeneratesCounter` trait, which provides methods for generating sequential and formatted document numbers. This includes support for:

- Customizable number formats with variables and counters
- Client-specific counters
- Company-wide counters
- Pattern-based formatting

Numbers can include date components, prefixes, and dynamic counter values.

Sources: [app/Utils/Traits/GeneratesCounter.php:42-94](app/Utils/Traits/GeneratesCounter.php:42-94), [app/Utils/Traits/GeneratesCounter.php:174-179](app/Utils/Traits/GeneratesCounter.php:174-179)

## Integration with Other Systems

The document generation system integrates with several other components of the Invoice Ninja platform:

1. **Email System**: For sending generated documents
2. **Payment System**: For including payment links and information
3. **Client Portal**: For displaying documents to clients
4. **Custom Fields**: For including user-defined data in documents
5. **Localization**: For translating document content

These integrations provide a comprehensive document management solution within the broader Invoice Ninja platform.

## Technical Implementation

### Key Files

- **PdfService**: `app/Services/Pdf/PdfService.php` - Main service orchestrating PDF generation
- **PdfBuilder**: `app/Services/Pdf/PdfBuilder.php` - Builds the PDF document structure
- **Design**: `app/Services/PdfMaker/Design.php` - Handles design template components
- **TemplateService**: `app/Services/Template/TemplateService.php` - Manages template rendering
- **PreviewController**: `app/Http/Controllers/PreviewController.php` - Handles PDF previews

### Key Methods

- `PdfService::boot()`: Initializes the PDF generation process
- `PdfService::getPdf()`: Generates the final PDF
- `PdfBuilder::build()`: Constructs the document structure
- `TemplateService::parseVariables()`: Processes and replaces template variables
- `Design::elements()`: Defines document section elements

## Conclusion

The Document Generation system in Invoice Ninja provides a powerful and flexible way to create professional PDFs for various business documents. Its modular architecture allows for extensive customization while maintaining consistency and quality across different document types.

---

