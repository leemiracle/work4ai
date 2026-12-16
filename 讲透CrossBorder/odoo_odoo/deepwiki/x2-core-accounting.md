<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Core Accounting · fetched 2026-11-17 -->

# Core Accounting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/account/__init__.py](addons/account/__init__.py)
- [addons/account/__manifest__.py](addons/account/__manifest__.py)
- [addons/account/data/ir_config_parameter_data.xml](addons/account/data/ir_config_parameter_data.xml)
- [addons/account/demo/account_demo.py](addons/account/demo/account_demo.py)
- [addons/account/migrations/1.5/pre-migrate.py](addons/account/migrations/1.5/pre-migrate.py)
- [addons/account/models/account_account.py](addons/account/models/account_account.py)
- [addons/account/models/account_analytic_line.py](addons/account/models/account_analytic_line.py)
- [addons/account/models/account_bank_statement.py](addons/account/models/account_bank_statement.py)
- [addons/account/models/account_bank_statement_line.py](addons/account/models/account_bank_statement_line.py)
- [addons/account/models/account_cash_rounding.py](addons/account/models/account_cash_rounding.py)
- [addons/account/models/account_document_import_mixin.py](addons/account/models/account_document_import_mixin.py)
- [addons/account/models/account_full_reconcile.py](addons/account/models/account_full_reconcile.py)
- [addons/account/models/account_journal.py](addons/account/models/account_journal.py)
- [addons/account/models/account_journal_dashboard.py](addons/account/models/account_journal_dashboard.py)
- [addons/account/models/account_move.py](addons/account/models/account_move.py)
- [addons/account/models/account_move_line.py](addons/account/models/account_move_line.py)
- [addons/account/models/account_partial_reconcile.py](addons/account/models/account_partial_reconcile.py)
- [addons/account/models/account_payment.py](addons/account/models/account_payment.py)
- [addons/account/models/account_reconcile_model.py](addons/account/models/account_reconcile_model.py)
- [addons/account/models/company.py](addons/account/models/company.py)
- [addons/account/models/onboarding_onboarding_step.py](addons/account/models/onboarding_onboarding_step.py)
- [addons/account/models/partner.py](addons/account/models/partner.py)
- [addons/account/models/res_config_settings.py](addons/account/models/res_config_settings.py)
- [addons/account/models/sequence_mixin.py](addons/account/models/sequence_mixin.py)
- [addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpi_card.js](addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpi_card.js)
- [addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpi_card.xml](addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpi_card.xml)
- [addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.dark.scss](addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.dark.scss)
- [addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.js](addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.js)
- [addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.scss](addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.scss)
- [addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.xml](addons/account/static/src/components/account_dashboard_kpis/account_dashboard_kpis.xml)
- [addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.js](addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.js)
- [addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.xml](addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.xml)
- [addons/account/static/src/components/account_payment_field/account_payment.xml](addons/account/static/src/components/account_payment_field/account_payment.xml)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.js](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.js)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.scss](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.scss)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.xml](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.xml)
- [addons/account/static/src/components/many2x_tax_tags/many2x_tax_tags.js](addons/account/static/src/components/many2x_tax_tags/many2x_tax_tags.js)
- [addons/account/static/src/components/manyone_banks/many2one_banks.js](addons/account/static/src/components/manyone_banks/many2one_banks.js)
- [addons/account/static/src/components/manyone_banks/many2one_banks.xml](addons/account/static/src/components/manyone_banks/many2one_banks.xml)
- [addons/account/static/src/components/tax_totals/tax_totals.js](addons/account/static/src/components/tax_totals/tax_totals.js)
- [addons/account/static/src/components/tax_totals/tax_totals.xml](addons/account/static/src/components/tax_totals/tax_totals.xml)
- [addons/account/static/src/css/account_payment.scss](addons/account/static/src/css/account_payment.scss)
- [addons/account/static/src/scss/account.scss](addons/account/static/src/scss/account.scss)
- [addons/account/static/src/scss/account_journal_dashboard.scss](addons/account/static/src/scss/account_journal_dashboard.scss)
- [addons/account/static/src/scss/account_type_selection.scss](addons/account/static/src/scss/account_type_selection.scss)
- [addons/account/static/src/views/account_dashboard_kanban/account_dashboard_kanban_renderer.js](addons/account/static/src/views/account_dashboard_kanban/account_dashboard_kanban_renderer.js)
- [addons/account/static/src/views/account_dashboard_kanban/account_dashboard_kanban_renderer.xml](addons/account/static/src/views/account_dashboard_kanban/account_dashboard_kanban_renderer.xml)
- [addons/account/static/src/views/account_journal_dashboard_graph/account_journal_dashboard_graph_field.js](addons/account/static/src/views/account_journal_dashboard_graph/account_journal_dashboard_graph_field.js)
- [addons/account/static/src/views/list_no_create/list_no_create.js](addons/account/static/src/views/list_no_create/list_no_create.js)
- [addons/account/static/tests/account_dashboard_kpis.test.js](addons/account/static/tests/account_dashboard_kpis.test.js)
- [addons/account/tests/common.py](addons/account/tests/common.py)
- [addons/account/tests/test_account_account.py](addons/account/tests/test_account_account.py)
- [addons/account/tests/test_account_bank_statement.py](addons/account/tests/test_account_bank_statement.py)
- [addons/account/tests/test_account_incoming_supplier_invoice.py](addons/account/tests/test_account_incoming_supplier_invoice.py)
- [addons/account/tests/test_account_journal.py](addons/account/tests/test_account_journal.py)
- [addons/account/tests/test_account_journal_dashboard.py](addons/account/tests/test_account_journal_dashboard.py)
- [addons/account/tests/test_account_move_attachment.py](addons/account/tests/test_account_move_attachment.py)
- [addons/account/tests/test_account_move_date_algorithm.py](addons/account/tests/test_account_move_date_algorithm.py)
- [addons/account/tests/test_account_move_entry.py](addons/account/tests/test_account_move_entry.py)
- [addons/account/tests/test_account_move_in_invoice.py](addons/account/tests/test_account_move_in_invoice.py)
- [addons/account/tests/test_account_move_in_refund.py](addons/account/tests/test_account_move_in_refund.py)
- [addons/account/tests/test_account_move_out_invoice.py](addons/account/tests/test_account_move_out_invoice.py)
- [addons/account/tests/test_account_move_out_refund.py](addons/account/tests/test_account_move_out_refund.py)
- [addons/account/tests/test_account_move_payments_widget.py](addons/account/tests/test_account_move_payments_widget.py)
- [addons/account/tests/test_account_move_reconcile.py](addons/account/tests/test_account_move_reconcile.py)
- [addons/account/tests/test_account_payment.py](addons/account/tests/test_account_payment.py)
- [addons/account/tests/test_account_payment_register.py](addons/account/tests/test_account_payment_register.py)
- [addons/account/tests/test_account_to_check.py](addons/account/tests/test_account_to_check.py)
- [addons/account/tests/test_early_payment_discount.py](addons/account/tests/test_early_payment_discount.py)
- [addons/account/tests/test_fiscal_position.py](addons/account/tests/test_fiscal_position.py)
- [addons/account/tests/test_product.py](addons/account/tests/test_product.py)
- [addons/account/tests/test_sequence_mixin.py](addons/account/tests/test_sequence_mixin.py)
- [addons/account/tests/test_transfer_wizard.py](addons/account/tests/test_transfer_wizard.py)
- [addons/account/views/account_account_views.xml](addons/account/views/account_account_views.xml)
- [addons/account/views/account_analytic_line_views.xml](addons/account/views/account_analytic_line_views.xml)
- [addons/account/views/account_bank_statement_views.xml](addons/account/views/account_bank_statement_views.xml)
- [addons/account/views/account_cash_rounding_view.xml](addons/account/views/account_cash_rounding_view.xml)
- [addons/account/views/account_journal_dashboard_view.xml](addons/account/views/account_journal_dashboard_view.xml)
- [addons/account/views/account_journal_views.xml](addons/account/views/account_journal_views.xml)
- [addons/account/views/account_move_views.xml](addons/account/views/account_move_views.xml)
- [addons/account/views/account_payment_view.xml](addons/account/views/account_payment_view.xml)
- [addons/account/views/account_reconcile_model_views.xml](addons/account/views/account_reconcile_model_views.xml)
- [addons/account/views/account_tax_views.xml](addons/account/views/account_tax_views.xml)
- [addons/account/views/partner_view.xml](addons/account/views/partner_view.xml)
- [addons/account/views/res_config_settings_views.xml](addons/account/views/res_config_settings_views.xml)
- [addons/account/wizard/account_automatic_entry_wizard.py](addons/account/wizard/account_automatic_entry_wizard.py)
- [addons/account/wizard/account_merge_wizard.py](addons/account/wizard/account_merge_wizard.py)
- [addons/account/wizard/account_payment_register.py](addons/account/wizard/account_payment_register.py)
- [addons/account/wizard/account_payment_register_views.xml](addons/account/wizard/account_payment_register_views.xml)
- [addons/account/wizard/setup_wizards_view.xml](addons/account/wizard/setup_wizards_view.xml)
- [addons/account_debit_note/models/account_move.py](addons/account_debit_note/models/account_move.py)
- [addons/account_debit_note/views/account_move_view.xml](addons/account_debit_note/views/account_move_view.xml)
- [addons/account_edi_ubl_cii/tests/test_files/bis3_bill_group_by_tax.xml](addons/account_edi_ubl_cii/tests/test_files/bis3_bill_group_by_tax.xml)
- [addons/gamification/__manifest__.py](addons/gamification/__manifest__.py)
- [addons/gamification/views/gamification_badge_user_views.xml](addons/gamification/views/gamification_badge_user_views.xml)
- [addons/hr_expense/models/account_tax.py](addons/hr_expense/models/account_tax.py)
- [addons/hr_expense/static/src/components/attachment_view.js](addons/hr_expense/static/src/components/attachment_view.js)
- [addons/hr_timesheet/views/project_update_views.xml](addons/hr_timesheet/views/project_update_views.xml)
- [addons/l10n_ar/data/template/account.tax-ar_ex.csv](addons/l10n_ar/data/template/account.tax-ar_ex.csv)
- [addons/l10n_ar/models/account_move.py](addons/l10n_ar/models/account_move.py)
- [addons/l10n_ar/models/res_company.py](addons/l10n_ar/models/res_company.py)
- [addons/l10n_ar/models/res_partner.py](addons/l10n_ar/models/res_partner.py)
- [addons/l10n_ar/tests/__init__.py](addons/l10n_ar/tests/__init__.py)
- [addons/l10n_ar/tests/test_manual.py](addons/l10n_ar/tests/test_manual.py)
- [addons/l10n_ar/tests/test_res_partner.py](addons/l10n_ar/tests/test_res_partner.py)
- [addons/l10n_be/data/template/account.tax-be.csv](addons/l10n_be/data/template/account.tax-be.csv)
- [addons/l10n_be/models/res_company.py](addons/l10n_be/models/res_company.py)
- [addons/l10n_br/data/l10n_latam.document.type.csv](addons/l10n_br/data/l10n_latam.document.type.csv)
- [addons/l10n_br/models/account_move.py](addons/l10n_br/models/account_move.py)
- [addons/l10n_br/models/res_company.py](addons/l10n_br/models/res_company.py)
- [addons/l10n_br/models/res_partner.py](addons/l10n_br/models/res_partner.py)
- [addons/l10n_br/views/portal_address_templates.xml](addons/l10n_br/views/portal_address_templates.xml)
- [addons/l10n_cl/models/account_move.py](addons/l10n_cl/models/account_move.py)
- [addons/l10n_cl/views/account_move_view.xml](addons/l10n_cl/views/account_move_view.xml)
- [addons/l10n_co/models/__init__.py](addons/l10n_co/models/__init__.py)
- [addons/l10n_ec/models/account_move.py](addons/l10n_ec/models/account_move.py)
- [addons/l10n_ec/models/res_company.py](addons/l10n_ec/models/res_company.py)
- [addons/l10n_ec/models/res_partner.py](addons/l10n_ec/models/res_partner.py)
- [addons/l10n_fr_account/data/template/account.tax-fr.csv](addons/l10n_fr_account/data/template/account.tax-fr.csv)
- [addons/l10n_latam_invoice_document/models/account_move.py](addons/l10n_latam_invoice_document/models/account_move.py)
- [addons/l10n_lu/data/template/account.tax-lu.csv](addons/l10n_lu/data/template/account.tax-lu.csv)
- [addons/l10n_nl/data/template/account.tax-nl.csv](addons/l10n_nl/data/template/account.tax-nl.csv)
- [addons/l10n_uy/models/account_move.py](addons/l10n_uy/models/account_move.py)
- [addons/mail/models/mail_thread_main_attachment.py](addons/mail/models/mail_thread_main_attachment.py)
- [addons/mail/static/src/core/common/attachment_view.js](addons/mail/static/src/core/common/attachment_view.js)
- [addons/mail/static/src/core/common/attachment_view.xml](addons/mail/static/src/core/common/attachment_view.xml)
- [addons/mail/static/src/core/common/link_preview.js](addons/mail/static/src/core/common/link_preview.js)
- [addons/mail/static/src/core/common/link_preview.scss](addons/mail/static/src/core/common/link_preview.scss)
- [addons/mail/static/src/core/common/link_preview.xml](addons/mail/static/src/core/common/link_preview.xml)
- [addons/mail/static/src/core/web/activity_menu.js](addons/mail/static/src/core/web/activity_menu.js)
- [addons/mail/static/src/discuss/voice_message/common/voice_player.js](addons/mail/static/src/discuss/voice_message/common/voice_player.js)
- [addons/mass_mailing_sale/models/mailing_mailing.py](addons/mass_mailing_sale/models/mailing_mailing.py)
- [addons/point_of_sale/models/account_payment.py](addons/point_of_sale/models/account_payment.py)
- [addons/point_of_sale/models/account_tax.py](addons/point_of_sale/models/account_tax.py)
- [addons/pos_bancontact_pay/tests/common.py](addons/pos_bancontact_pay/tests/common.py)
- [addons/project/models/ir_ui_menu.py](addons/project/models/ir_ui_menu.py)
- [addons/project/models/project_update.py](addons/project/models/project_update.py)
- [addons/project/static/src/actions/client_actions.js](addons/project/static/src/actions/client_actions.js)
- [addons/project/static/src/components/project_convert_project_to_template_cog_menu/project_convert_project_to_template_cog_menu.xml](addons/project/static/src/components/project_convert_project_to_template_cog_menu/project_convert_project_to_template_cog_menu.xml)
- [addons/project/static/src/views/project_update_kanban/project_update_kanban.scss](addons/project/static/src/views/project_update_kanban/project_update_kanban.scss)
- [addons/project/tests/test_project_update_access_rights.py](addons/project/tests/test_project_update_access_rights.py)
- [addons/project/views/project_menus.xml](addons/project/views/project_menus.xml)
- [addons/project/views/project_update_templates.xml](addons/project/views/project_update_templates.xml)
- [addons/project/views/project_update_views.xml](addons/project/views/project_update_views.xml)
- [addons/project/views/res_config_settings_views.xml](addons/project/views/res_config_settings_views.xml)
- [addons/purchase/models/account_tax.py](addons/purchase/models/account_tax.py)
- [addons/purchase/models/purchase_order.py](addons/purchase/models/purchase_order.py)
- [addons/purchase/models/purchase_order_line.py](addons/purchase/models/purchase_order_line.py)
- [addons/purchase/tests/test_purchase.py](addons/purchase/tests/test_purchase.py)
- [addons/purchase/views/purchase_views.xml](addons/purchase/views/purchase_views.xml)
- [addons/purchase_requisition/views/purchase_views.xml](addons/purchase_requisition/views/purchase_views.xml)
- [addons/purchase_stock/wizard/product_replenish.py](addons/purchase_stock/wizard/product_replenish.py)
- [addons/sale/models/sale_order.py](addons/sale/models/sale_order.py)
- [addons/sale/models/sale_order_line.py](addons/sale/models/sale_order_line.py)
- [addons/sale/models/utm_campaign.py](addons/sale/models/utm_campaign.py)
- [addons/sale/report/sale_report_views.xml](addons/sale/report/sale_report_views.xml)
- [addons/sale/tests/test_sale_order.py](addons/sale/tests/test_sale_order.py)
- [addons/sale/views/sale_order_views.xml](addons/sale/views/sale_order_views.xml)
- [addons/sale_crm/models/crm_lead.py](addons/sale_crm/models/crm_lead.py)
- [addons/sale_management/tests/test_sale_ui.py](addons/sale_management/tests/test_sale_ui.py)
- [addons/test_event_full/tests/test_performance.py](addons/test_event_full/tests/test_performance.py)
- [addons/test_import_export/tests/test_load.py](addons/test_import_export/tests/test_load.py)
- [addons/test_mail_sms/tests/test_phone_format.py](addons/test_mail_sms/tests/test_phone_format.py)
- [addons/website_event_sale/tests/test_frontend_buy_tickets.py](addons/website_event_sale/tests/test_frontend_buy_tickets.py)
- [addons/website_sale/tests/test_sale_process.py](addons/website_sale/tests/test_sale_process.py)
- [addons/website_sale/views/sale_order_views.xml](addons/website_sale/views/sale_order_views.xml)
- [addons/website_sale_loyalty/tests/test_apply_pending_coupon.py](addons/website_sale_loyalty/tests/test_apply_pending_coupon.py)
- [addons/website_sale_loyalty/tests/test_concurrent_promo_code.py](addons/website_sale_loyalty/tests/test_concurrent_promo_code.py)
- [addons/website_sale_loyalty/tests/test_shop_sale_coupon.py](addons/website_sale_loyalty/tests/test_shop_sale_coupon.py)
- [odoo/addons/base/models/res_company.py](odoo/addons/base/models/res_company.py)
- [odoo/addons/base/models/res_partner_bank.py](odoo/addons/base/models/res_partner_bank.py)
- [odoo/addons/base/tests/test_res_company.py](odoo/addons/base/tests/test_res_company.py)
- [odoo/addons/base/tests/test_res_partner_bank.py](odoo/addons/base/tests/test_res_partner_bank.py)

</details>





## Purpose and Scope

This document covers the core accounting functionality in Odoo, focusing on the journal entry and invoice management system represented primarily by the `account.move` and `account.move.line` models. It encompasses the full lifecycle of journal entries, reconciliation processes, fiscal positions, lock dates, audit trail mechanisms, payment handling, chart of accounts, partners and companies management, and the multi-company architecture intrinsic to accounting operations.

Specifically, it addresses:

- Creation and state transitions of journal entries.
- Invoice modeling and types.
- Line-level journal items and their reconciliation.
- Tax mapping and fiscal positions.
- Lock dates enforcing period integrity.
- Audit trail via cryptographic hashing.
- Chart of accounts and fiscal localizations.
- Payment registration and processing.
- Multi-company data segregation and support.

**Sources:** [addons/account/models/account_move.py:1-206](), [addons/account/models/account_move_line.py:1-174](), [addons/account/models/partner.py:1-132](), [addons/account/models/account_account.py:1-124](), [addons/account/models/account_journal.py:1-148](), [addons/account/models/company.py:70-139]()

---

## Core Models Overview

Odoo's accounting system is structured around critical models that abstract the ledger's business entities and behaviors.

| Model                    | Purpose/Description                                                  | Key Features / Responsibilities                                    |
|--------------------------|--------------------------------------------------------------------|-------------------------------------------------------------------|
| `account.move`           | Represents a journal entry or invoice document header.             | Manages entry lifecycle (draft, posted, cancelled), linked lines, partner references, and total amounts. [addons/account/models/account_move.py:73-186]() |
| `account.move.line`      | The lowest-level journal item detailing individual debit/credit lines under an `account.move`. | Contains account, debit/credit amounts, currency info, reconciliation state. Handles reconciliation and tax calculations. [addons/account/models/account_move_line.py:19-174]() |
| `account.account`        | Defines ledger accounts with types (asset, liability, expense, etc) and reconciliation settings. | Tracks account codes, types, reconcile flag, company associations. [addons/account/models/account_account.py:19-124]() |
| `account.journal`        | Categorizes entries into different business streams (e.g., sales, purchases, bank transactions). | Manages sequence prefixes, types, default accounts, and configurations including hash security. [addons/account/models/account_journal.py:42-148]() |
| `account.fiscal.position`| Maps taxes and accounts for transaction localization and partner-specific rules. | Enables tax and account mapping per geographical or legal criteria. [addons/account/models/partner.py:26-132]() |
| `res.company`            | Represents companies to partition accounting data and variations in fiscal setup. | Stores lock dates, chart selections, default accounts, and tax configurations. [addons/account/models/company.py:70-139]() |

**Sources:** [addons/account/models/account_move.py:73-186](), [addons/account/models/account_move_line.py:19-174](), [addons/account/models/account_account.py:19-124](), [addons/account/models/partner.py:26-132](), [addons/account/models/account_journal.py:42-148](), [addons/account/models/company.py:70-139]()

---

## Account Move Model Architecture

Below is a class diagram associating natural language domain concepts with corresponding Odoo code entities for journal entry management.

```mermaid
classDiagram
    class AccountMove {
      <<Model>>
      +name: Char
      +state: Selection [draft, posted, cancel]
      +move_type: Selection [entry, out_invoice, in_invoice, etc.]
      +journal_id: Many2one(account.journal)
      +line_ids: One2many(account.move.line)
      +invoice_date: Date
      +payment_state: Selection [not_paid, in_payment, paid, partial, blocked...]
      +action_post()
      +button_draft()
      +_compute_amount()
    }
    
    class AccountMoveLine {
      <<Model>>
      +move_id: Many2one(account.move)
      +account_id: Many2one(account.account)
      +debit: Monetary
      +credit: Monetary
      +balance: Monetary
      +amount_currency: Monetary
      +reconciled: Boolean
      +full_reconcile_id: Many2one(account.full.reconcile)
      +reconcile()
      +_compute_debit_credit()
      +_compute_balance()
    }
    
    class AccountJournal {
      <<Model>>
      +name: Char
      +code: Char (Sequence Prefix)
      +type: Selection [sale, purchase, bank, cash, credit, general]
      +default_account_id: Many2one(account.account)
      +sequence: Integer
      +is_self_billing: Boolean
      +restrict_mode_hash_table: Boolean
    }
    
    class AccountAccount {
      <<Model>>
      +code: Char
      +account_type: Selection [asset_receivable, liability_payable, income, expense...]
      +reconcile: Boolean
      +company_ids: Many2many(res.company)
    }
    
    AccountMove "1" --> "*" AccountMoveLine : line_ids
    AccountMove "*" --> "1" AccountJournal : journal_id
    AccountMoveLine "*" --> "1" AccountAccount : account_id
```

**Sources:** [addons/account/models/account_move.py:73-186](), [addons/account/models/account_move_line.py:19-174](), [addons/account/models/account_account.py:19-124](), [addons/account/models/account_journal.py:42-148]()

---

## Journal Entry Lifecycle and State Machine

### Workflow of States

`account.move` instances progress through defined states with transitions managed by user interface actions and business logic:

```mermaid
stateDiagram-v2
    [*] --> draft : Create
    draft --> posted : action_post()
    posted --> draft : button_draft()
    draft --> cancel : button_cancel()
    posted --> cancel : button_cancel()
    cancel --> draft : button_draft()
    
    note right of draft
        "Draft is the initial, editable state. Journal lines and fields can be modified freely.
        No accounting impact is made."
    end note
    
    note right of posted
        "Posted entries are finalized, locked, and date-sequenced.
        They have full accounting effect, and are referenced in reconciliations."
    end note
    
    note right of cancel
        "Cancelled entries are voided but retained for audit purposes."
    end note
```

### Posting Process

Calling `action_post()` on an `account.move` triggers the posting workflow which involves:

1. **Validation Checks**:
   - Ensuring journal items balance (`sum(debit) == sum(credit)`).
   - Checking entry date against company lock dates `fiscalyear_lock_date` and `hard_lock_date` that prevent retroactive modifications. [addons/account/models/company.py:70-102]()

2. **Sequence Number Assignment**:
   - A permanent sequence number is assigned based on the associated journal's sequence settings and regex rules. Sequence overrides at the journal level are supported through properties that control the sequence regex for monthly, yearly, fixed, etc. sequence patterns. [addons/account/models/account_move.py:93-110]()

3. **Tax and Cash Basis Handling**:
   - Triggering of cash basis tax moves where applicable if journal entries relate to cash basis accounting.

4. **Locking**:
   - Entry becomes readonly; further editing requires a state rollback using `button_draft()`.

This strict lifecycle ensures data integrity and regulatory compliance.

**Sources:** [addons/account/models/account_move.py:129-141](), [addons/account/models/company.py:70-102]()

---

## Reconciliation and Matching

### Purpose and Overview

Reconciliation in Odoo matches debit and credit lines of journal items to show settled or outstanding amounts, e.g., matching customer invoices to payments.

---

### Core Reconciliation Entities

- **Partial Reconciliation (`account.partial.reconcile`):** Associates two journal lines (debit & credit) with a partial matched amount.
- **Full Reconciliation:** Created automatically when a set of journal lines fully offset each other resulting in zero residual. It links back to involved `account.move.line` entries.

---

### Reconciliation Mechanism Diagram

```mermaid
flowchart TD
    AML_Debit["account.move.line (Debit)"] -- "reconcile()" --> PartRec["account.partial.reconcile"]
    AML_Credit["account.move.line (Credit)"] -- "reconcile()" --> PartRec
    PartRec --> FullRec["account.full.reconcile"]

    subgraph ReconciliationLogic["Logic (account_move_line.py)"]
        direction TB
        ComputeResidual["_compute_amount_residual()"]
        CheckReconciledStatus["Determines reconciled boolean"]
    end
    
    PartRec -.-> ComputeResidual
    FullRec -.-> CheckReconciledStatus
```

- The reconciliation pipeline updates residual amounts on lines and signals full reconciliation creation when residuals reach zero.
- Reconciliation attributes are exposed in views to display settlement status and reconciliation groups.
- Journal item fields like `matched_debit_ids`, `matched_credit_ids` and `full_reconcile_id` provide reconciliation state and allow for UI buttons triggering reconciliation actions. [addons/account/models/account_move_line.py:20-136](), [addons/account/models/account_move.py:199-204](), [addons/account/views/account_move_views.xml:42-55]()

---

## Multi-Company and Chart of Accounts (CoA)

### Multi-Company Architecture

Odoo supports multiple companies within the same database with separate or shared accounting data.

- Each company is distinguished via the `company_id` field on `account.move`, `account.journal`, and `account.account`.
- Journals and accounts enforce company domain and access checks (`_check_company_auto = True`).

### Chart of Accounts Support

- The `account.chart.template` defines country- or region-specific CoA structure, tax setup, and journal configurations.
- Accounts are linked to companies through a many-to-many relation (`company_ids`) allowing account sharing or individual sets.
- Journals are strictly company-dependent.

### Fiscal Positions

Fiscal positions adapt tax and account mappings for partners based on criteria such as country, VAT presence, or partner-specific rules for local regulatory compliance.

```mermaid
flowchart LR
    Partner["res.partner"] --> FP["account.fiscal.position"]
    FP --> TaxMap["Tax Mapping (tax_ids)"]
    FP --> AccMap["Account Mapping (account_ids)"]
    TaxMap --> Move["account.move"]
```

- Fiscal positions contain account and tax mapping definitions.
- They are assigned on invoices and influence journal item account and tax selection.

**Sources:** [addons/account/models/chart_template.py:73-164](), [addons/account/models/account_account.py:97-99](), [addons/account/models/partner.py:26-53](), [addons/account/models/account_move.py:162-169]()

---

## Lock Dates and Audit Trail

### Lock Dates

Companies define various lock dates on the `res.company` model to enforce period closure:

- **`fiscalyear_lock_date`:** Global lock on all entries up to this date preventing modification.
- **`tax_lock_date`:** Specific lock to prevent changes affecting tax declarations for entries before this date.
- **`sale_lock_date` and `purchase_lock_date`:** Locks specifically for sales and purchase journals.
- **`hard_lock_date`:** A strict, irreversible lock that disallows any further changes or exceptions to entries dated before it.

Lock dates are enforced at the time of posting or modifying entries to preserve financial integrity. [addons/account/models/company.py:70-102]()

---

### Audit Trail and Hashing

Odoo supports cryptographic hashing of posted entries to maintain an immutable audit trail:

- The `restrict_mode_hash_table` boolean on journals activates retroactive hashing.
- Each journal entry hash depends on the previous entry's hash in the sequence, creating a chain that detects tampering.
- The hashing algorithm versions are tracked (with `MAX_HASH_VERSION` = 4).

This feature is critical for compliance with accounting regulations requiring traceability.

**Sources:** [addons/account/models/company.py:70-102](), [addons/account/models/account_move.py:47-56]()

---

## Technical Data Flow: Invoice to Journal Items

Creating an invoice (`account.move` with `move_type` like `out_invoice`) triggers creation of corresponding journal items (`account.move.line`), composed mainly of:

- **Product lines:** Correspond to invoiced products or services.
- **Tax lines:** Represent tax amounts, auto-generated per product line taxation.
- **Payment term lines:** Handle receivable/payable lines based on terms to define payment schedules.

The lines collectively maintain the double-entry balance.

```mermaid
flowchart TD
    Inv["account.move (Invoice)"] --> ProdLines["invoice_line_ids (Product Lines)"]
    ProdLines -- "Calculate Taxes" --> TaxLines["line_ids (Tax Items)"]
    ProdLines -- "Generate Payment Term Lines" --> TermLines["line_ids (Receivable/Payable lines)"]

    subgraph JournalItems["account.move.line groups"]
        TaxLines
        TermLines
        ProdLines
    end
```

This mechanism enforces correct accounting representation of commercial documents.

**Sources:** [addons/account/models/account_move.py:182-187](), [addons/account/models/account_move_line.py:92-104]()

---

## Payments and Payment Registration

Payments are closely tied to journal entries and lines to track actual cash movement:

- Payment registrations create payment records linked to journal items.
- They update reconciliation states and residual amounts accordingly.
- The `account.payment.register` wizard simplifies payment creation and linking to outstanding invoices, supporting grouping and partial payments.

**Sources:** [addons/account/wizard/account_payment_register.py:1-147]()

---

# Summary

The core accounting module in Odoo implements a comprehensive system for journal entry management with:

- Robust modeling of entries and items (`account.move`, `account.move.line`).
- Strong lifecycle enforcement (draft, posted, cancelled).
- Detailed reconciliation workflows at journal line level.
- Flexible fiscal localizations via fiscal positions.
- Company-level lock dates for period integrity.
- Secure audit via cryptographic hashes.
- Flexible multi-company and chart of accounts support.
- Payment integration accelerating cash tracking.

This architecture enables Odoo to adapt to various accounting legal frameworks globally while maintaining data consistency and user-friendliness.

---

# References

- `account.move`: [addons/account/models/account_move.py:1-206]()
- `account.move.line`: [addons/account/models/account_move_line.py:1-174]()
- `account.account`: [addons/account/models/account_account.py:1-124]()
- `account.journal`: [addons/account/models/account_journal.py:1-148]()
- `account.fiscal.position`: [addons/account/models/partner.py:26-132]()
- `res.company` (locks and audit): [addons/account/models/company.py:70-139]()
- Chart template: [addons/account/models/chart_template.py:73-164]()
- Payment register: [addons/account/wizard/account_payment_register.py:1-147]()
- Views: [addons/account/views/account_move_views.xml:1-111]()

---

End of "4.1.1 Core Accounting" wiki page.

---

