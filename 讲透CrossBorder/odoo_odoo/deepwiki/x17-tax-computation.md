<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Tax Computation · fetched 2026-11-17 -->

# Tax Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/account/__init__.py](addons/account/__init__.py)
- [addons/account/models/account_cash_rounding.py](addons/account/models/account_cash_rounding.py)
- [addons/account/models/account_lock_exception.py](addons/account/models/account_lock_exception.py)
- [addons/account/models/account_tax.py](addons/account/models/account_tax.py)
- [addons/account/models/company.py](addons/account/models/company.py)
- [addons/account/models/partner.py](addons/account/models/partner.py)
- [addons/account/models/res_config_settings.py](addons/account/models/res_config_settings.py)
- [addons/account/models/res_partner_bank.py](addons/account/models/res_partner_bank.py)
- [addons/account/security/ir.access.csv](addons/account/security/ir.access.csv)
- [addons/account/static/src/components/account_payment_field/account_payment.xml](addons/account/static/src/components/account_payment_field/account_payment.xml)
- [addons/account/static/src/components/tax_totals/tax_totals.js](addons/account/static/src/components/tax_totals/tax_totals.js)
- [addons/account/static/src/components/tax_totals/tax_totals.xml](addons/account/static/src/components/tax_totals/tax_totals.xml)
- [addons/account/static/src/css/account_payment.scss](addons/account/static/src/css/account_payment.scss)
- [addons/account/static/src/helpers/account_tax.js](addons/account/static/src/helpers/account_tax.js)
- [addons/account/tests/__init__.py](addons/account/tests/__init__.py)
- [addons/account/tests/test_account_lock_exception.py](addons/account/tests/test_account_lock_exception.py)
- [addons/account/tests/test_account_tax.py](addons/account/tests/test_account_tax.py)
- [addons/account/tests/test_audit_trail.py](addons/account/tests/test_audit_trail.py)
- [addons/account/tests/test_base_document_layout.py](addons/account/tests/test_base_document_layout.py)
- [addons/account/tests/test_fiscal_position.py](addons/account/tests/test_fiscal_position.py)
- [addons/account/tests/test_mail_activity.py](addons/account/tests/test_mail_activity.py)
- [addons/account/tests/test_mail_tracking_value.py](addons/account/tests/test_mail_tracking_value.py)
- [addons/account/tests/test_res_partner_bank.py](addons/account/tests/test_res_partner_bank.py)
- [addons/account/tests/test_taxes_base_lines_tax_details.py](addons/account/tests/test_taxes_base_lines_tax_details.py)
- [addons/account/tests/test_taxes_global_discount.py](addons/account/tests/test_taxes_global_discount.py)
- [addons/account/tests/test_taxes_tax_totals_summary.py](addons/account/tests/test_taxes_tax_totals_summary.py)
- [addons/account/views/account_cash_rounding_view.xml](addons/account/views/account_cash_rounding_view.xml)
- [addons/account/views/account_tax_views.xml](addons/account/views/account_tax_views.xml)
- [addons/account/views/base_document_layout_views.xml](addons/account/views/base_document_layout_views.xml)
- [addons/account/views/partner_view.xml](addons/account/views/partner_view.xml)
- [addons/account/views/res_config_settings_views.xml](addons/account/views/res_config_settings_views.xml)
- [addons/account/wizard/base_document_layout.py](addons/account/wizard/base_document_layout.py)
- [addons/crm/tests/test_crm_pls.py](addons/crm/tests/test_crm_pls.py)
- [addons/gamification/__manifest__.py](addons/gamification/__manifest__.py)
- [addons/gamification/views/gamification_badge_user_views.xml](addons/gamification/views/gamification_badge_user_views.xml)
- [addons/hr_expense/static/src/components/attachment_view.js](addons/hr_expense/static/src/components/attachment_view.js)
- [addons/l10n_be/data/template/account.tax-be.csv](addons/l10n_be/data/template/account.tax-be.csv)
- [addons/l10n_be/models/res_company.py](addons/l10n_be/models/res_company.py)
- [addons/l10n_fr_account/data/template/account.tax-fr.csv](addons/l10n_fr_account/data/template/account.tax-fr.csv)
- [addons/l10n_lu/data/template/account.tax-lu.csv](addons/l10n_lu/data/template/account.tax-lu.csv)
- [addons/l10n_nl/data/template/account.tax-nl.csv](addons/l10n_nl/data/template/account.tax-nl.csv)
- [addons/mail/static/src/core/common/attachment_view.js](addons/mail/static/src/core/common/attachment_view.js)
- [addons/mail/static/src/core/common/attachment_view.xml](addons/mail/static/src/core/common/attachment_view.xml)
- [addons/mail/static/src/core/common/link_preview.js](addons/mail/static/src/core/common/link_preview.js)
- [addons/mail/static/src/core/common/link_preview.scss](addons/mail/static/src/core/common/link_preview.scss)
- [addons/mail/static/src/core/common/link_preview.xml](addons/mail/static/src/core/common/link_preview.xml)
- [addons/mail/static/src/discuss/voice_message/common/voice_player.js](addons/mail/static/src/discuss/voice_message/common/voice_player.js)
- [addons/mass_mailing_sale/models/mailing_mailing.py](addons/mass_mailing_sale/models/mailing_mailing.py)
- [addons/sale/models/utm_campaign.py](addons/sale/models/utm_campaign.py)
- [addons/sale/report/sale_report_views.xml](addons/sale/report/sale_report_views.xml)
- [addons/sale_crm/models/crm_lead.py](addons/sale_crm/models/crm_lead.py)
- [addons/test_mail/models/test_mail_corner_case_models.py](addons/test_mail/models/test_mail_corner_case_models.py)
- [odoo/api/__init__.py](odoo/api/__init__.py)
- [odoo/orm/commands.py](odoo/orm/commands.py)
- [odoo/orm/types.py](odoo/orm/types.py)

</details>



The tax computation system in Odoo provides a robust engine for calculating taxes across all business documents, including invoices, sales orders, and point-of-sale transactions. This system handles complex tax scenarios—such as multiple tax types (percentage, fixed, division), price-included/excluded calculations, tax groups, VAT validation via VIES, and extensive localization support.

For information about the broader accounting system, see [Core Accounting](4.1.1).

---

## 1. System Architecture Overview & Python/JS Synchronization

The tax computation architecture follows a dual-implementation pattern where core calculation logic is mirrored between Python (`account.tax` model) and JavaScript (`accountTaxHelpers` object). This ensures identical results across server-side ORM operations and client-side form rendering or POS interactions.

### Dual Implementation Synchronization

```mermaid
graph TB
    subgraph "Python Code Entity Space"
        AccountTaxModel["AccountTax._eval_taxes_computation()<br/>addons/account/models/account_tax.py"]
        FlattenPy["AccountTax.flatten_taxes_and_sort_them()<br/>addons/account/models/account_tax.py"]
        BatchPy["AccountTax.batch_for_taxes_computation()<br/>addons/account/models/account_tax.py"]
        PropagatePy["AccountTax.propagate_extra_taxes_base()<br/>addons/account/models/account_tax.py"]
    end
    
    subgraph "JavaScript Code Entity Space"
        JSHelpers["accountTaxHelpers<br/>addons/account/static/src/helpers/account_tax.js"]
        FlattenJS["accountTaxHelpers.flatten_taxes_and_sort_them()<br/>addons/account/static/src/helpers/account_tax.js"]
        BatchJS["accountTaxHelpers.batch_for_taxes_computation()<br/>addons/account/static/src/helpers/account_tax.js"]
        PropagateJS["accountTaxHelpers.propagate_extra_taxes_base()<br/>addons/account/static/src/helpers/account_tax.js"]
    end
    
    FlattenPy -.->|"Mirrors logic"| FlattenJS
    BatchPy -.->|"Mirrors logic"| BatchJS
    PropagatePy -.->|"Mirrors logic"| PropagateJS
    AccountTaxModel -.->|"Mirrors logic"| JSHelpers
```

**Main Entry Points by Use Case**

| Use Case          | Python Entry Point                        | JavaScript Entry Point                      | Purpose                          |
|-------------------|-----------------------------------------|--------------------------------------------|---------------------------------|
| Raw tax computation| `_eval_taxes_computation()`              | `get_tax_details()`                         | Core tax amount calculation      |
| Invoice lines     | `_prepare_base_line_for_taxes_computation()` | `prepare_base_line_for_taxes_computation()` | Prepare line data structure     |
| Tax totals summary | `_get_tax_totals_summary()`               | `get_tax_totals_summary()`                  | Aggregate tax amounts by group   |
| Price adaptation  | `_adapt_price_unit_to_another_taxes()`    | `adapt_price_unit_to_another_taxes()`       | Fiscal position tax changes      |

Sources: [addons/account/models/account_tax.py:71-72](), [addons/account/models/account_tax.py:1053-1055](), [addons/account/static/src/helpers/account_tax.js:4-7](), [addons/account/static/src/helpers/account_tax.js:40-43]()

---

## 2. Core Tax Computation Pipeline & Batching

The tax engine computes taxes through a multi-stage pipeline: flattening tax groups, sorting by sequence/ID, batching taxes with compatible properties, propagating base amounts, and evaluating individual tax amounts.

### Computation Flow Architecture

```mermaid
graph TB
    InputData["Input Data:<br/>taxes, price_unit, quantity"]
    Flatten["flatten_taxes_and_sort_them()<br/>addons/account/models/account_tax.py"]
    Batch["batch_for_taxes_computation()<br/>addons/account/models/account_tax.py"]
    InitData["Initialize taxes_data dict"]
    EvalFixed["eval_tax_amount_fixed_amount()"]
    EvalIncl["eval_tax_amount_price_included()"]
    EvalExcl["eval_tax_amount_price_excluded()"]
    Propagate["propagate_extra_taxes_base()<br/>addons/account/models/account_tax.py"]
    ComputeBase["Compute base_amount"]
    Output["Output Summary & Line Details"]

    InputData --> Flatten
    Flatten --> Batch
    Batch --> InitData
    InitData --> EvalFixed
    EvalFixed --> Propagate
    Propagate --> EvalIncl
    EvalIncl --> Propagate
    Propagate --> EvalExcl
    EvalExcl --> Propagate
    Propagate --> ComputeBase
    ComputeBase --> Output
```

**Batching Logic**

Taxes are batched within the function `batch_for_taxes_computation()` to optimize computation by grouping taxes with similar attributes. A new batch is started if any of the following tax attributes differ among taxes:

- `amount_type` (e.g., `percent`, `fixed`, `division`, `group`)
- Whether the tax price is included or excluded from the base price (`price_include`, considering overrides)
- Whether the tax affects the base amount of subsequent taxes (`include_base_amount`)
- Tax base dependency flag (`is_base_affected`)

This clustering ensures grouped taxes share the same calculation context, improving performance and maintaining correctness.

Sources: [addons/account/models/account_tax.py:987-1000](), [addons/account/static/src/helpers/account_tax.js:88-128]()

---

## 3. Tax Models, Groups & Repartition Lines

### 3.1 `account.tax` Model Structure

The `account.tax` model defines tax configurations in Odoo. Key fields include:

| Field               | Type       | Description                                                                                                   |
|---------------------|------------|---------------------------------------------------------------------------------------------------------------|
| `name`              | Char       | Display name of the tax.                                                                                       |
| `amount_type`       | Selection  | Category of tax computation: `group`, `fixed`, `percent`, or `division` (percentage included in price).        |
| `amount`            | Float      | The numeric rate or fixed amount of the tax.                                                                  |
| `type_tax_use`      | Selection  | Context of usage: `sale`, `purchase`, or `none` (non-selectable, used in groups).                              |
| `price_include`     | Boolean    | Whether the tax is included in the price set on products or invoices.                                          |
| `include_base_amount` | Boolean  | If `True`, this tax affects the base of subsequent taxes in the sequence.                                      |
| `is_base_affected`  | Boolean    | If `True`, this tax amount can be affected by previous taxes that include their base amounts.                   |
| `children_tax_ids`  | Many2many  | Sub-taxes if this tax is a group type.                                                                        |
| `sequence`          | Integer    | Determines the order in which taxes are applied.                                                              |

These fields allow precise control of tax calculation sequencing and grouping.

### 3.2 Tax Groups

Tax groups (`account.tax.group`) categorize taxes into logical groups (e.g., VAT brackets). This allows display and reporting aggregation. They hold metadata like country applicability and printing labels.

### 3.3 Repartition Lines

Each tax has assigned repartition lines (`account.tax.repartition.line`) to define how the computed tax amount is split across accounting ledgers and tax report tags. These are especially important for tax closing entries and reports.

Sources: [addons/account/models/account_tax.py:56-141](), [addons/account/views/account_tax_views.xml:36-58]()

---

## 4. VAT Validation & Localization Support

Odoo provides comprehensive VAT validation integrated into partner management functionalities to ensure input tax identifiers are valid before processing.

### 4.1 VAT Validation Flow

```mermaid
graph TB
    InputVAT["Partner VAT Input<br/>addons/base_vat/models/res_partner.py"]
    SplitVAT["_split_vat(vat)<br/>Extract prefix and number"]
    CheckEU["Check EU Special Code / Prefix"]
    FormatVAT["_format_vat_number()"]
    CheckVIES["_check_vat_number()<br/>Run stdnum / VIES validation"]
    RaiseErr["Raise ValidationError on failure"]
    ValidVAT["Return validated VAT string"]

    InputVAT --> SplitVAT
    SplitVAT --> CheckEU
    CheckEU --> FormatVAT
    FormatVAT --> CheckVIES
    CheckVIES -->|Invalid| RaiseErr
    CheckVIES -->|Valid| ValidVAT
```

This mechanism includes:

- Parsing input VAT identifiers for prefix and number parts.
- Applying country-specific or European Union-wide validation rules, including checksums and format conformity.
- Accessing the VIES service for EU VAT number verification.
- Raising clear validation errors for user correction.

### 4.2 Localization

Country-specific tax and fiscal localization modules (`l10n_*`) extend the core tax definitions with local rules, multiple tax rates, and reporting formats. These leverage the VAT validation and fiscal position frameworks to produce compliant documents.

Sources: [addons/account/models/partner.py:14-88](), [addons/base_vat/models/res_partner.py:106-164]()

---

## 5. Fiscal Positions & Tax Mapping

Fiscal positions (`account.fiscal.position`) allow dynamic adaptation of taxes and accounts based on partner or transaction rules. This facilitates multi-country and multi-tax setups by mapping domestic taxes to destination or foreign taxes according to business logic.

```mermaid
graph LR
    SourceTaxes["Line Taxes (Source)"]
    FiscalPosition["account.fiscal.position"]
    MappingTable["account.fiscal.position.tax"]
    DestTaxes["Mapped Destination Taxes"]

    SourceTaxes --> FiscalPosition
    FiscalPosition --> MappingTable
    MappingTable --> DestTaxes
```

- The fiscal position links original domestic taxes (`original_tax_ids`) to their replacements (`replacing_tax_ids`).
- When a fiscal position is applied, the system rewrites the tax list on invoice or sale order lines accordingly.
- This mapping transparently handles exemptions, foreign taxes, or special fiscal treatments.

Sources: [addons/account/models/account_tax.py:86-122](), [addons/account/models/partner.py:33-134]()

---

## 6. Rounding Methods & Cash Rounding

Odoo supports configurable rounding policies for tax calculations:

- **Round per Tax (default)**: Each tax amount is individually rounded before totaling.
- **Round per Line**: Rounding occurs at the invoice or sale order line level to minimize cumulative rounding errors for tax-included prices.

The company’s rounding preference is stored on the `res.company` model and propagated through configuration settings:

| Configuration Field               | Description                                      |
|---------------------------------|------------------------------------------------|
| `tax_calculation_rounding_method` | Determines the rounding policy for taxes.      |

Cash rounding support for handling discrepancies on receipts is also integrated, with UI components for selecting rounding methods and displaying rounding amounts in totals.

Sources: [addons/account/models/company.py:130-136](), [addons/account/views/res_config_settings_views.xml:56-87]()

---

## 7. Formula-Based Taxes (Advanced Computations)

Though not extensively documented in this excerpt, the tax engine supports composing taxes as groups with sub-taxes and complex dependencies. The propagation and batching mechanisms allow formula-based calculations, where some taxes may include or exclude others from their bases and adjust amounts accordingly.

This is implemented by the batch propagation function `propagate_extra_taxes_base()` which appropriately adapts the taxable bases in dependency order to ensure consistency with tax laws.

Sources: [addons/account/models/account_tax.py:1320-1380](), [addons/account/static/src/helpers/account_tax.js:134-181]()

---

## 8. Testing Infrastructure

Odoo’s tax engine is verified by comprehensive unit and integration tests across accounting modules.

- Tests ensure correctness of tax computations across configurations including downpayments, price inclusions, and tax grouping.
- Audit trail tests confirm tracking of tax changes and proper logging.
- POS integration tests verify synchronization of tax calculations on frontend and backend.

For example, test classes like `TestAccountTax` perform creation of invoices with various tax scenarios, then assert correct tax amounts and audit logs.

Sources: [addons/account/tests/test_account_tax.py:10-156](), [addons/account/tests/test_audit_trail.py:12-177]()

---

# Summary

The tax computation system in Odoo integrates a well-designed tax engine and data model that supports complex tax calculation needs, including multiple tax types, localization, and dynamic tax mappings. Synchronization between Python and JavaScript ensures consistency across interfaces, while supporting financial accuracy with rounding policies and audit trails.

Fiscal positions map taxes dynamically for multi-country settings, and VAT validation via VIES and country algorithms ensures legality. The system is extensible and verified by thorough automated tests.

---

Sources:

- addons/account/models/account_tax.py:18-141, 900-1020, 1300-1380, 1050-1070, 80-120
- addons/account/models/partner.py:14-134
- addons/account/models/company.py:130-140
- addons/account/views/account_tax_views.xml:30-58
- addons/account/static/src/helpers/account_tax.js:4-190
- addons/base_vat/models/res_partner.py:106-164
- addons/account/tests/test_account_tax.py:10-156
- addons/account/tests/test_audit_trail.py:12-177
- addons/account/views/res_config_settings_views.xml:56-87

---

