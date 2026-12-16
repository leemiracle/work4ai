<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · page 4 Business Applications · fetched 2026-11-17 -->

# Business Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/account/models/account_account.py](addons/account/models/account_account.py)
- [addons/account/models/account_document_import_mixin.py](addons/account/models/account_document_import_mixin.py)
- [addons/account/models/account_full_reconcile.py](addons/account/models/account_full_reconcile.py)
- [addons/account/models/account_move.py](addons/account/models/account_move.py)
- [addons/account/models/account_move_line.py](addons/account/models/account_move_line.py)
- [addons/account/models/account_partial_reconcile.py](addons/account/models/account_partial_reconcile.py)
- [addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.js](addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.js)
- [addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.xml](addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.xml)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.js](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.js)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.scss](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.scss)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.xml](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.xml)
- [addons/account/static/src/components/many2x_tax_tags/many2x_tax_tags.js](addons/account/static/src/components/many2x_tax_tags/many2x_tax_tags.js)
- [addons/account/static/src/scss/account.scss](addons/account/static/src/scss/account.scss)
- [addons/account/tests/test_account_incoming_supplier_invoice.py](addons/account/tests/test_account_incoming_supplier_invoice.py)
- [addons/account/tests/test_account_move_attachment.py](addons/account/tests/test_account_move_attachment.py)
- [addons/account/tests/test_account_move_date_algorithm.py](addons/account/tests/test_account_move_date_algorithm.py)
- [addons/account/tests/test_account_move_entry.py](addons/account/tests/test_account_move_entry.py)
- [addons/account/tests/test_account_move_in_invoice.py](addons/account/tests/test_account_move_in_invoice.py)
- [addons/account/tests/test_account_move_in_refund.py](addons/account/tests/test_account_move_in_refund.py)
- [addons/account/tests/test_account_move_out_invoice.py](addons/account/tests/test_account_move_out_invoice.py)
- [addons/account/tests/test_account_move_out_refund.py](addons/account/tests/test_account_move_out_refund.py)
- [addons/account/tests/test_account_move_payments_widget.py](addons/account/tests/test_account_move_payments_widget.py)
- [addons/account/tests/test_account_move_reconcile.py](addons/account/tests/test_account_move_reconcile.py)
- [addons/account/tests/test_account_to_check.py](addons/account/tests/test_account_to_check.py)
- [addons/account/tests/test_early_payment_discount.py](addons/account/tests/test_early_payment_discount.py)
- [addons/account/tests/test_sequence_mixin.py](addons/account/tests/test_sequence_mixin.py)
- [addons/account/tests/test_transfer_wizard.py](addons/account/tests/test_transfer_wizard.py)
- [addons/account/views/account_account_views.xml](addons/account/views/account_account_views.xml)
- [addons/account/views/account_move_views.xml](addons/account/views/account_move_views.xml)
- [addons/account/wizard/account_automatic_entry_wizard.py](addons/account/wizard/account_automatic_entry_wizard.py)
- [addons/account_edi_ubl_cii/tests/test_files/bis3_bill_group_by_tax.xml](addons/account_edi_ubl_cii/tests/test_files/bis3_bill_group_by_tax.xml)
- [addons/base_install_request/__manifest__.py](addons/base_install_request/__manifest__.py)
- [addons/base_install_request/data/mail_templates.xml](addons/base_install_request/data/mail_templates.xml)
- [addons/base_install_request/models/ir_module_module.py](addons/base_install_request/models/ir_module_module.py)
- [addons/base_install_request/wizard/base_module_install_request.py](addons/base_install_request/wizard/base_module_install_request.py)
- [addons/base_install_request/wizard/base_module_install_request_views.xml](addons/base_install_request/wizard/base_module_install_request_views.xml)
- [addons/crm/data/mail_templates.xml](addons/crm/data/mail_templates.xml)
- [addons/crm/models/__init__.py](addons/crm/models/__init__.py)
- [addons/crm/models/crm_lead.py](addons/crm/models/crm_lead.py)
- [addons/crm/models/crm_team.py](addons/crm/models/crm_team.py)
- [addons/crm/static/src/components/breadcrumbs/crm_breadcrumbs.js](addons/crm/static/src/components/breadcrumbs/crm_breadcrumbs.js)
- [addons/crm/static/src/components/breadcrumbs/crm_breadcrumbs.xml](addons/crm/static/src/components/breadcrumbs/crm_breadcrumbs.xml)
- [addons/crm/static/src/components/lead_generation_dropdown/lead_generation_dropdown.js](addons/crm/static/src/components/lead_generation_dropdown/lead_generation_dropdown.js)
- [addons/crm/static/src/components/lead_generation_dropdown/lead_generation_dropdown.xml](addons/crm/static/src/components/lead_generation_dropdown/lead_generation_dropdown.xml)
- [addons/crm/static/src/components/promote_mail_plugins_dialog/promote_mail_plugins_dialog.js](addons/crm/static/src/components/promote_mail_plugins_dialog/promote_mail_plugins_dialog.js)
- [addons/crm/static/src/components/promote_mail_plugins_dialog/promote_mail_plugins_dialog.xml](addons/crm/static/src/components/promote_mail_plugins_dialog/promote_mail_plugins_dialog.xml)
- [addons/crm/static/src/components/team_switcher/team_switcher.js](addons/crm/static/src/components/team_switcher/team_switcher.js)
- [addons/crm/static/src/components/team_switcher/team_switcher.xml](addons/crm/static/src/components/team_switcher/team_switcher.xml)
- [addons/crm/static/src/views/crm_form/crm_pls_tooltip_button.js](addons/crm/static/src/views/crm_form/crm_pls_tooltip_button.js)
- [addons/crm/static/src/views/crm_search_model.js](addons/crm/static/src/views/crm_search_model.js)
- [addons/crm/static/tests/crm_team_switcher.test.js](addons/crm/static/tests/crm_team_switcher.test.js)
- [addons/crm/tests/test_crm_lead.py](addons/crm/tests/test_crm_lead.py)
- [addons/crm/tests/test_crm_lead_assignment.py](addons/crm/tests/test_crm_lead_assignment.py)
- [addons/crm/views/crm_lead_views.xml](addons/crm/views/crm_lead_views.xml)
- [addons/crm/views/res_config_settings_views.xml](addons/crm/views/res_config_settings_views.xml)
- [addons/mail/models/mail_thread_main_attachment.py](addons/mail/models/mail_thread_main_attachment.py)
- [addons/mail/static/src/core/web/activity_menu.js](addons/mail/static/src/core/web/activity_menu.js)
- [addons/phone_validation/models/mail_thread_phone.py](addons/phone_validation/models/mail_thread_phone.py)
- [addons/purchase/models/purchase_order.py](addons/purchase/models/purchase_order.py)
- [addons/purchase/models/purchase_order_line.py](addons/purchase/models/purchase_order_line.py)
- [addons/purchase/tests/test_purchase.py](addons/purchase/tests/test_purchase.py)
- [addons/purchase/views/purchase_views.xml](addons/purchase/views/purchase_views.xml)
- [addons/purchase_requisition/views/purchase_views.xml](addons/purchase_requisition/views/purchase_views.xml)
- [addons/purchase_stock/wizard/product_replenish.py](addons/purchase_stock/wizard/product_replenish.py)
- [addons/sale/models/sale_order.py](addons/sale/models/sale_order.py)
- [addons/sale/models/sale_order_line.py](addons/sale/models/sale_order_line.py)
- [addons/sale/tests/test_sale_order.py](addons/sale/tests/test_sale_order.py)
- [addons/sale/views/sale_order_views.xml](addons/sale/views/sale_order_views.xml)
- [addons/sale_management/tests/test_sale_ui.py](addons/sale_management/tests/test_sale_ui.py)
- [addons/test_mail_sms/tests/test_mail_thread_phone.py](addons/test_mail_sms/tests/test_mail_thread_phone.py)
- [addons/website_sale/views/sale_order_views.xml](addons/website_sale/views/sale_order_views.xml)

</details>



This document provides an overview of the major business application modules built on the Odoo framework. Business applications implement domain-specific business logic for areas such as Accounting, Sales, Inventory, Manufacturing, Human Resources, and Project Management by extending the core ORM and web infrastructure.

For details on the underlying ORM system, see [Core Architecture](#2). For specific application deep-dives, see the child pages:
- [Accounting & Finance](#4.1)
- [Sales & Commerce](#4.2)
- [Inventory & Stock](#4.3)
- [Manufacturing (MRP)](#4.4)
- [Human Resources](#4.5)
- [Project Management](#4.6)

## Overview

Business applications in Odoo are collections of models, views, and business logic that solve specific business needs. All business models inherit from `models.Model` (via the ORM's `BaseModel`) and commonly include mixins like `mail.thread`, `mail.activity.mixin`, and `portal.mixin` to add standard functionality.

### Code to Entity Mapping: Core Business Models

The following diagram bridges natural language business concepts to the specific Python classes and JS entities that implement them.

```mermaid
graph TB
    subgraph "Accounting & Finance"
        AccountMove["account.move<br/>(Journal Entry / Invoice)"]
        AccountMoveLine["account.move.line<br/>(Journal Item)"]
        AccountAccount["account.account<br/>(Chart of Account Node)"]
    end

    subgraph "Sales & Commerce"
        SaleOrder["sale.order<br/>(Quotation / Sales Order)"]
        PurchaseOrder["purchase.order<br/>(RFQ / Purchase Order)"]
        SaleOrderLine["sale.order.line<br/>(Product Demand)"]
    end

    subgraph "Inventory & Stock"
        StockMove["stock.move<br/>(Inventory Movement)"]
        StockPicking["stock.picking<br/>(Transfer / Delivery)"]
        StockQuant["stock.quant<br/>(On-hand Quantity)"]
    end

    subgraph "Manufacturing"
        MrpProduction["mrp.production<br/>(Manufacturing Order)"]
        MrpBom["mrp.bom<br/>(Bill of Materials)"]
    end

    subgraph "Human Resources"
        HrEmployee["hr.employee<br/>(Employee)"]
        HrLeave["hr.leave<br/>(Leaves)"]
        HrExpense["hr.expense<br/>(Expenses)"]
    end

    subgraph "Project Management"
        ProjectTask["project.task<br/>(Task)"]
        ProjectProject["project.project<br/>(Project)"]
    end

    SaleOrder -->|creates invoices| AccountMove
    PurchaseOrder -->|receives products via| StockPicking
    SaleOrder -->|triggers| StockMove
    MrpProduction -->|consumes| StockMove
    StockMove -->|updates| StockQuant
    AccountMove -->|contains| AccountMoveLine
    AccountMoveLine -->|targets| AccountAccount
```

**Sources:** [addons/account/models/account_move.py:73-76](), [addons/sale/models/sale_order.py:34-37](), [addons/stock/models/stock_move.py:18-20](), [addons/mrp/models/mrp_production.py:38-41](), [addons/hr/models/hr_employee.py:31-39](), [addons/hr_holidays/models/hr_leave.py:34-69](), [addons/project/models/project_task.py:90-92]()

## Common Patterns

### Model Inheritance and Mixins

Business application models extensively use inheritance and mixins to add standard features:

- `mail.thread` and `mail.activity.mixin` add chatter and activity scheduling capabilities.
- `portal.mixin` enables portal access for external users.
- `sequence.mixin` supports automatic numbering/sequencing of documents.
- Domain-specific mixins, e.g., `account.document.import.mixin` for accounting documents, `product.catalog.mixin` for product-related catalog features.

For example, the core financial model `account.move` inherits mixins for portal support, mail threading, activity tracking, auto-sequencing, and document import capabilities, making it a rich integrated document model.

Similarly, `sale.order` inherits portal, mail, UTM tracking, and product catalog mixins for a comprehensive sales order entity.

### State Management

Most business models implement controlled state machines via selection fields to represent document lifecycles. Common examples include:

| Model              | States                                    | Description                                |
|--------------------|-------------------------------------------|--------------------------------------------|
| `account.move`      | `draft`, `posted`, `cancel`               | Journal entry invoice lifecycle [addons/account/models/account_move.py:139-151]() |
| `sale.order`        | `draft`, `sent`, `sale`, `cancel`         | Sales order workflow [addons/sale/models/sale_order.py:85-94]()               |
| `purchase.order`    | `draft`, `sent`, `to approve`, `purchase`, `cancel`    | Purchase order lifecycle [addons/purchase/models/purchase_order.py:108-114]()   |
| `stock.move`        | `draft`, `waiting`, `confirmed`, `assigned`, `done`, `cancel` | Stock operation states [addons/stock/models/stock_move.py:107-120]()          |
| `hr.leave`          | `confirm`, `refuse`, `validate1`, `validate`, `cancel` | Leave request lifecycle [addons/hr_holidays/models/hr_leave.py:129-135]()       |
| `project.task`      | `01_in_progress`, `02_changes_requested`, `03_approved`, `1_done`, `1_canceled`, `04_waiting_normal` | Project task stages [addons/project/models/project_task.py:168-175]()           |

This explicit state management enables fine-grained control flows and UI representations.

### Multi-Company Architecture

Odoo enforces multi-company data isolation mainly through `company_id` fields combined with `_check_company_auto = True` model attributes. This ensures that related records belong to the same company or an allowed subset, preventing accidental data cross-contamination.

For example:

- The `account.move` model uses `_check_company_auto = True` and defines `company_id` fields which are precomputed and indexed for multi-company safety.
- Similarly, `account.move.line` also carries `company_id` related to the parent move.

This multi-company enforcement is pervasive across business apps to support complex corporate structures in a single database.

**Sources:** [addons/account/models/account_move.py:79,189-194](), [addons/account/models/account_move_line.py:24-35]()

## Application Integration Flows

### Sales to Inventory to Manufacturing Workflow

A typical integrated business flow involves the Sales, Inventory, and Manufacturing modules coordinated through triggers and automation in model actions:

```mermaid
sequenceDiagram
    participant SO as sale.order
    participant SOL as sale.order.line
    participant SM as stock.move
    participant MRP as mrp.production

    SO->>SO: action_confirm()
    SO->>SOL: Confirm order lines
    SOL->>SM: _action_launch_stock_rule()
    Note over SM: Stock moves created for products
    SM->>MRP: Create Manufacturing Order (if configured as make-to-order)
    MRP->>MRP: action_confirm()
    MRP->>SM: Mark Production Done (_action_done())
    SM->>SO: Update order delivered quantities
```

This workflow links commercial demand (sale orders) to the physical management of stock (stock moves and pickings) and production processes (MRP manufacturing orders), keeping data consistent across all systems.

**Sources:** [addons/sale/models/sale_order.py:26-31](), [addons/stock/models/stock_move.py:107-120](), [addons/mrp/models/mrp_production.py:38-41]()

## Key Business Application Domains

### Accounting & Finance

The Accounting application is central for financial management. The core model `account.move` represents financial journal entries, invoices, bills, payments, and bank statements. Each journal entry consists of many `account.move.line` records which detail individual transactions affecting payables, receivables, revenue, expenses, taxes, and balances.

Key features include:

- Comprehensive journal entry and invoice lifecycle management.
- Reconciliation and tax computation engines.
- Multi-currency and multi-company support.
- Electronic data interchange and fiscal localization.

For detailed documentation, see [Accounting & Finance](#4.1).

**Sources:** [addons/account/models/account_move.py:81-105](), [addons/account/models/account_move_line.py:23-35]()

### Sales & Commerce

Sales & Commerce manages the customer-facing commercial operations. The `sale.order` model represents quotations and confirmed sales orders, while `sale.order.line` specifies individual product demands.

This domain tightly integrates with CRM leads, purchase orders, e-commerce frontends, and point of sale. It manages pricing, discounts, invoicing, and delivery commitments.

For detailed documentation, see [Sales & Commerce](#4.2).

**Sources:** [addons/sale/models/sale_order.py:34-65](), [addons/sale/models/sale_order_line.py:12-35]()

### Inventory & Stock

Inventory & Stock manages physical product movements and stock levels in warehouses. The `stock.move` model represents inventory operations such as receipts, deliveries, and internal transfers. `stock.picking` documents transfer operations, and `stock.quant` tracks physical on-hand quantities.

Inventory rules, procurement, reservation, and valuation fully integrate with purchase, sales, and manufacturing.

For detailed documentation, see [Inventory & Stock](#4.3).

**Sources:** [addons/stock/models/stock_move.py:18-40](), [addons/stock/models/stock_move_line.py:15-35]()

### Manufacturing (MRP)

Manufacturing modules streamline production workflows via `mrp.production`, managing bills of materials and work orders.

Manufacturing workflows include:

- Create and track production orders.
- Manage product components and BoMs.
- Handle subcontracting and dropshipping.
- Integrate accounting and inventory impact.

For detailed documentation, see [Manufacturing (MRP)](#4.4).

**Sources:** [addons/mrp/models/mrp_production.py:38-65]()

### Human Resources

Human Resources manages employee data, contract versions, leaves, attendance, expenses, and recruitment.

Core models and features include:

- Employee management (`hr.employee`).
- Contract version history and work entry generation.
- Leave and attendance workflow.
- Expense claim lifecycle with accounting integration.
- Recruitment pipelines.

For detailed documentation, see [Human Resources](#4.5).

**Sources:** [addons/hr/models/hr_employee.py:31-39](), [addons/hr_holidays/models/hr_leave.py:34-69]()

### Project Management

Project Management focuses on tasks and projects (`project.task` and `project.project`), offering tools for:

- Task lifecycle and stage management.
- Integration with sales for billing and profitability.
- Timesheet and effort tracking.
- Project sharing portal.

For detailed documentation, see [Project Management](#4.6).

**Sources:** [addons/project/models/project_task.py:90-92]()

---

This high-level overview provides a structured entry point to Odoo’s major business applications, illustrating key models, relationships, and workflows. For deep technical details and domain-specific workflows, please refer to the linked child pages.

---

