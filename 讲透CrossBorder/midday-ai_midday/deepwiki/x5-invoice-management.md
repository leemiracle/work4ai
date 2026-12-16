<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Invoice Management · fetched 2026-11-17 -->

# Invoice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/invoices/page.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/invoices/page.tsx)
- [apps/dashboard/src/components/inbox/inbox-details.tsx](apps/dashboard/src/components/inbox/inbox-details.tsx)
- [apps/dashboard/src/components/invoice-actions.tsx](apps/dashboard/src/components/invoice-actions.tsx)
- [apps/dashboard/src/components/invoice-details.tsx](apps/dashboard/src/components/invoice-details.tsx)
- [apps/dashboard/src/components/invoice-success.tsx](apps/dashboard/src/components/invoice-success.tsx)
- [apps/dashboard/src/components/invoice-summary.tsx](apps/dashboard/src/components/invoice-summary.tsx)
- [apps/dashboard/src/components/invoice/amount-input.tsx](apps/dashboard/src/components/invoice/amount-input.tsx)
- [apps/dashboard/src/components/invoice/customer-details.tsx](apps/dashboard/src/components/invoice/customer-details.tsx)
- [apps/dashboard/src/components/invoice/due-date.tsx](apps/dashboard/src/components/invoice/due-date.tsx)
- [apps/dashboard/src/components/invoice/editor.tsx](apps/dashboard/src/components/invoice/editor.tsx)
- [apps/dashboard/src/components/invoice/form-context.tsx](apps/dashboard/src/components/invoice/form-context.tsx)
- [apps/dashboard/src/components/invoice/form.tsx](apps/dashboard/src/components/invoice/form.tsx)
- [apps/dashboard/src/components/invoice/from-details.tsx](apps/dashboard/src/components/invoice/from-details.tsx)
- [apps/dashboard/src/components/invoice/input.tsx](apps/dashboard/src/components/invoice/input.tsx)
- [apps/dashboard/src/components/invoice/invoice-no.tsx](apps/dashboard/src/components/invoice/invoice-no.tsx)
- [apps/dashboard/src/components/invoice/issue-date.tsx](apps/dashboard/src/components/invoice/issue-date.tsx)
- [apps/dashboard/src/components/invoice/label-input.tsx](apps/dashboard/src/components/invoice/label-input.tsx)
- [apps/dashboard/src/components/invoice/line-items.tsx](apps/dashboard/src/components/invoice/line-items.tsx)
- [apps/dashboard/src/components/invoice/logo.tsx](apps/dashboard/src/components/invoice/logo.tsx)
- [apps/dashboard/src/components/invoice/meta.tsx](apps/dashboard/src/components/invoice/meta.tsx)
- [apps/dashboard/src/components/invoice/note-details.tsx](apps/dashboard/src/components/invoice/note-details.tsx)
- [apps/dashboard/src/components/invoice/payment-details.tsx](apps/dashboard/src/components/invoice/payment-details.tsx)
- [apps/dashboard/src/components/invoice/quantity-input.tsx](apps/dashboard/src/components/invoice/quantity-input.tsx)
- [apps/dashboard/src/components/invoice/settings-menu.tsx](apps/dashboard/src/components/invoice/settings-menu.tsx)
- [apps/dashboard/src/components/invoice/submit-button.tsx](apps/dashboard/src/components/invoice/submit-button.tsx)
- [apps/dashboard/src/components/invoice/summary.tsx](apps/dashboard/src/components/invoice/summary.tsx)
- [apps/dashboard/src/components/invoice/tax-input.tsx](apps/dashboard/src/components/invoice/tax-input.tsx)
- [apps/dashboard/src/components/invoice/utils.ts](apps/dashboard/src/components/invoice/utils.ts)
- [apps/dashboard/src/components/invoice/vat-input.tsx](apps/dashboard/src/components/invoice/vat-input.tsx)
- [apps/dashboard/src/components/invoices-open.tsx](apps/dashboard/src/components/invoices-open.tsx)
- [apps/dashboard/src/components/invoices-overdue.tsx](apps/dashboard/src/components/invoices-overdue.tsx)
- [apps/dashboard/src/components/invoices-paid.tsx](apps/dashboard/src/components/invoices-paid.tsx)
- [apps/dashboard/src/components/open-invoice-sheet.tsx](apps/dashboard/src/components/open-invoice-sheet.tsx)
- [apps/dashboard/src/components/open-url.tsx](apps/dashboard/src/components/open-url.tsx)
- [apps/dashboard/src/components/sheets/invoice-details-sheet.tsx](apps/dashboard/src/components/sheets/invoice-details-sheet.tsx)
- [apps/dashboard/src/components/tables/invoices/actions-menu.tsx](apps/dashboard/src/components/tables/invoices/actions-menu.tsx)
- [apps/dashboard/src/components/tables/invoices/columns.tsx](apps/dashboard/src/components/tables/invoices/columns.tsx)
- [apps/dashboard/src/components/tables/invoices/empty-states.tsx](apps/dashboard/src/components/tables/invoices/empty-states.tsx)
- [apps/dashboard/src/components/tables/invoices/table-header.tsx](apps/dashboard/src/components/tables/invoices/table-header.tsx)
- [apps/dashboard/src/hooks/use-invoice-params.ts](apps/dashboard/src/hooks/use-invoice-params.ts)
- [apps/dashboard/src/utils/format.ts](apps/dashboard/src/utils/format.ts)
- [packages/invoice/src/templates/html/components/logo.tsx](packages/invoice/src/templates/html/components/logo.tsx)
- [packages/invoice/src/templates/html/components/meta.tsx](packages/invoice/src/templates/html/components/meta.tsx)
- [packages/invoice/src/templates/html/index.tsx](packages/invoice/src/templates/html/index.tsx)
- [packages/invoice/src/templates/pdf/components/editor-content.tsx](packages/invoice/src/templates/pdf/components/editor-content.tsx)
- [packages/invoice/src/templates/pdf/components/meta.tsx](packages/invoice/src/templates/pdf/components/meta.tsx)
- [packages/invoice/src/templates/pdf/index.tsx](packages/invoice/src/templates/pdf/index.tsx)
- [packages/ui/src/components/quantity-input.tsx](packages/ui/src/components/quantity-input.tsx)

</details>



## Purpose and Scope

This document describes the invoice management system in the Midday Dashboard application. The system enables users to create, customize, and deliver professional invoices with support for multiple delivery methods (immediate, scheduled, recurring), payment collection via Stripe, and flexible template customization including PDF/HTML generation.

For information about transaction categorization and bank sync, see [Transaction Management System](#2.1.3). For document extraction and inbox processing, see [Inbox and Document Processing](#2.1.4).

## Architecture Overview

The invoice system spans multiple packages and components organized in a layered architecture:

```mermaid
graph TB
    subgraph "Dashboard UI Layer"
        InvoiceForm["Form Component<br/>apps/dashboard/src/components/invoice/form.tsx"]
        FormContext["Form Context & Validation<br/>apps/dashboard/src/components/invoice/form-context.tsx"]
        SettingsMenu["Settings Menu<br/>apps/dashboard/src/components/invoice/settings-menu.tsx"]
        SubmitButton["Submit Button<br/>apps/dashboard/src/components/invoice/submit-button.tsx"]
    end
    
    subgraph "Form Components"
        LineItems["Line Items Editor<br/>apps/dashboard/src/components/invoice/line-items.tsx"]
        Summary["Summary Calculator<br/>apps/dashboard/src/components/invoice/summary.tsx"]
        Meta["Meta Information<br/>apps/dashboard/src/components/invoice/meta.tsx"]
        CustomerDetails["Customer/From Details<br/>form sub-components"]
    end
    
    subgraph "Template Package"
        PdfTemplate["PDF Template<br/>packages/invoice/src/templates/pdf/index.tsx"]
        HtmlTemplate["HTML Template<br/>packages/invoice/src/templates/html/index.tsx"]
        Calculate["Calculation Engine<br/>packages/invoice/src/utils/calculate.ts"]
    end
    
    subgraph "Backend tRPC API"
        InvoiceDraft["invoice.draft mutation<br/>Auto-save draft"]
        InvoiceCreate["invoice.create mutation<br/>Finalize invoice"]
        RecurringCreate["invoiceRecurring.create mutation<br/>Create series"]
        TemplateUpsert["invoiceTemplate.upsert mutation<br/>Save settings"]
    end
    
    subgraph "Database"
        InvoicesTable["invoices table"]
        InvoiceRecurringTable["invoice_recurring table"]
        InvoiceTemplatesTable["invoice_templates table"]
    end
    
    InvoiceForm --> FormContext
    InvoiceForm --> LineItems
    InvoiceForm --> Summary
    InvoiceForm --> Meta
    InvoiceForm --> SubmitButton
    InvoiceForm --> SettingsMenu
    
    LineItems --> Calculate
    Summary --> Calculate
    
    InvoiceForm --> InvoiceDraft
    SubmitButton --> InvoiceCreate
    SubmitButton --> RecurringCreate
    SettingsMenu --> TemplateUpsert
    
    InvoiceDraft --> InvoicesTable
    InvoiceCreate --> InvoicesTable
    RecurringCreate --> InvoiceRecurringTable
    TemplateUpsert --> InvoiceTemplatesTable
    
    InvoiceCreate -.generates.-> PdfTemplate
    InvoiceCreate -.generates.-> HtmlTemplate
```

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:45-545](), [apps/dashboard/src/components/invoice/form-context.tsx:1-282](), [packages/invoice/src/templates/pdf/index.tsx:60-241](), [packages/invoice/src/templates/html/index.tsx:17-146]()

## Invoice Form System

### Form Structure and Validation

The invoice form uses React Hook Form with Zod validation, organized through `FormContext`:

```mermaid
graph LR
    subgraph "Form Schema"
        invoiceFormSchema["invoiceFormSchema<br/>form-context.tsx:214"]
        invoiceTemplateSchema["invoiceTemplateSchema<br/>form-context.tsx:10"]
        lineItemSchema["lineItemSchema<br/>form-context.tsx:59"]
        recurringConfigSchema["recurringConfigSchema<br/>form-context.tsx:69"]
    end
    
    subgraph "Form State"
        FormProvider["FormProvider<br/>react-hook-form"]
        useFormContext["useFormContext()<br/>consumed by child components"]
        InvoiceEditorStore["useInvoiceEditorStore<br/>zustand snapshot store"]
    end
    
    invoiceFormSchema --> invoiceTemplateSchema
    invoiceFormSchema --> lineItemSchema
    invoiceFormSchema --> recurringConfigSchema
    
    FormProvider --> useFormContext
    useFormContext --> InvoiceEditorStore
```

The `invoiceFormSchema` defines the complete invoice structure:

| Field | Type | Description |
|-------|------|-------------|
| `id` | uuid | Invoice draft ID |
| `status` | string | Draft, scheduled, unpaid, paid, overdue, canceled |
| `template` | invoiceTemplateSchema | Template settings (currency, labels, flags) |
| `lineItems` | array | Array of line item objects |
| `fromDetails` | any | Editor content for sender details |
| `customerDetails` | any | Editor content for customer details |
| `paymentDetails` | any | Editor content for payment instructions |
| `noteDetails` | any | Editor content for notes |
| `invoiceNumber` | string | Unique invoice number |
| `issueDate` | string | ISO date string |
| `dueDate` | string | ISO date string |
| `amount` | number | Total calculated amount |
| `vat` | number | VAT amount |
| `tax` | number | Tax amount |
| `discount` | number | Discount amount |
| `scheduledAt` | string? | ISO datetime for scheduled delivery |
| `recurringConfig` | recurringConfigSchema? | Recurring series configuration |
| `invoiceRecurringId` | uuid? | Link to recurring series |

**Sources:** [apps/dashboard/src/components/invoice/form-context.tsx:214-241](), [apps/dashboard/src/components/invoice/form-context.tsx:10-57]()

### Auto-Save Mechanism

The form implements debounced auto-save with snapshot-based change detection:

```mermaid
sequenceDiagram
    participant User
    participant Form as "Form Component"
    participant Store as "InvoiceEditorStore"
    participant Debounce as "useDebounceValue (500ms)"
    participant API as "draftInvoiceMutation"
    
    User->>Form: Edit field
    Form->>Store: Check if initialized
    
    alt First debounce after reset
        Store-->>Form: Not initialized
        Form->>Store: initialize(currentFormValues)
        Note over Form: Capture baseline, don't save
    else Subsequent changes
        Store-->>Form: Initialized
        Form->>Store: hasChanged(currentFormValues)?
        alt Has changed
            Store-->>Form: true
            Form->>Debounce: Wait 500ms
            Debounce->>Form: Trigger
            Form->>API: mutate(transformFormValuesToDraft)
            API-->>Form: onSuccess
            Form->>Store: setSnapshot(serialized)
        else No change
            Store-->>Form: false
            Note over Form: Skip save
        end
    end
```

The auto-save implementation in `apps/dashboard/src/components/invoice/form.tsx` uses a sophisticated approach:

1. **Initialization:** After `form.reset()`, the store is marked as uninitialized. The first debounce tick captures the fully hydrated state as the baseline snapshot [apps/dashboard/src/components/invoice/form.tsx:238-245]().

2. **Change Detection:** Subsequent debounce ticks serialize the current form values and compare against the snapshot using `JSON.stringify()`. This avoids false positives from React Hook Form's `isDirty` flag with computed fields [apps/dashboard/src/components/invoice/form.tsx:247-251]().

3. **Serialization Timing:** The form values are serialized *before* the mutation starts to prevent capturing unsaved changes if the user edits during the mutation [apps/dashboard/src/components/invoice/form.tsx:254-256]().

4. **Dual Mutation Handling:** For invoices in a recurring series, both `draftInvoiceMutation` and `updateRecurringTemplateMutation` must succeed before committing the snapshot [apps/dashboard/src/components/invoice/form.tsx:265-274]().

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:210-290](), [apps/dashboard/src/components/invoice/form-context.tsx:262-278]()

### Form Submission Flow

```mermaid
stateDiagram-v2
    [*] --> ValidateForm
    ValidateForm --> CheckDeliveryType
    
    CheckDeliveryType --> RecurringFlow: deliveryType === "recurring"
    CheckDeliveryType --> RegularFlow: other types
    
    RecurringFlow --> CreateRecurringSeries
    CreateRecurringSeries --> CheckIssueDate
    CheckIssueDate --> ScheduleFutureInvoice: isDateInFutureUTC(issueDate)
    CheckIssueDate --> SendImmediately: today or past
    ScheduleFutureInvoice --> UpdateInvoiceStatus
    UpdateInvoiceStatus --> SuccessPage
    SendImmediately --> CreateInvoice
    
    RegularFlow --> CreateInvoice
    CreateInvoice --> InvalidateQueries
    InvalidateQueries --> SuccessPage
    SuccessPage --> [*]
```

The submit handler in `apps/dashboard/src/components/invoice/form.tsx` implements different flows:

**Recurring Invoice Flow:**
1. Calculate `dueDateOffset` from issue date to due date using `differenceInDays()` [apps/dashboard/src/components/invoice/form.tsx:312]().
2. Call `createRecurringInvoiceMutation.mutateAsync()` to create the series [apps/dashboard/src/components/invoice/form.tsx:314]().
3. Store `invoiceRecurringId` in form state to prevent duplicate series on retry [apps/dashboard/src/components/invoice/form.tsx:345]().
4. Check if issue date is in the future using `isDateInFutureUTC()` [apps/dashboard/src/components/invoice/form.tsx:356]().
5. If future: set status to "scheduled" and let the scheduler handle sending [apps/dashboard/src/components/invoice/form.tsx:365-375]().

**Regular Invoice Flow:**
1. Call `createInvoiceMutation.mutate()` with the selected delivery type [apps/dashboard/src/components/invoice/form.tsx:385-399]().
2. Backend generates PDF/HTML, sends email if needed, creates Stripe payment link.
3. Invalidate multiple query caches: invoice list, invoice summary, payment status, global search [apps/dashboard/src/components/invoice/form.tsx:86-112]().

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:293-400]()

## Template System

### Template Schema and Customization

Templates define the appearance and behavior of invoices:

```mermaid
graph TB
    subgraph "Template Configuration"
        InvoiceSettings["Invoice Settings<br/>size, currency, dateFormat"]
        TaxPricing["Tax & Pricing<br/>includeTax, includeVat, includeDiscount"]
        EmailSettings["Email Settings<br/>includePdf, sendCopy"]
        PaymentSettings["Payment Settings<br/>paymentEnabled, paymentTermsDays"]
    end
    
    subgraph "Template Actions"
        SettingsMenu["SettingsMenu Component"]
        TemplateUpsert["invoiceTemplate.upsert API"]
        TemplateSelector["TemplateSelector Component"]
    end
    
    subgraph "Storage"
        InvoiceTemplatesTable["invoice_templates table"]
        DefaultTemplate["isDefault flag"]
    end
    
    SettingsMenu --> InvoiceSettings
    SettingsMenu --> TaxPricing
    SettingsMenu --> EmailSettings
    SettingsMenu --> PaymentSettings
    
    SettingsMenu --> TemplateUpsert
    TemplateSelector --> TemplateUpsert
    
    TemplateUpsert --> InvoiceTemplatesTable
    InvoiceTemplatesTable --> DefaultTemplate
```

The `invoiceTemplateSchema` includes fields for complete customization:

**Core Settings:**
- `size`: "a4" | "letter" [apps/dashboard/src/components/invoice/form-context.tsx:35]()
- `currency`: ISO currency code [apps/dashboard/src/components/invoice/form-context.tsx:32]()
- `dateFormat`: Support for multiple international formats [apps/dashboard/src/components/invoice/form-context.tsx:47]()

**Tax Flags:**
- `includeVat`, `includeTax`, `includeLineItemTax`, `includeDiscount` [apps/dashboard/src/components/invoice/form-context.tsx:36-43]()
- `includeDecimals`, `includeUnits`, `includeQr` [apps/dashboard/src/components/invoice/form-context.tsx:39-42]()

**Payment Settings:**
- `paymentEnabled`: Enable Stripe payment links [apps/dashboard/src/components/invoice/form-context.tsx:51]()
- `paymentTermsDays`: Default payment terms (0-365 days) [apps/dashboard/src/components/invoice/form-context.tsx:52]()

**Sources:** [apps/dashboard/src/components/invoice/form-context.tsx:10-57](), [apps/dashboard/src/components/invoice/settings-menu.tsx:131-235]()

### PDF Generation Pipeline

The PDF template uses `@react-pdf/renderer` to generate professional invoices:

```mermaid
graph LR
    subgraph "Input Data"
        Invoice["Invoice object<br/>types.ts"]
        Template["Template settings"]
        LineItems["Line items array"]
    end
    
    subgraph "PDF Components"
        PdfTemplate["PdfTemplate function<br/>packages/invoice/src/templates/pdf/index.tsx"]
        Meta["Meta component<br/>Invoice #, dates"]
        LineItemsComp["LineItems component<br/>Table with items"]
        Summary["Summary component<br/>Subtotal, tax, total"]
        EditorContent["EditorContent component<br/>Rich text rendering"]
        QRCode["QRCode component<br/>QR code generation"]
    end
    
    subgraph "Output"
        PDFDocument["PDF Document<br/>Binary stream"]
    end
    
    Invoice --> PdfTemplate
    Template --> PdfTemplate
    LineItems --> PdfTemplate
    
    PdfTemplate --> Meta
    PdfTemplate --> LineItemsComp
    PdfTemplate --> Summary
    PdfTemplate --> EditorContent
    PdfTemplate --> QRCode
    
    Meta --> PDFDocument
    LineItemsComp --> PDFDocument
    Summary --> PDFDocument
    EditorContent --> PDFDocument
    QRCode --> PDFDocument
```

The PDF generation process in `packages/invoice/src/templates/pdf/index.tsx`:

1. **Font Registration:** Registers Inter font family with weights 400-700 and italic variants [packages/invoice/src/templates/pdf/index.tsx:13-54]().
2. **QR Code Generation:** Uses `qrcode` package to generate QR code data URL if `template.includeQr` is enabled [packages/invoice/src/templates/pdf/index.tsx:94-99]().
3. **Document Structure:** Creates a single `Page` with `size` from template [packages/invoice/src/templates/pdf/index.tsx:103-113]().
4. **Layout:** Uses flexbox layout with components like `Meta`, `LineItems`, and `Summary` [packages/invoice/src/templates/pdf/index.tsx:123-214]().

**Sources:** [packages/invoice/src/templates/pdf/index.tsx:60-241]()

### HTML Preview Template

The HTML template provides real-time preview in the dashboard:

```mermaid
graph TB
    subgraph "HTML Template"
        HtmlTemplate["HtmlTemplate component<br/>packages/invoice/src/templates/html/index.tsx"]
        ScrollArea["ScrollArea with fixed dimensions"]
        ResponsiveGrid["Responsive grid layout"]
    end
    
    subgraph "Shared Components"
        EditorContent["EditorContent<br/>Renders TipTap JSON"]
        LineItems["LineItems table"]
        Summary["Summary calculator"]
        Meta["Meta information"]
    end
    
    subgraph "Styling"
        TailwindCSS["Tailwind CSS classes"]
        DarkMode["Dark mode support"]
        MobileOptimized["Mobile-optimized layout"]
    end
    
    HtmlTemplate --> ScrollArea
    ScrollArea --> ResponsiveGrid
    ResponsiveGrid --> Meta
    ResponsiveGrid --> EditorContent
    ResponsiveGrid --> LineItems
    ResponsiveGrid --> Summary
    
    EditorContent --> TailwindCSS
    LineItems --> TailwindCSS
    Summary --> TailwindCSS
    
    TailwindCSS --> DarkMode
    TailwindCSS --> MobileOptimized
```

The HTML template mirrors the PDF structure but uses:
- `ScrollArea` component for viewport management [packages/invoice/src/templates/html/index.tsx:40-48]().
- Responsive grid classes for mobile support [packages/invoice/src/templates/html/index.tsx:70-71]().
- TipTap-compatible `EditorContent` for rich text blocks [packages/invoice/src/templates/html/index.tsx:75-81]().

**Sources:** [packages/invoice/src/templates/html/index.tsx:17-145]()

## Calculation Engine

### Real-Time Summary Updates

The `Summary` component recalculates totals on every form change:

1. **Watch Dependencies:** Monitors `lineItems`, `discount`, tax rates, and template flags [apps/dashboard/src/components/invoice/summary.tsx:16-71]().
2. **Calculate:** Calls `calculateTotal()` with current values [apps/dashboard/src/components/invoice/summary.tsx:73-86]().
3. **Update Form:** Uses `setValue()` to update computed fields: `amount`, `vat`, `tax`, `subtotal` [apps/dashboard/src/components/invoice/summary.tsx:88-94]().
4. **Animated Display:** Shows total with `AnimatedNumber` component for smooth transitions [apps/dashboard/src/components/invoice/summary.tsx:241-250]().

**Sources:** [apps/dashboard/src/components/invoice/summary.tsx:12-254]()

## Delivery Types

### Delivery Type State Machine

```mermaid
stateDiagram-v2
    [*] --> Create
    Create --> CreateAndSend
    Create --> Scheduled
    CreateAndSend --> Create
    CreateAndSend --> Scheduled
    Scheduled --> Create
    Scheduled --> CreateAndSend
    
    Create --> Recurring: if not in series
    CreateAndSend --> Recurring: if not in series
    Recurring --> [*]: creates series
```

The delivery type determines how the `SubmitButton` behaves:
- `create`: Saves without sending [apps/dashboard/src/components/invoice/form-context.tsx:48]().
- `create_and_send`: Saves and emails immediately.
- `scheduled`: Saves and schedules for a future date.
- `recurring`: Creates a series for repeated generation.

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:51-52](), [apps/dashboard/src/components/invoice/form-context.tsx:48]()

## Recurring Invoices

### Recurring Configuration Schema

Recurring invoices support multiple frequency types with complex validation:

```mermaid
graph TB
    subgraph "Frequency Types"
        Weekly["weekly<br/>Requires: frequencyDay (0-6)"]
        Biweekly["biweekly<br/>Requires: frequencyDay (0-6)"]
        MonthlyDate["monthly_date<br/>Requires: frequencyDay (1-31)"]
        MonthlyWeekday["monthly_weekday<br/>Requires: frequencyDay (0-6) + frequencyWeek (1-5)"]
        MonthlyLastDay["monthly_last_day<br/>No additional fields"]
        Quarterly["quarterly<br/>Requires: frequencyDay (1-31)"]
        SemiAnnual["semi_annual<br/>Requires: frequencyDay (1-31)"]
        Annual["annual<br/>Requires: frequencyDay (1-31)"]
        Custom["custom<br/>Requires: frequencyInterval (days)"]
    end
    
    subgraph "End Types"
        Never["never<br/>Continues indefinitely"]
        OnDate["on_date<br/>Requires: endDate"]
        AfterCount["after_count<br/>Requires: endCount"]
    end
    
    subgraph "Validation"
        SuperRefine["superRefine() validation<br/>form-context.tsx:89-212"]
    end
    
    Weekly --> SuperRefine
    Biweekly --> SuperRefine
    MonthlyDate --> SuperRefine
    MonthlyWeekday --> SuperRefine
    MonthlyLastDay --> SuperRefine
    Quarterly --> SuperRefine
    SemiAnnual --> SuperRefine
    Annual --> SuperRefine
    Custom --> SuperRefine
    
    Never --> SuperRefine
    OnDate --> SuperRefine
    AfterCount --> SuperRefine
```

The `recurringConfigSchema` uses Zod's `superRefine()` for complex validation:
- **Weekly/Biweekly:** `frequencyDay` must be 0-6 (Sunday-Saturday) [apps/dashboard/src/components/invoice/form-context.tsx:91-122]().
- **Monthly Date/Quarterly/Semi-Annual/Annual:** `frequencyDay` must be 1-31 (day of month) [apps/dashboard/src/components/invoice/form-context.tsx:135-153]().
- **Monthly Weekday:** Both `frequencyDay` (0-6) and `frequencyWeek` (1-5) are required [apps/dashboard/src/components/invoice/form-context.tsx:156-184]().

**Sources:** [apps/dashboard/src/components/invoice/form-context.tsx:69-212]()

## Stripe Payment Integration

### Payment Status and Refunds

Invoices integrated with Stripe support payment tracking and refunds:

```mermaid
graph LR
    subgraph "Invoice Actions"
        InvoiceActions["InvoiceActions component<br/>invoice-actions.tsx"]
        RefundMutation["refundPayment mutation"]
        ReceiptDownload["Download Receipt"]
    end
    
    subgraph "Logic Gates"
        CanRefund{"status === 'paid' &&<br/>paymentIntentId exists?"}
        CanDownloadReceipt{"status === 'paid'?"}
    end
    
    subgraph "API"
        StripeAPI["Stripe API via backend"]
    end
    
    InvoiceActions --> CanRefund
    InvoiceActions --> CanDownloadReceipt
    
    CanRefund -->|true| RefundMutation
    RefundMutation --> StripeAPI
    
    CanDownloadReceipt -->|true| ReceiptDownload
```

The `InvoiceActions` component manages payment-related logic:
- **Refunds:** Only available for `paid` invoices with a valid `paymentIntentId` [apps/dashboard/src/components/invoice-actions.tsx:72]().
- **Receipts:** Available for all `paid` invoices [apps/dashboard/src/components/invoice-actions.tsx:73]().
- **Reminders:** Can be sent for unpaid invoices [apps/dashboard/src/components/invoice-actions.tsx:134-145]().

**Sources:** [apps/dashboard/src/components/invoice-actions.tsx:47-185]()

## Data Flow and Query Invalidation

### Cache Invalidation Strategy

After invoice mutations, multiple query caches are invalidated:

```mermaid
graph TB
    subgraph "Mutation Types"
        DraftMutation["invoice.draft<br/>Auto-save"]
        CreateMutation["invoice.create<br/>Finalize"]
        RecurringMutation["invoiceRecurring.create<br/>Series"]
    end
    
    subgraph "Invalidated Queries"
        InvoiceList["invoice.get.infiniteQuery"]
        InvoiceSummary["invoice.invoiceSummary"]
        InvoiceById["invoice.getById"]
        PaymentStatus["invoice.paymentStatus"]
        GlobalSearch["search.global"]
    end
    
    DraftMutation --> InvoiceList
    DraftMutation --> InvoiceSummary
    
    CreateMutation --> InvoiceList
    CreateMutation --> InvoiceById
    CreateMutation --> InvoiceSummary
    CreateMutation --> PaymentStatus
    CreateMutation --> GlobalSearch
```

**Sources:** [apps/dashboard/src/components/invoice/form.tsx:66-105](), [apps/dashboard/src/components/invoice-actions.tsx:81-132]()

---

