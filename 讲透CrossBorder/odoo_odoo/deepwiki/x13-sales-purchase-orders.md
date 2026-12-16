<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Sales & Purchase Orders · fetched 2026-11-17 -->

# Sales & Purchase Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/account/models/account_account.py](addons/account/models/account_account.py)
- [addons/account/models/account_document_import_mixin.py](addons/account/models/account_document_import_mixin.py)
- [addons/account/models/account_full_reconcile.py](addons/account/models/account_full_reconcile.py)
- [addons/account/models/account_move.py](addons/account/models/account_move.py)
- [addons/account/models/account_move_line.py](addons/account/models/account_move_line.py)
- [addons/account/models/account_partial_reconcile.py](addons/account/models/account_partial_reconcile.py)
- [addons/account/models/account_payment_term.py](addons/account/models/account_payment_term.py)
- [addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.js](addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.js)
- [addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.xml](addons/account/static/src/components/account_document_tax_mode_selector/account_document_tax_mode_selector.xml)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.js](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.js)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.scss](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.scss)
- [addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.xml](addons/account/static/src/components/m2o_cell_with_extra_fields/m2o_cell_with_extra_fields.xml)
- [addons/account/static/src/components/many2x_tax_tags/many2x_tax_tags.js](addons/account/static/src/components/many2x_tax_tags/many2x_tax_tags.js)
- [addons/account/static/src/components/section_and_note_fields_backend/section_and_note_fields_backend.js](addons/account/static/src/components/section_and_note_fields_backend/section_and_note_fields_backend.js)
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
- [addons/account/tests/test_payment_term.py](addons/account/tests/test_payment_term.py)
- [addons/account/tests/test_sequence_mixin.py](addons/account/tests/test_sequence_mixin.py)
- [addons/account/tests/test_transfer_wizard.py](addons/account/tests/test_transfer_wizard.py)
- [addons/account/views/account_account_views.xml](addons/account/views/account_account_views.xml)
- [addons/account/views/account_move_views.xml](addons/account/views/account_move_views.xml)
- [addons/account/wizard/account_automatic_entry_wizard.py](addons/account/wizard/account_automatic_entry_wizard.py)
- [addons/account_edi_ubl_cii/tests/test_files/bis3_bill_group_by_tax.xml](addons/account_edi_ubl_cii/tests/test_files/bis3_bill_group_by_tax.xml)
- [addons/analytic/models/analytic_account.py](addons/analytic/models/analytic_account.py)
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
- [addons/event_booth_sale/models/sale_order_line.py](addons/event_booth_sale/models/sale_order_line.py)
- [addons/hr/controllers/hr_org_chart.py](addons/hr/controllers/hr_org_chart.py)
- [addons/hr/static/src/fields/boolean_radio.js](addons/hr/static/src/fields/boolean_radio.js)
- [addons/hr_expense/models/__init__.py](addons/hr_expense/models/__init__.py)
- [addons/hr_expense/models/account_move.py](addons/hr_expense/models/account_move.py)
- [addons/hr_expense/models/hr_employee.py](addons/hr_expense/models/hr_employee.py)
- [addons/hr_expense/models/hr_expense.py](addons/hr_expense/models/hr_expense.py)
- [addons/hr_expense/models/hr_expense_product_job_position_limit.py](addons/hr_expense/models/hr_expense_product_job_position_limit.py)
- [addons/hr_expense/models/ir_attachment.py](addons/hr_expense/models/ir_attachment.py)
- [addons/hr_expense/models/product_product.py](addons/hr_expense/models/product_product.py)
- [addons/hr_expense/security/ir.access.csv](addons/hr_expense/security/ir.access.csv)
- [addons/hr_expense/tests/__init__.py](addons/hr_expense/tests/__init__.py)
- [addons/hr_expense/tests/test_expense_job_position_limits.py](addons/hr_expense/tests/test_expense_job_position_limits.py)
- [addons/hr_expense/tests/test_expenses.py](addons/hr_expense/tests/test_expenses.py)
- [addons/hr_expense/tests/test_expenses_access_rights.py](addons/hr_expense/tests/test_expenses_access_rights.py)
- [addons/hr_expense/tests/test_expenses_states.py](addons/hr_expense/tests/test_expenses_states.py)
- [addons/hr_expense/views/account_move_views.xml](addons/hr_expense/views/account_move_views.xml)
- [addons/hr_expense/views/hr_expense_views.xml](addons/hr_expense/views/hr_expense_views.xml)
- [addons/hr_expense/views/product_product_views.xml](addons/hr_expense/views/product_product_views.xml)
- [addons/hr_fleet/models/hr_employee.py](addons/hr_fleet/models/hr_employee.py)
- [addons/loyalty/models/loyalty_program.py](addons/loyalty/models/loyalty_program.py)
- [addons/loyalty/views/loyalty_card_views.xml](addons/loyalty/views/loyalty_card_views.xml)
- [addons/loyalty/views/loyalty_history_views.xml](addons/loyalty/views/loyalty_history_views.xml)
- [addons/loyalty/views/loyalty_program_views.xml](addons/loyalty/views/loyalty_program_views.xml)
- [addons/mail/models/mail_activity_mixin.py](addons/mail/models/mail_activity_mixin.py)
- [addons/mail/models/mail_alias_mixin_optional.py](addons/mail/models/mail_alias_mixin_optional.py)
- [addons/mail/models/mail_thread_main_attachment.py](addons/mail/models/mail_thread_main_attachment.py)
- [addons/mail/static/src/core/web/activity_menu.js](addons/mail/static/src/core/web/activity_menu.js)
- [addons/mrp/models/stock_orderpoint.py](addons/mrp/models/stock_orderpoint.py)
- [addons/mrp/models/stock_picking.py](addons/mrp/models/stock_picking.py)
- [addons/mrp/models/stock_warehouse.py](addons/mrp/models/stock_warehouse.py)
- [addons/mrp/tests/test_stock.py](addons/mrp/tests/test_stock.py)
- [addons/mrp/tests/test_warehouse_multistep_manufacturing.py](addons/mrp/tests/test_warehouse_multistep_manufacturing.py)
- [addons/phone_validation/models/mail_thread_phone.py](addons/phone_validation/models/mail_thread_phone.py)
- [addons/point_of_sale/models/pos_category.py](addons/point_of_sale/models/pos_category.py)
- [addons/point_of_sale/views/pos_category_view.xml](addons/point_of_sale/views/pos_category_view.xml)
- [addons/point_of_sale/views/product_view.xml](addons/point_of_sale/views/product_view.xml)
- [addons/pos_self_order_qfpay/static/tests/tours/qfpay_self_tour.js](addons/pos_self_order_qfpay/static/tests/tours/qfpay_self_tour.js)
- [addons/product/data/product_demo.xml](addons/product/data/product_demo.xml)
- [addons/product/models/product_combo.py](addons/product/models/product_combo.py)
- [addons/product/models/product_product.py](addons/product/models/product_product.py)
- [addons/product/models/product_template.py](addons/product/models/product_template.py)
- [addons/product/tests/test_barcode.py](addons/product/tests/test_barcode.py)
- [addons/product/tests/test_variants.py](addons/product/tests/test_variants.py)
- [addons/product/views/product_template_views.xml](addons/product/views/product_template_views.xml)
- [addons/product/views/product_views.xml](addons/product/views/product_views.xml)
- [addons/product_expiry/views/product_template_views.xml](addons/product_expiry/views/product_template_views.xml)
- [addons/project/static/src/components/notebook_task_one2many_field/notebook_task_list_renderer.js](addons/project/static/src/components/notebook_task_one2many_field/notebook_task_list_renderer.js)
- [addons/project/static/src/components/notebook_task_one2many_field/notebook_task_list_renderer.xml](addons/project/static/src/components/notebook_task_one2many_field/notebook_task_list_renderer.xml)
- [addons/project/static/src/components/task_list_renderer.js](addons/project/static/src/components/task_list_renderer.js)
- [addons/purchase/models/purchase_order.py](addons/purchase/models/purchase_order.py)
- [addons/purchase/models/purchase_order_line.py](addons/purchase/models/purchase_order_line.py)
- [addons/purchase/tests/test_purchase.py](addons/purchase/tests/test_purchase.py)
- [addons/purchase/views/purchase_views.xml](addons/purchase/views/purchase_views.xml)
- [addons/purchase_requisition/views/purchase_views.xml](addons/purchase_requisition/views/purchase_views.xml)
- [addons/purchase_stock/models/stock.py](addons/purchase_stock/models/stock.py)
- [addons/purchase_stock/tests/test_routes.py](addons/purchase_stock/tests/test_routes.py)
- [addons/purchase_stock/tests/test_stock_orderpoint.py](addons/purchase_stock/tests/test_stock_orderpoint.py)
- [addons/purchase_stock/wizard/product_replenish.py](addons/purchase_stock/wizard/product_replenish.py)
- [addons/sale/models/sale_order.py](addons/sale/models/sale_order.py)
- [addons/sale/models/sale_order_line.py](addons/sale/models/sale_order_line.py)
- [addons/sale/tests/test_sale_order.py](addons/sale/tests/test_sale_order.py)
- [addons/sale/views/sale_order_views.xml](addons/sale/views/sale_order_views.xml)
- [addons/sale_loyalty/models/sale_order.py](addons/sale_loyalty/models/sale_order.py)
- [addons/sale_loyalty/models/sale_order_line.py](addons/sale_loyalty/models/sale_order_line.py)
- [addons/sale_loyalty/tests/common.py](addons/sale_loyalty/tests/common.py)
- [addons/sale_loyalty/tests/test_buy_gift_card.py](addons/sale_loyalty/tests/test_buy_gift_card.py)
- [addons/sale_loyalty/tests/test_loyalty.py](addons/sale_loyalty/tests/test_loyalty.py)
- [addons/sale_loyalty/tests/test_loyalty_history.py](addons/sale_loyalty/tests/test_loyalty_history.py)
- [addons/sale_loyalty/tests/test_pay_with_gift_card.py](addons/sale_loyalty/tests/test_pay_with_gift_card.py)
- [addons/sale_loyalty/tests/test_program_multi_company.py](addons/sale_loyalty/tests/test_program_multi_company.py)
- [addons/sale_loyalty/tests/test_program_numbers.py](addons/sale_loyalty/tests/test_program_numbers.py)
- [addons/sale_loyalty/tests/test_program_rules.py](addons/sale_loyalty/tests/test_program_rules.py)
- [addons/sale_loyalty/tests/test_program_with_code_operations.py](addons/sale_loyalty/tests/test_program_with_code_operations.py)
- [addons/sale_loyalty/tests/test_program_without_code_operations.py](addons/sale_loyalty/tests/test_program_without_code_operations.py)
- [addons/sale_loyalty/tests/test_sale_auto_invoice.py](addons/sale_loyalty/tests/test_sale_auto_invoice.py)
- [addons/sale_loyalty/tests/test_unlink_reward.py](addons/sale_loyalty/tests/test_unlink_reward.py)
- [addons/sale_loyalty_delivery/models/loyalty_program.py](addons/sale_loyalty_delivery/models/loyalty_program.py)
- [addons/sale_loyalty_delivery/models/sale_order.py](addons/sale_loyalty_delivery/models/sale_order.py)
- [addons/sale_loyalty_delivery/tests/test_free_shipping_reward.py](addons/sale_loyalty_delivery/tests/test_free_shipping_reward.py)
- [addons/sale_management/models/__init__.py](addons/sale_management/models/__init__.py)
- [addons/sale_management/models/product_attribute_custom_value.py](addons/sale_management/models/product_attribute_custom_value.py)
- [addons/sale_management/models/sale_order.py](addons/sale_management/models/sale_order.py)
- [addons/sale_management/models/sale_order_line.py](addons/sale_management/models/sale_order_line.py)
- [addons/sale_management/models/sale_order_template.py](addons/sale_management/models/sale_order_template.py)
- [addons/sale_management/models/sale_order_template_line.py](addons/sale_management/models/sale_order_template_line.py)
- [addons/sale_management/static/src/fields/sale_order_line_field/sale_order_line_field.js](addons/sale_management/static/src/fields/sale_order_line_field/sale_order_line_field.js)
- [addons/sale_management/static/src/fields/sale_order_line_field/sale_order_line_field.xml](addons/sale_management/static/src/fields/sale_order_line_field/sale_order_line_field.xml)
- [addons/sale_management/static/src/fields/sale_order_template_line_field/sale_order_template_line_field.js](addons/sale_management/static/src/fields/sale_order_template_line_field/sale_order_template_line_field.js)
- [addons/sale_management/static/src/fields/sale_order_template_line_field/sale_order_template_line_field.xml](addons/sale_management/static/src/fields/sale_order_template_line_field/sale_order_template_line_field.xml)
- [addons/sale_management/static/src/fields/sale_order_template_product_field/sale_order_template_product_field.js](addons/sale_management/static/src/fields/sale_order_template_product_field/sale_order_template_product_field.js)
- [addons/sale_management/static/tests/sale_order_line_field.test.js](addons/sale_management/static/tests/sale_order_line_field.test.js)
- [addons/sale_management/static/tests/sale_order_template_line_field.test.js](addons/sale_management/static/tests/sale_order_template_line_field.test.js)
- [addons/sale_management/tests/test_sale_ui.py](addons/sale_management/tests/test_sale_ui.py)
- [addons/sale_management/views/sale_order_template_views.xml](addons/sale_management/views/sale_order_template_views.xml)
- [addons/sale_management/views/sale_order_views.xml](addons/sale_management/views/sale_order_views.xml)
- [addons/sale_mrp/models/mrp_production.py](addons/sale_mrp/models/mrp_production.py)
- [addons/sale_mrp/tests/test_multistep_manufacturing.py](addons/sale_mrp/tests/test_multistep_manufacturing.py)
- [addons/sale_mrp/tests/test_sale_mrp_lead_time.py](addons/sale_mrp/tests/test_sale_mrp_lead_time.py)
- [addons/sale_mrp/tests/test_sale_mrp_procurement.py](addons/sale_mrp/tests/test_sale_mrp_procurement.py)
- [addons/sale_timesheet/models/project_task.py](addons/sale_timesheet/models/project_task.py)
- [addons/sales_team/models/crm_team.py](addons/sales_team/models/crm_team.py)
- [addons/stock/models/res_partner.py](addons/stock/models/res_partner.py)
- [addons/stock/models/stock_location.py](addons/stock/models/stock_location.py)
- [addons/stock/report/report_stock_rule.py](addons/stock/report/report_stock_rule.py)
- [addons/stock/static/src/views/picking_form/stock_move_one2many.js](addons/stock/static/src/views/picking_form/stock_move_one2many.js)
- [addons/stock/views/product_views.xml](addons/stock/views/product_views.xml)
- [addons/stock/views/stock_lot_views.xml](addons/stock/views/stock_lot_views.xml)
- [addons/stock_dropshipping/models/stock.py](addons/stock_dropshipping/models/stock.py)
- [addons/stock_dropshipping/models/stock_move_line.py](addons/stock_dropshipping/models/stock_move_line.py)
- [addons/test_mail_sms/tests/test_mail_thread_phone.py](addons/test_mail_sms/tests/test_mail_thread_phone.py)
- [addons/web/static/src/core/utils/numbers.js](addons/web/static/src/core/utils/numbers.js)
- [addons/web/static/tests/core/utils/numbers.test.js](addons/web/static/tests/core/utils/numbers.test.js)
- [addons/web/static/tests/views/fields/many2many_field.test.js](addons/web/static/tests/views/fields/many2many_field.test.js)
- [addons/website/models/website_visitor.py](addons/website/models/website_visitor.py)
- [addons/website_sale/views/product_views.xml](addons/website_sale/views/product_views.xml)
- [addons/website_sale/views/sale_order_views.xml](addons/website_sale/views/sale_order_views.xml)
- [addons/website_sale_loyalty/__manifest__.py](addons/website_sale_loyalty/__manifest__.py)
- [addons/website_sale_loyalty/models/sale_order.py](addons/website_sale_loyalty/models/sale_order.py)
- [addons/website_sale_loyalty/tests/test_ewallet.py](addons/website_sale_loyalty/tests/test_ewallet.py)
- [addons/website_sale_loyalty/tests/test_free_product_reward.py](addons/website_sale_loyalty/tests/test_free_product_reward.py)
- [addons/website_sale_loyalty/tests/test_sale_coupon_multiwebsite.py](addons/website_sale_loyalty/tests/test_sale_coupon_multiwebsite.py)
- [addons/website_sale_loyalty/tests/test_shop_loyalty_payment.py](addons/website_sale_loyalty/tests/test_shop_loyalty_payment.py)
- [addons/website_sale_loyalty/tests/test_shop_multi_reward.py](addons/website_sale_loyalty/tests/test_shop_multi_reward.py)
- [addons/website_sale_loyalty/tests/test_website_sale_auto_invoice.py](addons/website_sale_loyalty/tests/test_website_sale_auto_invoice.py)
- [addons/website_sale_loyalty/tests/test_website_sale_loyalty_delivery.py](addons/website_sale_loyalty/tests/test_website_sale_loyalty_delivery.py)
- [doc/cla/corporate/akretion.md](doc/cla/corporate/akretion.md)
- [odoo/addons/base/data/res_users_demo.xml](odoo/addons/base/data/res_users_demo.xml)
- [odoo/addons/base/models/ir_qweb_fields.py](odoo/addons/base/models/ir_qweb_fields.py)
- [odoo/addons/base/tests/common.py](odoo/addons/base/tests/common.py)
- [odoo/addons/base/tests/test_ir_qweb_fields.py](odoo/addons/base/tests/test_ir_qweb_fields.py)

</details>



This page documents the technical implementation of the `sale.order` and `purchase.order` models, their lifecycles, and the deep integration between procurement and sales workflows. It covers order management, invoicing, product and pricelist handling, loyalty programs, CRM lead integration, and the sale-purchase link.

---

## 1. Sales Order (SO) Architecture

The Sales Order subsystem is primarily managed by the `sale.order` and `sale.order.line` models. These models inherit multiple mixins such as `portal.mixin`, `product.catalog.mixin`, `mail.thread`, `mail.activity.mixin`, and `utm.mixin`, enabling portal access, catalog browsing, mail threading, activity tracking, and marketing attribution support respectively. The `sale.order` model represents customer quotations and confirmed sales orders, while the `sale.order.line` records detail individual product lines within the order [addons/sale/models/sale_order.py:34-76](), [addons/sale/models/sale_order_line.py:12-174]().

### 1.1. Sales Order Lifecycle

The sales order states are managed by the `state` field with the following lifecycle:

| State   | Label            | Description                          |
|---------|------------------|------------------------------------|
| `draft` | Quotation        | Initial creation, editable draft.  |
| `sent`  | Quotation Sent   | Quotation sent to customer.        |
| `sale`  | Sales Order      | Confirmed order, legally binding.  |
| `cancel`| Cancelled        | Order cancelled or voided.         |

The state machine is defined by the `SALE_ORDER_STATE` selection on `sale.order` [addons/sale/models/sale_order.py:26-31](). Locking of orders is supported via the `locked` field which prevents modifications after confirmation [addons/sale/models/sale_order.py:95-97]().

### 1.2. Order Confirmation and Processing

Confirming a sales order is triggered via the `action_confirm()` method. Upon confirmation, the system:

- Validates mandatory fields and enforces constraints, e.g., a confirmed order requires a set `date_order` [addons/sale/models/sale_order.py:51-54]().
- Locks the order to prevent further unintended edits.
- Processes loyalty programs by updating loyalty point usages and rewards if the `sale_loyalty` module is installed [addons/sale_loyalty/models/sale_order.py:140-170]().
- Transitions the `state` to `'sale'` to mark the order as confirmed [addons/sale/models/sale_order.py:86-89]().

Confirmed sales orders maintain a `date_order` timestamp indicating confirmation time and may require online signature verification (`require_signature`).

### 1.3. Sales Order Lines and Product Configuration

Each sales order contains multiple `sale.order.line` records representing the products ordered:

- Fields like `product_id`, `product_uom_qty`, `price_unit`, and `state` store detailed product ordering info.
- Constraints ensure that accountable lines have necessary fields (e.g., a product and UoM) and disallow unwanted data on non-accountable lines such as section headers [addons/sale/models/sale_order_line.py:24-35]().
- Support for configurable product attributes exists via `product_template_attribute_value_ids` and custom attributes (`product_custom_attribute_value_ids`) for variant selection [addons/sale/models/sale_order_line.py:121-133]().
- Lines can represent special constructs like downpayments using `is_downpayment`.
- Computations and domains ensure products respect company and pricelist configuration.

#### Sales Order and Lines Class Diagram

```mermaid
classDiagram
    class sale_order {
        +Char name
        +Selection state
        +Many2one partner_id
        +One2many order_line
        +action_confirm()
        +_compute_amount_all()
    }
    class sale_order_line {
        +Many2one order_id
        +Many2one product_id
        +Float product_uom_qty
        +Float price_unit
        +Selection display_type
        +Boolean is_downpayment
    }
    sale_order "1" --> "n" sale_order_line : contains
```

Sources: `addons/sale/models/sale_order.py:34-76`, `addons/sale/models/sale_order_line.py:12-174`, `addons/sale_loyalty/models/sale_order.py:1-170`

---

## 2. Purchase Order (PO) Architecture

Purchase orders are handled by `purchase.order` and `purchase.order.line`, with similar architecture to sales and inheriting from mixins for portal access, mailing, and product catalog integration [addons/purchase/models/purchase_order.py:21-138]().

### 2.1. Purchase Order Lifecycle and States

Purchase orders have a state machine with the following states:

| State       | Label         | Description                       |
|-------------|---------------|---------------------------------|
| `draft`     | RFQ           | Draft Request for Quotation     |
| `sent`      | RFQ Sent      | RFQ sent to vendor              |
| `to approve`| To Approve    | Requires approval               |
| `purchase`  | Purchase Order| Confirmed purchase              |
| `cancel`    | Cancelled     | Cancelled PO                   |

Purchase orders track invoicing status through `invoice_status` based on billed quantities versus ordered quantities [addons/purchase/models/purchase_order.py:46-69]().

### 2.2. Date Planned Computation

Each purchase order sets a planned receipt date, computed as the earliest planned date among its order lines (`date_planned`). Line dates can be set or modified and aggregate back to the order header [addons/purchase/models/purchase_order_line.py:30-33]().

### 2.3. Purchase Order Lines

Purchase order lines link products to purchase orders:

- Fields include `product_id`, `product_qty`, `product_uom_id`, `price_unit`, `discount`, and `tax_ids`.
- Quantity and invoicing tracking fields include `qty_received`, `qty_invoiced`, and `qty_to_invoice` to manage incoming goods and billing progress [addons/purchase/models/purchase_order_line.py:13-117]().
- Invoice lines can be linked to purchase order lines for bill reconciliation.

#### Purchase Order and Lines Class Diagram

```mermaid
classDiagram
    class purchase_order {
        +Char name
        +Selection state
        +Many2one partner_id
        +One2many order_line
        +button_confirm()
        +_amount_all()
    }
    class purchase_order_line {
        +Many2one order_id
        +Many2one product_id
        +Float product_qty
        +Float price_unit
        +DateTime date_planned
        +Many2many tax_ids
    }
    purchase_order "1" --> "n" purchase_order_line : contains
```

Sources: `addons/purchase/models/purchase_order.py:21-138`, `addons/purchase/models/purchase_order_line.py:13-117`

---

## 3. Products, Pricelists, and Tax Computations

Sales and purchase orders depend on a consistent product and pricelist framework.

### 3.1. Product Models

- `product.product` represents specific product variants, while `product.template` is the abstract template; both are linked with extensive attributes and pricing metadata [addons/product/models/product_product.py:15-137](), [addons/product/models/product_template.py:19-159]().
- Product pricelists enable orderly pricing rules and discounts, dynamically computed during order line price calculations.

### 3.2. Tax Computations

- Both sales and purchase orders prepare tax base lines using `_prepare_base_line_for_taxes_computation()`.
- The `account.tax` model applies tax computations, handles fiscal positions, and rounding details.
- The tax computation results influence invoice and order totals for external reporting and regulatory compliance.

Sources: `addons/sale/models/sale_order.py:34-76`, `addons/purchase/models/purchase_order.py:28-44`

---

## 4. Loyalty Programs Integration in Sales Orders

When the `sale_loyalty` module is installed, sales orders are extended with logic to handle loyalty cards and reward points.

### 4.1. Loyalty Fields and Computations

- `sale.order` tracks applied coupons (`applied_coupon_ids`) and loyalty rules (`code_enabled_rule_ids`) [addons/sale_loyalty/models/sale_order.py:24-32]().
- Loyalty points issued and used are computed per order line and aggregated at order level in `_compute_reward_total`.
- Upon order confirmation, loyalty history lines are created to track point issuance and consumption related to the sale [addons/sale_loyalty/models/sale_order.py:100-126]().

### 4.2. Loyalty State Management

- Coupons unused at confirmation are dropped to avoid invalid discounts.
- Validation ensures loyalty points do not become negative due to unusual user actions.
- Loyalty data is exposed via a JSON `loyalty_data` field for the frontend.

Sources: `addons/sale_loyalty/models/sale_order.py:20-170`

---

## 5. CRM Lead and Sales Order Integration

Odoo integrates CRM leads with sales orders to support seamless business workflows:

- CRM leads (`crm.lead`) can generate quotations managed via `sale.order`.
- The linkage facilitates pipeline management and opportunity tracking.
- Activities and scheduled tasks on sales orders support behavioral triggers and email notifications [addons/crm/models/crm_lead.py:1-150](not shown here).

---

## 6. Sale-Purchase Link and Procurement Workflow

The synergy between sales and purchase order systems enables efficient procurement and stock management.

### 6.1. Procurement Data Flow

The simplified flow:

```mermaid
sequenceDiagram
    participant sale_order as sale.order
    participant sale_line as sale.order.line
    participant stock_move as stock.move
    participant purchase_order as purchase.order
    participant purchase_line as purchase.order.line

    sale_order->>sale_line: action_confirm()
    sale_line->>stock_move: _action_launch_stock_rule()
    Note over stock_move: Buy routes trigger purchase order creation
    stock_move->>purchase_order: procurement_group.run()
    purchase_order->>purchase_line: _prepare_purchase_order_line()
    purchase_line->>stock_move: Link move_ids to purchase_line_id
```

- Confirmation of a sales order invokes `_action_launch_stock_rule()`, generating `stock.move` records.
- Stock moves are tied to procurement groups which automatically create purchase orders based on routes.
- Purchase order lines link back to stock moves, ensuring traceability across flows [addons/purchase_stock/models/purchase_order.py:44-89](), [addons/sale_stock/models/sale_order_line.py:12-34]().

### 6.2. Dropshipping Support

- Purchase orders support delivery to destination addresses via the computed `dest_address_id` field for drop-ship scenarios [addons/purchase_stock/models/purchase_order.py:23-27]().
- This enables direct shipping from vendor to customer between sales-purchase workflows.

### 6.3. Delivery Quantities Forecasting

- Sales order lines track delivery quantities and related methods (`qty_delivered_method`) considering confirmed, waiting, or none [addons/sale_stock/models/sale_order_line.py:78-118]().

Sources: `addons/purchase_stock/models/purchase_order.py:1-89`, `addons/sale_stock/models/sale_order_line.py:1-131`

---

## 7. Invoicing and Payment Transactions

### 7.1. Invoice Generation

- Both sales and purchase orders generate invoices (`account.move`) based on ordered and delivered quantities.
- The invoicing lifecycle is tied to states and invoice status fields (`invoice_status`) on orders.
- Invoice lines (`account.move.line`) link to corresponding order lines for detailed financial tracking [addons/account/models/account_move.py:1-204](), [addons/sale/models/sale_order.py:110-135]().

### 7.2. Payment Integration

- Sales orders connect to payment transactions for online payment processing and automated state updates.
- Payment references (`reference`) and client order references (`client_order_ref`) support reconciliation.

Sources: `addons/account/models/account_move.py:1-204`, `addons/sale/models/sale_order.py:110-135`

---

## 8. Portal Access and User Interaction

Orders are exposed to customers and partners through portal views enabled by the `portal.mixin`.

### 8.1. Portal Views

- Quotation and order lists display key fields like order status, amounts, partner, date, and activities.
- Customers can sign online, pay invoices, and access documents [addons/sale/views/sale_portal_templates.xml:1-144]().

### 8.2. Backend UI Views

Multiple UI views exist to manage orders:

- **List View**: Editable tabular view with batch operations and filtering [addons/sale/views/sale_order_views.xml:111-126]().
- **Kanban View**: Card-based view with activity progress bars and badges [addons/sale/views/sale_order_views.xml:68-96]().
- **Calendar View**: Visual timeline of orders by expected delivery/activity dates [addons/sale/views/sale_order_views.xml:31-44]().
- **Graph and Pivot Views**: Aggregated visuals for sales analysis [addons/sale/views/sale_order_views.xml:46-66]().

### 8.3. Activity and Mailing Integration

- Sales order opening supports activities (to-dos, reminders) and threaded mail histories [addons/sale/views/sale_order_views.xml:6-29]().

Sources: `addons/sale/views/sale_portal_templates.xml:1-144`, `addons/sale/views/sale_order_views.xml:6-153`

---

# Summary Diagram: Natural Language Terms to Code Entities

```mermaid
graph TD
    SO["Sales Order\n(sale.order)"] --> SOL["Sales Order Line\n(sale.order.line)"]
    SOL --> PRODUCT["Product\n(product.product)"]
    SO -->|confirm| STOCK_MOVE["Stock Move\n(stock.move)"]
    STOCK_MOVE --> PO["Purchase Order\n(purchase.order)"]
    PO --> POL["Purchase Order Line\n(purchase.order.line)"]
    SO --> LOYALTY["Loyalty\n(sale_loyalty)"]
    SO --> INVOICE["Invoice\n(account.move)"]
    PO --> INVOICE
    SO & PO --> TAX["Tax Engine\n(account.tax)"]
    SO --> PORTAL["Portal Views\n(sale_portal_templates.xml)"]
    SO --> UI_VIEWS["UI Views\n(sale_order_views.xml)"]
```

Sources: `addons/sale/models/sale_order.py:34-76`, `addons/sale/models/sale_order_line.py:12-174`, `addons/purchase/models/purchase_order.py:21-138`, `addons/purchase/models/purchase_order_line.py:13-117`, `addons/sale_loyalty/models/sale_order.py:1-170`, `addons/sale/views/sale_portal_templates.xml:1-144`, `addons/sale/views/sale_order_views.xml:1-153`, `addons/sale_stock/models/sale_order_line.py:1-131`

---

# Detailed Sequence: Sales Order Confirmation to Purchase and Delivery

```mermaid
sequenceDiagram
    participant Customer
    participant SO as sale.order
    participant SOL as sale.order.line
    participant StockMove as stock.move
    participant PO as purchase.order
    participant POL as purchase.order.line
    participant Invoice as account.move
    participant Portal

    Customer->>SO: Create quotation (state='draft')
    SO->>SO: action_confirm()
    note right of SO: Validates, locks order\nProcesses loyalty integration
    SO->>SOL: Update line states
    SOL->>StockMove: _action_launch_stock_rule() triggers procurements
    StockMove->>PO: procurement_group.run() creates purchase orders
    PO->>POL: Create purchase order lines linked to moves
    POL->>StockMove: Links purchase lines to stock moves
    StockMove->>SOL: Update delivery qty on sales lines
    SOL->>Invoice: Generate invoices post delivery or order
    Customer->>Portal: Access orders, sign, pay
```

Sources: `addons/sale/models/sale_order.py:34-76`, `addons/purchase_stock/models/purchase_order.py:1-89`, `addons/sale_stock/models/sale_order_line.py:12-118`, `addons/sale_loyalty/models/sale_order.py:1-170`

---

# Additional Notes

- Sales and purchase orders integrate tightly with the accounting system through invoices (`account.move`).
- Products are unified in the product catalog supporting sales and purchase pricings.
- Loyalty programs are optional but seamlessly plug into sales workflows.
- Portal and UI views provide full lifecycle visibility to internal users and customers.

---

# References & Sources

- `addons/sale/models/sale_order.py:1-174`  
- `addons/sale/models/sale_order_line.py:1-174`  
- `addons/purchase/models/purchase_order.py:1-138`  
- `addons/purchase/models/purchase_order_line.py:1-117`  
- `addons/purchase_stock/models/purchase_order.py:1-89`  
- `addons/sale_loyalty/models/sale_order.py:1-170`  
- `addons/sale/views/sale_portal_templates.xml:1-144`  
- `addons/sale/views/sale_order_views.xml:1-153`  
- `addons/sale_stock/models/sale_order_line.py:1-131`  
- `addons/product/models/product_product.py:15-137`  
- `addons/product/models/product_template.py:19-159`  
- `addons/account/models/account_move.py:1-204`

---

