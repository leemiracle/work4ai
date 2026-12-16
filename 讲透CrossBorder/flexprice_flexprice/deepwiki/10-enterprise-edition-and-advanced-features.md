<!-- source: DeepWiki mcp.deepwiki.com · repo flexprice/flexprice · page 10 Enterprise Edition and Advanced Features · fetched 2026-11-17 -->

# Enterprise Edition and Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/api/dto/invoice_modification.go](internal/api/dto/invoice_modification.go)
- [internal/api/dto/taxassociation.go](internal/api/dto/taxassociation.go)
- [internal/api/v1/invoice_modification.go](internal/api/v1/invoice_modification.go)
- [internal/api/v1/tax.go](internal/api/v1/tax.go)
- [internal/domain/taxassociation/model.go](internal/domain/taxassociation/model.go)
- [internal/ee/service/credit_adjustment.go](internal/ee/service/credit_adjustment.go)
- [internal/ee/service/credit_adjustment_test.go](internal/ee/service/credit_adjustment_test.go)
- [internal/ee/service/credit_expiry_invoice_race_test.go](internal/ee/service/credit_expiry_invoice_race_test.go)
- [internal/ee/service/invoice.go](internal/ee/service/invoice.go)
- [internal/ee/service/invoice_apply_taxes_draft_test.go](internal/ee/service/invoice_apply_taxes_draft_test.go)
- [internal/ee/service/invoice_checkout.go](internal/ee/service/invoice_checkout.go)
- [internal/ee/service/invoice_checkout_test.go](internal/ee/service/invoice_checkout_test.go)
- [internal/ee/service/invoice_line_item_edit.go](internal/ee/service/invoice_line_item_edit.go)
- [internal/ee/service/invoice_modification_test.go](internal/ee/service/invoice_modification_test.go)
- [internal/ee/service/invoice_test.go](internal/ee/service/invoice_test.go)
- [internal/ee/service/tax.go](internal/ee/service/tax.go)
- [internal/ee/service/tax_preview_test.go](internal/ee/service/tax_preview_test.go)
- [internal/repository/ent/taxassociation.go](internal/repository/ent/taxassociation.go)
- [internal/types/tax.go](internal/types/tax.go)
- [internal/types/taxassociation.go](internal/types/taxassociation.go)
- [internal/types/taxrate.go](internal/types/taxrate.go)

</details>



The Enterprise Edition of FlexPrice extends the core billing engine with high-scale capabilities, advanced financial workflows, and deep revenue analytics. This tier is designed for organizations requiring sophisticated cost tracking, multi-regional tax compliance, automated document generation, and robust cloud marketplace integrations.

## Enterprise Services and Licensing

FlexPrice Enterprise utilizes a modular architecture where advanced capabilities are injected into the core system using the `ServiceParams` pattern [internal/ee/service/invoice.go:98-108](). This design keeps open-source deployments lightweight while enabling specialized services for enterprise tenants, such as `InvoiceService` [internal/ee/service/invoice.go:36-96]() and `CreditAdjustmentService` [internal/ee/service/credit_adjustment.go:18-20]().

Enterprise logic resides within the `internal/ee` package, extending base repositories and domain models with multi-cadence calculations, advanced credit management, and checkout session gating.

For details, see [Enterprise Services and Licensing](#10.1).

### Enterprise Service Injection
The following diagram links natural-language enterprise concepts to their exact code implementations.

**Enterprise Code Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        [EnterpriseBillingService]
        [EnterpriseInvoiceManager]
        [CreditAdjustmentEngine]
    end
    subgraph "Code_Entity_Space"
        [billingService] --> [CalculateMeterUsageCharges]
        [invoiceService] --> [UpdateLineItem]
        [creditAdjustmentService] --> [CalculateCreditAdjustments]
    end
    
    [EnterpriseBillingService] -.-> [billingService]
    [EnterpriseInvoiceManager] -.-> [invoiceService]
    [CreditAdjustmentEngine] -.-> [creditAdjustmentService]
```
Sources: [internal/ee/service/invoice.go:36-96](), [internal/ee/service/invoice_line_item_edit.go:35-130](), [internal/ee/service/credit_adjustment.go:18-65]()

## Costsheet and Revenue Analytics

The Costsheet system allows businesses to track internal costs (such as cloud infrastructure or third-party API expenses) alongside customer revenue. By defining prices within a `CostSheet`, the system calculates real-time margins and ROI.

The revenue analytics pipeline processes usage data from ClickHouse tables, exposing granular endpoints for margin and revenue trend analysis.

For details, see [Costsheet and Revenue Analytics](#10.2).

## Tax Management System

The Enterprise Tax Management system provides a comprehensive framework for global tax compliance. It enables the creation of complex tax rates and associations, applying them dynamically to tenants, customers, and subscriptions using priority hierarchies.

The `invoiceService` handles automatic tax recalculation on invoices [internal/ee/service/invoice.go:85-88](), updating `total_tax`, `total`, and `amount_due` idempotently via `TaxApplied` records. The `TaxService` [internal/ee/service/tax.go:20-49]() manages CRUD operations for `TaxRate` [internal/ee/service/tax.go:22-27](), `TaxAssociation` [internal/ee/service/tax.go:30-34](), and `TaxApplied` [internal/ee/service/tax.go:39-43]() entities, including linking tax rates to various entities [internal/ee/service/tax.go:37]().

For details, see [Tax Management System](#10.3).

### Tax Entity Relationships
| Component | Responsibility | Code Entity |
| :--- | :--- | :--- |
| **Tax Rate** | Defines tax percentage or fixed amounts | `taxrate.TaxRate` |
| **Tax Association** | Links tax rates to specific entities | `taxassociation.TaxAssociation` |
| **Applied Tax** | Record of tax applied to an invoice | `taxapplied.TaxApplied` |

Sources: [internal/ee/service/invoice.go:85-88](), [internal/ee/service/invoice_line_item_edit.go:16-33](), [internal/ee/service/tax.go:20-49](), [internal/domain/taxassociation/model.go:11-42](), [internal/types/taxassociation.go:28-33]()

## PDF Invoice Generation

Enterprise tenants can automate the generation of professional, brand-aligned PDF invoices using the **Typst** typesetting engine. Templates consume structured invoice payloads to produce high-performance rendered documents.

The `InvoiceService` interface provides retrieval methods such as `GetInvoicePDF` [internal/ee/service/invoice.go:57]() and `GetInvoicePDFUrl` [internal/ee/service/invoice.go:58](), which integrate with S3 storage for presigned URL generation.

For details, see [PDF Invoice Generation](#10.4).

## Data Export and Scheduled Reports

The export system enables asynchronous extraction of large datasets, including usage analytics, invoice histories, credit usage reports, and raw event streams. It relies on Temporal workflows to ensure reliable, retriable execution for massive data volumes with S3-based delivery.

For details, see [Data Export and Scheduled Reports](#10.5).

## Revenue Dashboard and Business Intelligence

The `DashboardService` aggregates data across billing, invoicing, and usage domains to provide high-level business intelligence. It supports revenue trend analysis, recent subscription summaries, and invoice payment status breakdowns.

For details, see [Revenue Dashboard and Business Intelligence](#10.6).

## Outbound Webhooks and System Events

The Enterprise edition features an outbound webhook system powered by **Svix**. The `WebhookService` publishes `SystemEvent` records for critical lifecycle state changes across all core domain entities, supporting customizable payload factories and automated subscription update derivations.

For details, see [Outbound Webhooks and System Events](#10.7).

## Advanced Billing and Invoice Workflows

Enterprise FlexPrice supports sophisticated invoice modifications, manual draft updates, and credit adjustments. The `invoiceService` exposes endpoints for editing draft line items [internal/ee/service/invoice_line_item_edit.go:35-130]() and executing bulk additions [internal/ee/service/invoice_line_item_edit.go:132-200](). The `ExecuteInvoiceModifyRequest` [internal/api/dto/invoice_modification.go:14-17]() DTO defines the structure for these modifications, allowing actions like `add`, `update`, and `remove` for line items [internal/api/dto/invoice_modification.go:37-39](). The `recalculateTotalsFromLineItems` method [internal/ee/service/invoice_line_item_edit.go:16-33]() ensures that invoice totals are correctly re-derived after any line item changes.

**Invoice Recalculation and Modification Flow**
```mermaid
graph TD
    subgraph "Execution_Flow"
        A[ExecuteInvoiceModifyRequest] --> B{InvoiceModifyType};
        B -- "type: line_item" --> C[InvoiceModifyLineItemParams];
        C -- "action: add" --> D[AddBulkLineItem];
        C -- "action: update" --> E[UpdateLineItem];
        C -- "action: remove" --> F[RemoveBulkLineItem];
        D --> G[recalculateTotalsFromLineItems];
        E --> G;
        F --> G;
        G --> H[InvoiceRepo.Update];
    end
    subgraph "Code_Entities"
        invoiceService -- "calls" --> AddBulkLineItem;
        invoiceService -- "calls" --> UpdateLineItem;
        invoiceService -- "calls" --> RemoveBulkLineItem;
        invoice.Invoice -- "contains" --> invoice.InvoiceLineItem;
    end
```
Sources: [internal/api/dto/invoice_modification.go:14-17](), [internal/api/dto/invoice_modification.go:37-39](), [internal/ee/service/invoice_line_item_edit.go:16-33](), [internal/ee/service/invoice_line_item_edit.go:35-130](), [internal/ee/service/invoice_line_item_edit.go:132-200](), [internal/ee/service/invoice_line_item_edit.go:202-431]()

## Cloud Marketplace Integrations

FlexPrice provides robust integrations with AWS and GCP Marketplaces, allowing usage-based billing through cloud provider agreements. The system manages the `marketplace_usage_record` table, snapshot cron workflows, agreement registration, and Workload Identity Federation.

For details, see [Cloud Marketplace Integrations](#10.8).

Sources: [internal/ee/service/invoice.go:36-96](), [internal/ee/service/invoice_line_item_edit.go:16-130](), [internal/ee/service/credit_adjustment.go:18-65](), [internal/api/dto/invoice_modification.go:14-17]()

---

