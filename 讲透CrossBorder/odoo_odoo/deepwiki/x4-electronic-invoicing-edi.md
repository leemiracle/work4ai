<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page Electronic Invoicing & EDI · fetched 2026-11-17 -->

# Electronic Invoicing & EDI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/account/controllers/download_docs.py](addons/account/controllers/download_docs.py)
- [addons/account/models/decimal_precision.py](addons/account/models/decimal_precision.py)
- [addons/account/tests/test_download_docs.py](addons/account/tests/test_download_docs.py)
- [addons/account/tests/test_partner_identifiers.py](addons/account/tests/test_partner_identifiers.py)
- [addons/account_edi_ubl_cii/data/cii_22_templates.xml](addons/account_edi_ubl_cii/data/cii_22_templates.xml)
- [addons/account_edi_ubl_cii/models/account_edi_common.py](addons/account_edi_ubl_cii/models/account_edi_common.py)
- [addons/account_edi_ubl_cii/models/account_edi_ubl.py](addons/account_edi_ubl_cii/models/account_edi_ubl.py)
- [addons/account_edi_ubl_cii/models/account_edi_xml_cii_facturx.py](addons/account_edi_ubl_cii/models/account_edi_xml_cii_facturx.py)
- [addons/account_edi_ubl_cii/models/account_edi_xml_ubl_20.py](addons/account_edi_ubl_cii/models/account_edi_xml_ubl_20.py)
- [addons/account_edi_ubl_cii/models/account_edi_xml_ubl_bis3.py](addons/account_edi_ubl_cii/models/account_edi_xml_ubl_bis3.py)
- [addons/account_edi_ubl_cii/models/account_move.py](addons/account_edi_ubl_cii/models/account_move.py)
- [addons/account_edi_ubl_cii/models/account_tax.py](addons/account_edi_ubl_cii/models/account_tax.py)
- [addons/account_edi_ubl_cii/models/res_partner.py](addons/account_edi_ubl_cii/models/res_partner.py)
- [addons/account_edi_ubl_cii/tests/test_cii_import_facturx_fr_retrieve_tax.py](addons/account_edi_ubl_cii/tests/test_cii_import_facturx_fr_retrieve_tax.py)
- [addons/account_edi_ubl_cii/tests/test_files/bis3_bill_vehicle_line.xml](addons/account_edi_ubl_cii/tests/test_files/bis3_bill_vehicle_line.xml)
- [addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_PEPPOL_EN16931_R120_line_extension_amount_huge_number_of_decimals.xml](addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_PEPPOL_EN16931_R120_line_extension_amount_huge_number_of_decimals.xml)
- [addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_early_pay_discount_with_0_tax.xml](addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_early_pay_discount_with_0_tax.xml)
- [addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_price_amount_rounding_precision_with_price_included_taxes_plus_free_product.xml](addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_price_amount_rounding_precision_with_price_included_taxes_plus_free_product.xml)
- [addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_with_discount_and_fixed_tax_emptying_return.xml](addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_with_discount_and_fixed_tax_emptying_return.xml)
- [addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_with_vehicle_license_plate.xml](addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice/be/test_invoice_with_vehicle_license_plate.xml)
- [addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice_selfbilling/be/test_credit_note_selfbilling.xml](addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice_selfbilling/be/test_credit_note_selfbilling.xml)
- [addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice_selfbilling/be/test_invoice_selfbilling.xml](addons/account_edi_ubl_cii/tests/test_files/export/bis3/invoice_selfbilling/be/test_invoice_selfbilling.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_bill_vat_in_party_identification.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_bill_vat_in_party_identification.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_document_charge_tax_alignment.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_document_charge_tax_alignment.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_invoice_group_lines_correct_tax_amount.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_invoice_group_lines_correct_tax_amount.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_invoice_line_quantity_decimals.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_invoice_line_quantity_decimals.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_partner_creation_ch.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_partner_creation_ch.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_partner_creation_email.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_import_partner_creation_email.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_account_invoice_predictive.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_account_invoice_predictive.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_line_extension_amount_price_allowance_amount.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_line_extension_amount_price_allowance_amount.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_negative_lines_and_total.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_negative_lines_and_total.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_negative_with_base_quantity.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_negative_with_base_quantity.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_zero_line_extension_amount_with_quantity_allowance_charge.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_zero_line_extension_amount_with_quantity_allowance_charge.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_zero_line_extension_amount_zero_quantity_with_price_amount.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_invoice_line_zero_line_extension_amount_zero_quantity_with_price_amount.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_partner_retrieval_bank_account_number.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_partner_retrieval_bank_account_number.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_tax_manual_tax_amounts.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_tax_manual_tax_amounts.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_tax_reverse_charge.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_tax_reverse_charge.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_vehicle_invoice_lines.xml](addons/account_edi_ubl_cii/tests/test_files/import/bis3/invoice/be/test_partial_import_vehicle_invoice_lines.xml)
- [addons/account_edi_ubl_cii/tests/test_files/import/facturx/invoice/fr/test_partial_import_tax_reverse_charge.xml](addons/account_edi_ubl_cii/tests/test_files/import/facturx/invoice/fr/test_partial_import_tax_reverse_charge.xml)
- [addons/account_edi_ubl_cii/tests/test_partner_routing_fields.py](addons/account_edi_ubl_cii/tests/test_partner_routing_fields.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_cii.py](addons/account_edi_ubl_cii/tests/test_ubl_cii.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_export_bis3_be.py](addons/account_edi_ubl_cii/tests/test_ubl_export_bis3_be.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_decode_invoice_line.py](addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_decode_invoice_line.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_group_lines_by_tax.py](addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_group_lines_by_tax.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_account.py](addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_account.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_partner.py](addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_partner.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_tax.py](addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_tax.py)
- [addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_vehicle.py](addons/account_edi_ubl_cii/tests/test_ubl_import_bis3_invoice_be_retrieve_vehicle.py)
- [addons/account_edi_ubl_cii/tools/partner_identifiers.py](addons/account_edi_ubl_cii/tools/partner_identifiers.py)
- [addons/account_fleet/__manifest__.py](addons/account_fleet/__manifest__.py)
- [addons/account_fleet/views/account_move_views.xml](addons/account_fleet/views/account_move_views.xml)
- [addons/account_fleet/views/report_invoice.xml](addons/account_fleet/views/report_invoice.xml)
- [addons/account_peppol/controllers/authentication.py](addons/account_peppol/controllers/authentication.py)
- [addons/account_peppol/controllers/portal.py](addons/account_peppol/controllers/portal.py)
- [addons/account_peppol/data/cron.xml](addons/account_peppol/data/cron.xml)
- [addons/account_peppol/data/mail_templates_email_layouts.xml](addons/account_peppol/data/mail_templates_email_layouts.xml)
- [addons/account_peppol/data/peppol_clarification_data.xml](addons/account_peppol/data/peppol_clarification_data.xml)
- [addons/account_peppol/exceptions.py](addons/account_peppol/exceptions.py)
- [addons/account_peppol/models/account_edi_proxy_user.py](addons/account_peppol/models/account_edi_proxy_user.py)
- [addons/account_peppol/models/account_edi_ubl_xml.py](addons/account_peppol/models/account_edi_ubl_xml.py)
- [addons/account_peppol/models/account_move.py](addons/account_peppol/models/account_move.py)
- [addons/account_peppol/models/account_move_send.py](addons/account_peppol/models/account_move_send.py)
- [addons/account_peppol/models/account_peppol_clarification.py](addons/account_peppol/models/account_peppol_clarification.py)
- [addons/account_peppol/models/account_peppol_response.py](addons/account_peppol/models/account_peppol_response.py)
- [addons/account_peppol/models/res_company.py](addons/account_peppol/models/res_company.py)
- [addons/account_peppol/models/res_config_settings.py](addons/account_peppol/models/res_config_settings.py)
- [addons/account_peppol/models/res_partner.py](addons/account_peppol/models/res_partner.py)
- [addons/account_peppol/static/src/components/peppol_auth/peppol_auth_callback_action.js](addons/account_peppol/static/src/components/peppol_auth/peppol_auth_callback_action.js)
- [addons/account_peppol/static/src/components/peppol_auth/peppol_auth_service.js](addons/account_peppol/static/src/components/peppol_auth/peppol_auth_service.js)
- [addons/account_peppol/static/src/components/peppol_info/peppol_info.js](addons/account_peppol/static/src/components/peppol_info/peppol_info.js)
- [addons/account_peppol/static/src/components/peppol_info/peppol_info.xml](addons/account_peppol/static/src/components/peppol_info/peppol_info.xml)
- [addons/account_peppol/tests/common.py](addons/account_peppol/tests/common.py)
- [addons/account_peppol/tests/test_peppol_kyc.py](addons/account_peppol/tests/test_peppol_kyc.py)
- [addons/account_peppol/tests/test_peppol_messages.py](addons/account_peppol/tests/test_peppol_messages.py)
- [addons/account_peppol/tests/test_peppol_out_of_sync_resolution.py](addons/account_peppol/tests/test_peppol_out_of_sync_resolution.py)
- [addons/account_peppol/tests/test_peppol_participant.py](addons/account_peppol/tests/test_peppol_participant.py)
- [addons/account_peppol/tools/__init__.py](addons/account_peppol/tools/__init__.py)
- [addons/account_peppol/tools/demo_utils.py](addons/account_peppol/tools/demo_utils.py)
- [addons/account_peppol/tools/peppol_errors.py](addons/account_peppol/tools/peppol_errors.py)
- [addons/account_peppol/tools/peppol_iap_connector.py](addons/account_peppol/tools/peppol_iap_connector.py)
- [addons/account_peppol/views/account_portal_templates.xml](addons/account_peppol/views/account_portal_templates.xml)
- [addons/account_peppol/views/res_config_settings_views.xml](addons/account_peppol/views/res_config_settings_views.xml)
- [addons/account_peppol/wizard/account_move_send_wizard.py](addons/account_peppol/wizard/account_move_send_wizard.py)
- [addons/account_peppol/wizard/peppol_registration.py](addons/account_peppol/wizard/peppol_registration.py)
- [addons/account_peppol/wizard/peppol_registration_views.xml](addons/account_peppol/wizard/peppol_registration_views.xml)
- [addons/l10n_account_edi_ubl_cii_tests/tests/test_xml_ubl_be.py](addons/l10n_account_edi_ubl_cii_tests/tests/test_xml_ubl_be.py)
- [addons/l10n_ar/tests/common.py](addons/l10n_ar/tests/common.py)
- [addons/l10n_cl/models/res_partner.py](addons/l10n_cl/models/res_partner.py)
- [addons/l10n_dk/tools/demo_utils.py](addons/l10n_dk/tools/demo_utils.py)
- [addons/l10n_fr_pdp/__init__.py](addons/l10n_fr_pdp/__init__.py)
- [addons/l10n_fr_pdp/controllers/__init__.py](addons/l10n_fr_pdp/controllers/__init__.py)
- [addons/l10n_fr_pdp/controllers/routes.py](addons/l10n_fr_pdp/controllers/routes.py)
- [addons/l10n_fr_pdp/controllers/webhooks.py](addons/l10n_fr_pdp/controllers/webhooks.py)
- [addons/l10n_fr_pdp/data/ir_cron.xml](addons/l10n_fr_pdp/data/ir_cron.xml)
- [addons/l10n_fr_pdp/models/__init__.py](addons/l10n_fr_pdp/models/__init__.py)
- [addons/l10n_fr_pdp/models/account_edi_proxy_user.py](addons/l10n_fr_pdp/models/account_edi_proxy_user.py)
- [addons/l10n_fr_pdp/models/account_edi_ubl.py](addons/l10n_fr_pdp/models/account_edi_ubl.py)
- [addons/l10n_fr_pdp/models/account_edi_xml_ubl_21_fr.py](addons/l10n_fr_pdp/models/account_edi_xml_ubl_21_fr.py)
- [addons/l10n_fr_pdp/models/account_journal.py](addons/l10n_fr_pdp/models/account_journal.py)
- [addons/l10n_fr_pdp/models/account_move.py](addons/l10n_fr_pdp/models/account_move.py)
- [addons/l10n_fr_pdp/models/account_move_send.py](addons/l10n_fr_pdp/models/account_move_send.py)
- [addons/l10n_fr_pdp/models/account_peppol_response.py](addons/l10n_fr_pdp/models/account_peppol_response.py)
- [addons/l10n_fr_pdp/models/account_tax.py](addons/l10n_fr_pdp/models/account_tax.py)
- [addons/l10n_fr_pdp/models/pdp_flow.py](addons/l10n_fr_pdp/models/pdp_flow.py)
- [addons/l10n_fr_pdp/models/pdp_flow_xml_builder.py](addons/l10n_fr_pdp/models/pdp_flow_xml_builder.py)
- [addons/l10n_fr_pdp/models/res_company.py](addons/l10n_fr_pdp/models/res_company.py)
- [addons/l10n_fr_pdp/models/res_config_settings.py](addons/l10n_fr_pdp/models/res_config_settings.py)
- [addons/l10n_fr_pdp/models/res_partner.py](addons/l10n_fr_pdp/models/res_partner.py)
- [addons/l10n_fr_pdp/static/src/js/pdp_info.js](addons/l10n_fr_pdp/static/src/js/pdp_info.js)
- [addons/l10n_fr_pdp/static/src/js/pdp_info.xml](addons/l10n_fr_pdp/static/src/js/pdp_info.xml)
- [addons/l10n_fr_pdp/static/src/js/status_listener.js](addons/l10n_fr_pdp/static/src/js/status_listener.js)
- [addons/l10n_fr_pdp/static/src/js/status_listener.xml](addons/l10n_fr_pdp/static/src/js/status_listener.xml)
- [addons/l10n_fr_pdp/tests/__init__.py](addons/l10n_fr_pdp/tests/__init__.py)
- [addons/l10n_fr_pdp/tests/common.py](addons/l10n_fr_pdp/tests/common.py)
- [addons/l10n_fr_pdp/tests/test_files/export/ubl_21_fr/invoice/fr/ubl_21_fr_out_credit_note.xml](addons/l10n_fr_pdp/tests/test_files/export/ubl_21_fr/invoice/fr/ubl_21_fr_out_credit_note.xml)
- [addons/l10n_fr_pdp/tests/test_flow_lifecycle.py](addons/l10n_fr_pdp/tests/test_flow_lifecycle.py)
- [addons/l10n_fr_pdp/tests/test_messages.py](addons/l10n_fr_pdp/tests/test_messages.py)
- [addons/l10n_fr_pdp/tests/test_partner.py](addons/l10n_fr_pdp/tests/test_partner.py)
- [addons/l10n_fr_pdp/tests/test_user.py](addons/l10n_fr_pdp/tests/test_user.py)
- [addons/l10n_fr_pdp/tests/test_xml_ubl_21_fr.py](addons/l10n_fr_pdp/tests/test_xml_ubl_21_fr.py)
- [addons/l10n_fr_pdp/tools/demo_utils.py](addons/l10n_fr_pdp/tools/demo_utils.py)
- [addons/l10n_fr_pdp/views/account_move_views.xml](addons/l10n_fr_pdp/views/account_move_views.xml)
- [addons/l10n_fr_pdp/views/pdp_flow_views.xml](addons/l10n_fr_pdp/views/pdp_flow_views.xml)
- [addons/l10n_fr_pdp/views/res_config_settings_views.xml](addons/l10n_fr_pdp/views/res_config_settings_views.xml)
- [addons/l10n_fr_pdp/wizard/account_move_send_wizard.py](addons/l10n_fr_pdp/wizard/account_move_send_wizard.py)
- [addons/l10n_fr_pdp/wizard/pdp_registration.py](addons/l10n_fr_pdp/wizard/pdp_registration.py)
- [addons/l10n_fr_pdp/wizard/pdp_registration_views.xml](addons/l10n_fr_pdp/wizard/pdp_registration_views.xml)
- [addons/l10n_fr_pdp/wizard/pdp_response_wizard.py](addons/l10n_fr_pdp/wizard/pdp_response_wizard.py)
- [addons/l10n_fr_pdp_pos/models/account_move.py](addons/l10n_fr_pdp_pos/models/account_move.py)
- [addons/l10n_fr_pdp_pos/tests/__init__.py](addons/l10n_fr_pdp_pos/tests/__init__.py)
- [addons/l10n_fr_pdp_pos/tests/test_pos_flow_lifecycle.py](addons/l10n_fr_pdp_pos/tests/test_pos_flow_lifecycle.py)
- [addons/l10n_in_ewaybill/models/l10n_in_ewaybill.py](addons/l10n_in_ewaybill/models/l10n_in_ewaybill.py)
- [addons/l10n_in_ewaybill/tests/test_ewaybill_json.py](addons/l10n_in_ewaybill/tests/test_ewaybill_json.py)
- [addons/l10n_in_ewaybill/views/l10n_in_ewaybill_views.xml](addons/l10n_in_ewaybill/views/l10n_in_ewaybill_views.xml)
- [addons/l10n_in_ewaybill_irn/models/l10n_in_ewaybill.py](addons/l10n_in_ewaybill_irn/models/l10n_in_ewaybill.py)
- [addons/l10n_in_ewaybill_stock/security/ir.access.csv](addons/l10n_in_ewaybill_stock/security/ir.access.csv)
- [addons/l10n_in_ewaybill_stock/tests/test_ewaybill_stock.py](addons/l10n_in_ewaybill_stock/tests/test_ewaybill_stock.py)
- [addons/l10n_in_purchase_stock/models/stock_move.py](addons/l10n_in_purchase_stock/models/stock_move.py)
- [addons/l10n_in_sale_stock/models/stock_move.py](addons/l10n_in_sale_stock/models/stock_move.py)
- [addons/l10n_it/__manifest__.py](addons/l10n_it/__manifest__.py)
- [addons/l10n_it/data/tax_report/annual_report_sections/ve.xml](addons/l10n_it/data/tax_report/annual_report_sections/ve.xml)
- [addons/l10n_it/data/template/account.tax-it.csv](addons/l10n_it/data/template/account.tax-it.csv)
- [addons/l10n_it/data/template/account.tax.group-it.csv](addons/l10n_it/data/template/account.tax.group-it.csv)
- [addons/l10n_it/migrations/0.10/pre-remove-report-expression.py](addons/l10n_it/migrations/0.10/pre-remove-report-expression.py)
- [addons/l10n_it/migrations/0.11/post-update_sp_taxes.py](addons/l10n_it/migrations/0.11/post-update_sp_taxes.py)
- [addons/l10n_it/migrations/0.12/post-update_OSS_and_EX_taxes.py](addons/l10n_it/migrations/0.12/post-update_OSS_and_EX_taxes.py)
- [addons/l10n_it_edi/__init__.py](addons/l10n_it_edi/__init__.py)
- [addons/l10n_it_edi/data/invoice_it_simplified_template.xml](addons/l10n_it_edi/data/invoice_it_simplified_template.xml)
- [addons/l10n_it_edi/data/invoice_it_template.xml](addons/l10n_it_edi/data/invoice_it_template.xml)
- [addons/l10n_it_edi/data/l10n_it.document.type.csv](addons/l10n_it_edi/data/l10n_it.document.type.csv)
- [addons/l10n_it_edi/models/account_move.py](addons/l10n_it_edi/models/account_move.py)
- [addons/l10n_it_edi/models/account_move_send.py](addons/l10n_it_edi/models/account_move_send.py)
- [addons/l10n_it_edi/models/account_payment_method_line.py](addons/l10n_it_edi/models/account_payment_method_line.py)
- [addons/l10n_it_edi/models/l10n_it_document_type.py](addons/l10n_it_edi/models/l10n_it_document_type.py)
- [addons/l10n_it_edi/tests/common.py](addons/l10n_it_edi/tests/common.py)
- [addons/l10n_it_edi/tests/export_xmls/invoice_with_attachment.xml](addons/l10n_it_edi/tests/export_xmls/invoice_with_attachment.xml)
- [addons/l10n_it_edi/tests/export_xmls/invoice_with_oss_tax.xml](addons/l10n_it_edi/tests/export_xmls/invoice_with_oss_tax.xml)
- [addons/l10n_it_edi/tests/export_xmls/invoice_with_rounding_line.xml](addons/l10n_it_edi/tests/export_xmls/invoice_with_rounding_line.xml)
- [addons/l10n_it_edi/tests/export_xmls/it_edi_debit_note.xml](addons/l10n_it_edi/tests/export_xmls/it_edi_debit_note.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT00470550013_pfun3.xml](addons/l10n_it_edi/tests/import_xmls/IT00470550013_pfun3.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT00470550013_pfund.xml](addons/l10n_it_edi/tests/import_xmls/IT00470550013_pfund.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT01234567889_FPR03.xml](addons/l10n_it_edi/tests/import_xmls/IT01234567889_FPR03.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT01234567890_FPMAP.xml](addons/l10n_it_edi/tests/import_xmls/IT01234567890_FPMAP.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT01234567890_FPR02.xml](addons/l10n_it_edi/tests/import_xmls/IT01234567890_FPR02.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT01234567890_FPR05.xml](addons/l10n_it_edi/tests/import_xmls/IT01234567890_FPR05.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT01654010345_10099.xml](addons/l10n_it_edi/tests/import_xmls/IT01654010345_10099.xml)
- [addons/l10n_it_edi/tests/import_xmls/IT01654010345_10099.xml.p7m](addons/l10n_it_edi/tests/import_xmls/IT01654010345_10099.xml.p7m)
- [addons/l10n_it_edi/tests/test_account_move_payment_method.py](addons/l10n_it_edi/tests/test_account_move_payment_method.py)
- [addons/l10n_it_edi/tests/test_account_move_send.py](addons/l10n_it_edi/tests/test_account_move_send.py)
- [addons/l10n_it_edi/tests/test_edi_export.py](addons/l10n_it_edi/tests/test_edi_export.py)
- [addons/l10n_it_edi/tests/test_edi_import.py](addons/l10n_it_edi/tests/test_edi_import.py)
- [addons/l10n_it_edi/tests/test_edi_reverse_charge.py](addons/l10n_it_edi/tests/test_edi_reverse_charge.py)
- [addons/l10n_it_edi/tests/test_it_document_type.py](addons/l10n_it_edi/tests/test_it_document_type.py)
- [addons/l10n_it_edi/tests/test_withholding.py](addons/l10n_it_edi/tests/test_withholding.py)
- [addons/l10n_it_edi/views/l10n_it_document_type.xml](addons/l10n_it_edi/views/l10n_it_document_type.xml)
- [addons/l10n_it_edi/views/l10n_it_view.xml](addons/l10n_it_edi/views/l10n_it_view.xml)
- [addons/l10n_it_edi/views/report_invoice.xml](addons/l10n_it_edi/views/report_invoice.xml)
- [addons/l10n_it_edi/wizard/__init__.py](addons/l10n_it_edi/wizard/__init__.py)
- [addons/l10n_it_edi/wizard/account_payment_register.py](addons/l10n_it_edi/wizard/account_payment_register.py)
- [addons/l10n_it_stock_ddt/models/account_invoice.py](addons/l10n_it_stock_ddt/models/account_invoice.py)
- [addons/l10n_it_stock_ddt/tests/test_ddt.py](addons/l10n_it_stock_ddt/tests/test_ddt.py)
- [addons/l10n_pl_edi/__manifest__.py](addons/l10n_pl_edi/__manifest__.py)
- [addons/l10n_pl_edi/data/fa3_template.xml](addons/l10n_pl_edi/data/fa3_template.xml)
- [addons/l10n_pl_edi/data/ir_cron_data.xml](addons/l10n_pl_edi/data/ir_cron_data.xml)
- [addons/l10n_pl_edi/models/account_move.py](addons/l10n_pl_edi/models/account_move.py)
- [addons/l10n_pl_edi/models/account_move_send.py](addons/l10n_pl_edi/models/account_move_send.py)
- [addons/l10n_pl_edi/models/res_company.py](addons/l10n_pl_edi/models/res_company.py)
- [addons/l10n_pl_edi/models/res_partner.py](addons/l10n_pl_edi/models/res_partner.py)
- [addons/l10n_pl_edi/tests/export_xmls/fa3_bill.xml](addons/l10n_pl_edi/tests/export_xmls/fa3_bill.xml)
- [addons/l10n_pl_edi/tests/export_xmls/fa3_invoice_foreign_currency.xml](addons/l10n_pl_edi/tests/export_xmls/fa3_invoice_foreign_currency.xml)
- [addons/l10n_pl_edi/tests/export_xmls/full_paid_invoice.xml](addons/l10n_pl_edi/tests/export_xmls/full_paid_invoice.xml)
- [addons/l10n_pl_edi/tests/export_xmls/partial_paid_invoice_bank_cash.xml](addons/l10n_pl_edi/tests/export_xmls/partial_paid_invoice_bank_cash.xml)
- [addons/l10n_pl_edi/tests/export_xmls/standard_fa3_format_credit_note_reverse_charge.xml](addons/l10n_pl_edi/tests/export_xmls/standard_fa3_format_credit_note_reverse_charge.xml)
- [addons/l10n_pl_edi/tests/export_xmls/standard_fa3_format_invoice_reverse_charge.xml](addons/l10n_pl_edi/tests/export_xmls/standard_fa3_format_invoice_reverse_charge.xml)
- [addons/l10n_pl_edi/tests/export_xmls/standerd_fa3_credit_note.xml](addons/l10n_pl_edi/tests/export_xmls/standerd_fa3_credit_note.xml)
- [addons/l10n_pl_edi/tests/export_xmls/standert_fa3_format.xml](addons/l10n_pl_edi/tests/export_xmls/standert_fa3_format.xml)
- [addons/l10n_pl_edi/tests/import_xmls/fa3_standard_bill.xml](addons/l10n_pl_edi/tests/import_xmls/fa3_standard_bill.xml)
- [addons/l10n_pl_edi/tests/import_xmls/invoice_with_discount.xml](addons/l10n_pl_edi/tests/import_xmls/invoice_with_discount.xml)
- [addons/l10n_pl_edi/tests/import_xmls/invoice_with_zero_value_line_missing_unit_prices.xml](addons/l10n_pl_edi/tests/import_xmls/invoice_with_zero_value_line_missing_unit_prices.xml)
- [addons/l10n_pl_edi/tests/test_l10n_pl_edi.py](addons/l10n_pl_edi/tests/test_l10n_pl_edi.py)
- [addons/l10n_pl_edi/tools/ksef_api_service.py](addons/l10n_pl_edi/tools/ksef_api_service.py)
- [addons/l10n_pl_edi/views/report_invoice.xml](addons/l10n_pl_edi/views/report_invoice.xml)
- [addons/l10n_rs_edi/models/account_move_send.py](addons/l10n_rs_edi/models/account_move_send.py)
- [addons/mrp/models/product.py](addons/mrp/models/product.py)
- [addons/mrp/report/stock_forecasted.py](addons/mrp/report/stock_forecasted.py)
- [addons/mrp/tests/__init__.py](addons/mrp/tests/__init__.py)
- [addons/mrp/tests/test_mrp_product_qty.py](addons/mrp/tests/test_mrp_product_qty.py)
- [addons/mrp/tests/test_oee.py](addons/mrp/tests/test_oee.py)
- [addons/mrp/tests/test_quant.py](addons/mrp/tests/test_quant.py)
- [addons/mrp_subcontracting/models/mrp_production.py](addons/mrp_subcontracting/models/mrp_production.py)
- [addons/mrp_subcontracting/models/stock_rule.py](addons/mrp_subcontracting/models/stock_rule.py)
- [addons/mrp_subcontracting/tests/test_subcontracting.py](addons/mrp_subcontracting/tests/test_subcontracting.py)
- [addons/product_expiry/models/product_product.py](addons/product_expiry/models/product_product.py)
- [addons/product_expiry/models/stock_move_line.py](addons/product_expiry/models/stock_move_line.py)
- [addons/product_expiry/models/stock_picking.py](addons/product_expiry/models/stock_picking.py)
- [addons/product_expiry/tests/test_stock_lot.py](addons/product_expiry/tests/test_stock_lot.py)
- [addons/product_expiry/wizard/confirm_expiry.py](addons/product_expiry/wizard/confirm_expiry.py)
- [addons/purchase_alternative/models/purchase.py](addons/purchase_alternative/models/purchase.py)
- [addons/purchase_alternative/tests/test_purchase_alternative.py](addons/purchase_alternative/tests/test_purchase_alternative.py)
- [addons/purchase_alternative/views/purchase_views.xml](addons/purchase_alternative/views/purchase_views.xml)
- [addons/purchase_stock/tests/test_purchase_order_process.py](addons/purchase_stock/tests/test_purchase_order_process.py)
- [addons/sale_mrp/tests/test_sale_mrp_report.py](addons/sale_mrp/tests/test_sale_mrp_report.py)
- [addons/sale_stock/models/sale_order.py](addons/sale_stock/models/sale_order.py)
- [addons/sale_stock/models/sale_order_line.py](addons/sale_stock/models/sale_order_line.py)
- [addons/sale_stock/models/stock.py](addons/sale_stock/models/stock.py)
- [addons/sale_stock/report/stock_report_deliveryslip.xml](addons/sale_stock/report/stock_report_deliveryslip.xml)
- [addons/sale_stock/tests/test_sale_order_dates.py](addons/sale_stock/tests/test_sale_order_dates.py)
- [addons/sale_stock/tests/test_sale_stock.py](addons/sale_stock/tests/test_sale_stock.py)
- [addons/sale_stock/tests/test_sale_stock_multicompany.py](addons/sale_stock/tests/test_sale_stock_multicompany.py)
- [addons/sale_stock/tests/test_sale_stock_report.py](addons/sale_stock/tests/test_sale_stock_report.py)
- [addons/sale_stock_product_expiry/models/sale_order_line.py](addons/sale_stock_product_expiry/models/sale_order_line.py)
- [addons/stock_account/views/report_invoice.xml](addons/stock_account/views/report_invoice.xml)

</details>



The **Odoo Electronic Data Interchange (EDI)** framework standardizes the creation, transmission, and reception of structured electronic invoices in compliance with global and local regulations. It supports international EDI standards like **UBL (Universal Business Language)** and **CII (Cross Industry Invoice)**, provides Peppol network integration for pan-European e-invoicing, and implements country-specific EDI formats with their corresponding legal and procedural rules. The framework integrates seamlessly into the accounting workflows via the `account_move_send` pipeline.

---

## 1. The UBL/CII EDI Framework

The EDI framework builds on a modular and extensible architecture, leveraging abstract models to generate and parse XML invoices according to international standards.

### 1.1. Core Models and Tax Handling

- **`account.edi.common`**  
  Provides foundational utilities, including XML value extraction, sanitization, and mappings related to tax exemption reasons and unit of measure conversions (UNECE codes). It handles Electronic Address Schemes (EAS) essential for participant identifiers.  
  (See: `addons/account_edi_ubl_cii/models/account_edi_common.py` [10-118]())

- **`account.edi.ubl`**  
  Abstract model extending the common utilities, focusing on UBL-specific helpers. It distinguishes tax types, such as recycling contribution, excise, and reverse charge taxes through methods like `_ubl_is_recycling_contribution_tax`, `_ubl_is_excise_tax`, `_ubl_is_reverse_charge_tax`. It also offers tax-category-related grouping keys for proper invoice line processing.  
  (See: `addons/account_edi_ubl_cii/models/account_edi_ubl.py` [33-148]())

- **UBL Versions**  
  Specific models implement UBL 2.0 and BIS Billing 3.0 (Peppol BIS3), inheriting from the base UBL classes.
  - `account.edi.xml.ubl_20`: Handles basic UBL 2.0 invoice XML generation leveraging `dict_to_xml`.  
    (See: `addons/account_edi_ubl_cii/models/account_edi_xml_ubl_20.py` [18-56]())
  - `account.edi.xml.ubl_bis3`: Implements Peppol BIS Billing 3.0 standard with localizations (e.g., Norway's EHF). Includes customization identification and process-specific overrides.  
    (See: `addons/account_edi_ubl_cii/models/account_edi_xml_ubl_bis3.py` [11-55]())

### 1.2. Data Flow for Invoice Generation

The pipeline from accounting entries to XML invoice involves:

1. **Trigger**: Users invoke `action_send_and_print()` on invoices [account.move].  
2. **Tax Validations**: `_validate_taxes()` ensures tax configurations comply with EDI requirements [account_edi_xml_ubl_20.py].  
3. **Data Gathering**: `_get_invoice_node()` creates a dictionary tree mapping invoice data conforming to UBL schemas.  
4. **Rendering**: The `dict_to_xml` utility converts the dictionary to a valid XML tree with namespaces for export and transmission.

---

## 2. Peppol Network Integration

The Peppol network is a major pan-European electronic invoicing infrastructure. Odoo connects to it through its Integration-App-Purchase (IAP) proxy service.

### 2.1. Participant Identification & Verification

- Partners use an **Electronic Address Scheme (EAS)** with identifiers and endpoints.  
- The system automatically verifies if partners are registered for Peppol invoicing via the `button_account_peppol_check_partner_endpoint` action on `account.move` [addons/account_peppol/models/account_move_send.py:33-35]().  
- The `account_edi_proxy_client.user` model mediates communication with the Peppol proxy API, using `_call_peppol_proxy()` to send or receive messages, and manages OAuth tokens with functions like `_mark_connection_out_of_sync()` [addons/account_peppol/models/account_edi_proxy_user.py:56-109]().

### 2.2. Message Transmission Sequence

The sending flow from the user to the Peppol network follows this sequence:

```mermaid
sequenceDiagram
    participant User as "User (account.move)"
    participant Send as "account.move.send"
    participant Proxy as "account_peppol.proxy"
    participant IAP as "Odoo IAP Proxy"
    participant Peppol as "Peppol Network"

    User->>Send: action_send_and_print()
    Send->>Send: _is_applicable_to_move('peppol', move)
    Send->>Proxy: _do_peppol_pre_send(moves)
    Proxy->>IAP: POST /api/peppol/1/send_document
    IAP->>Peppol: Deliver via AS4 protocol
    Peppol-->>IAP: Acknowledgement
    IAP-->>Proxy: Update peppol_move_state ('sent' or 'error')
```

---

## 3. Country-Specific EDI Formats and Implementations

### 3.1 Italy: FatturaPA and SdI Integration

The `l10n_it_edi` module manages the Italian electronic invoice format **FatturaPA**, which is exchanged via the **Sistema di Interscambio (SdI)**.

- Tracks invoice states in `l10n_it_edi_state` with states like `being_sent`, `processing`, `rejected`, and `forwarded`.  
- Parses incoming XML using helper functions (`get_text`, `get_float`, `get_date`).  
- Supports additional document attributes: CIG, CUP codes, payment methods, and origin document types.  
- Validates compliance including length restrictions on certain fields.  
(See: `addons/l10n_it_edi/models/account_move.py:61-162`)

### 3.2 Turkey: Nilvera Provider

The `l10n_tr_nilvera_einvoice` module sends electronic invoices via the Nilvera service.

- Adds UUIDs for each invoice for traceability (`l10n_tr_nilvera_uuid`).  
- Supports both e-Invoice and e-Archive documents with dedicated submission methods.  
- Includes custom error handling to map Nilvera error codes to readable messages.

### 3.3 Poland: KSeF (Krajowy System e-Faktur)

The `l10n_pl_edi` module integrates with Poland's National e-Invoicing System, KSeF.

- Supports FA(3) XML format, including extensions for down payments and corrections.  
- Tracks document lifecycle with `l10n_pl_edi_status` (e.g., `sent`, `accepted`, `rejected`).  
- Determines invoice types (`VAT`, `KOR`, `ZAL`, `ROZ`) based on invoice lines and move state.  
- Manages registered certificates and authentication tokens for secure API access.  
(See: `addons/l10n_pl_edi/models/account_move.py` [24-166]())

### 3.4 France: PDP (Plateforme de Dématérialisation Partenaire)

The `l10n_fr_pdp` module supports French e-invoicing and e-reporting compliance via approved platform(s).

- Enhances `account.move` with new Peppol states (`PD`, `AB`, `RE`, etc.) and PDP-specific status tracking (`pdp_ppf_move_state`, `pdp_lifecycle_residual`).  
- Manages reporting flows via relational fields like `l10n_fr_pdp_sent_in_flow_ids` and `l10n_fr_pdp_last_flow_id`.  
- Provides validation and verifications to ensure identifiers are in the Annuaire (official partner directory).  
- Uses `pdp.registration` wizard and proxy user for approved platform integration.  
(See: `addons/l10n_fr_pdp/models/account_move.py` [26-164](), `addons/l10n_fr_pdp/models/account_edi_proxy_user.py` [22-172]())

### 3.5 Saudi Arabia: ZATCA E-Invoicing

Implemented in the `l10n_sa_edi` module:

- Extends UBL 2.1 with ZATCA's e-invoicing specifics, including QR code generation compliant with Saudi regulations.

### 3.6 India: E-Waybill

The `l10n_in_ewaybill` module assists in creating and submitting e-waybills required for the movement of goods under Indian tax laws.

---

## 4. The `account_move_send` Pipeline

Central to sending electronic invoices is the `account.move.send` abstract model, which orchestrates the sending methods, alerts, and invoice generation.

### 4.1 Pipeline Steps

1. **Determine Default Sending Methods**  
   `_get_default_sending_methods()` automatically includes methods like `peppol` when applicable based on the partner's country and settings [addons/account_peppol/models/account_move_send.py:18-29]().  

2. **Check and Display Alerts**  
   `_get_alerts()` identifies partner endpoint issues, configuration warnings, or missing modules needed for e-invoicing (e.g., French PDP module) [addons/account_peppol/models/account_move_send.py:86-135]().  

3. **Generate and Send Invoice**  
   `_generate_and_send_invoices()` executes pre-send validations (like Peppol endpoint verification) and then triggers the invoice XML generation and transmission [addons/account_peppol/models/account_move_send.py:31-37]().

### 4.2 Code Entity Mapping Diagram

```mermaid
classDiagram
    class AccountMove {
        +l10n_it_edi_state
        +l10n_tr_nilvera_uuid
        +l10n_pl_edi_status
        +peppol_move_state
        +action_post()
    }
    class AccountMoveSend {
        +_get_default_sending_methods()
        +_generate_and_send_invoices()
        +_get_alerts()
    }
    class AccountEdiXmlUBL20 {
        +AbstractModel
        +_export_invoice()
        +_get_invoice_node()
    }
    class AccountEdiProxyUser {
        +proxy_type
        +edi_mode
        +refresh_token
        +_call_peppol_proxy()
    }
    class AccountEdiXmlUBLBIS3 {
        +AbstractModel
        +_get_customization_id()
    }
    class AccountEdiXmlUBLTR {
        +AbstractModel
    }
    class AccountEdiXmlUBL21ZATCA {
        +AbstractModel
    }
    class AccountEdiXmlUBL21FR {
        +AbstractModel
    }

    AccountMove --> AccountMoveSend : "trigger"
    AccountMoveSend --> AccountEdiXmlUBL20 : "calls"
    AccountMoveSend --> AccountEdiProxyUser : "authenticates"
    AccountEdiXmlUBL20 <|-- AccountEdiXmlUBLBIS3 : "inherits"
    AccountEdiXmlUBL20 <|-- AccountEdiXmlUBLTR : "inherits"
    AccountEdiXmlUBL20 <|-- AccountEdiXmlUBL21ZATCA : "inherits"
    AccountEdiXmlUBL20 <|-- AccountEdiXmlUBL21FR : "inherits"
```

---

# Summary

Odoo's Electronic Invoicing & EDI framework:

- Applies robust abstractions to support **UBL/CII** standards and regional e-invoicing regulations.
- Integrates with the **Peppol** network for European-wide document exchange.
- Supports country-specific legal formats including Italy's **FatturaPA**, Poland's **KSeF**, France's **PDP**, Saudi Arabia's **ZATCA**, and India's **e-waybill**.
- Leverages the `account_move_send` pipeline to automate EDI document generation, validation, transmission, and status tracking.

---

## Sources

- `addons/account_edi_ubl_cii/models/account_edi_common.py:1-118`  
- `addons/account_edi_ubl_cii/models/account_edi_ubl.py:33-148`  
- `addons/account_edi_ubl_cii/models/account_edi_xml_ubl_20.py:18-56`  
- `addons/account_edi_ubl_cii/models/account_edi_xml_ubl_bis3.py:11-55`  
- `addons/account_peppol/models/account_move_send.py:14-37`  
- `addons/account_peppol/models/account_edi_proxy_user.py:53-109`  
- `addons/l10n_it_edi/models/account_move.py:60-162`  
- `addons/l10n_pl_edi/models/account_move.py:24-166`  
- `addons/l10n_pl_edi/tests/test_l10n_pl_edi.py:20-175`  
- `addons/l10n_fr_pdp/models/account_move.py:26-164`  
- `addons/l10n_fr_pdp/models/account_edi_proxy_user.py:20-172`  
- `addons/l10n_sa_edi/models/account_edi_xml_ubl_21_zatca.py`  
- `addons/l10n_in_ewaybill/models/l10n_in_ewaybill.py`

---

