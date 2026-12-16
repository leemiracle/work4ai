<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · extra page POS Frontend · fetched 2026-11-17 -->

# POS Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/l10n_vn_edi_viettel_pos/static/src/overrides/components/invoice_button/invoice_button.js](addons/l10n_vn_edi_viettel_pos/static/src/overrides/components/invoice_button/invoice_button.js)
- [addons/l10n_vn_edi_viettel_pos/tests/test_l10n_vn_edi_pos_tour.py](addons/l10n_vn_edi_viettel_pos/tests/test_l10n_vn_edi_pos_tour.py)
- [addons/point_of_sale/models/pos_order_line.py](addons/point_of_sale/models/pos_order_line.py)
- [addons/point_of_sale/models/product_category.py](addons/point_of_sale/models/product_category.py)
- [addons/point_of_sale/receipt/pos_order_change_receipt.xml](addons/point_of_sale/receipt/pos_order_change_receipt.xml)
- [addons/point_of_sale/receipt/pos_receipt_common.xml](addons/point_of_sale/receipt/pos_receipt_common.xml)
- [addons/point_of_sale/static/src/app/components/navbar/navbar.js](addons/point_of_sale/static/src/app/components/navbar/navbar.js)
- [addons/point_of_sale/static/src/app/models/accounting/pos_order_line_accounting.js](addons/point_of_sale/static/src/app/models/accounting/pos_order_line_accounting.js)
- [addons/point_of_sale/static/src/app/models/pos_order.js](addons/point_of_sale/static/src/app/models/pos_order.js)
- [addons/point_of_sale/static/src/app/models/pos_preset.js](addons/point_of_sale/static/src/app/models/pos_preset.js)
- [addons/point_of_sale/static/src/app/plugins/pos_number_buffer_plugin.js](addons/point_of_sale/static/src/app/plugins/pos_number_buffer_plugin.js)
- [addons/point_of_sale/static/src/app/screens/product_screen/product_screen.js](addons/point_of_sale/static/src/app/screens/product_screen/product_screen.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/invoice_button/invoice_button.js](addons/point_of_sale/static/src/app/screens/ticket_screen/invoice_button/invoice_button.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.scss](addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.scss)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.xml](addons/point_of_sale/static/src/app/screens/ticket_screen/search_bar/search_bar.xml)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.js](addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.js)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.scss](addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.scss)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.xml](addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.xml)
- [addons/point_of_sale/static/src/app/screens/ticket_screen/tip_cell/tip_cell.xml](addons/point_of_sale/static/src/app/screens/ticket_screen/tip_cell/tip_cell.xml)
- [addons/point_of_sale/static/src/app/services/pos_store.js](addons/point_of_sale/static/src/app/services/pos_store.js)
- [addons/point_of_sale/static/src/customer_display/root.js](addons/point_of_sale/static/src/customer_display/root.js)
- [addons/point_of_sale/static/tests/generic_helpers/order_widget_util.js](addons/point_of_sale/static/tests/generic_helpers/order_widget_util.js)
- [addons/point_of_sale/static/tests/pos/tours/barcode_scanning_tour.js](addons/point_of_sale/static/tests/pos/tours/barcode_scanning_tour.js)
- [addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js](addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js)
- [addons/point_of_sale/static/tests/pos/tours/ticket_screen_tour.js](addons/point_of_sale/static/tests/pos/tours/ticket_screen_tour.js)
- [addons/point_of_sale/static/tests/pos/tours/utils/ticket_screen_util.js](addons/point_of_sale/static/tests/pos/tours/utils/ticket_screen_util.js)
- [addons/point_of_sale/static/tests/unit/components/order_summary.test.js](addons/point_of_sale/static/tests/unit/components/order_summary.test.js)
- [addons/point_of_sale/static/tests/unit/components/orderline_note_button.test.js](addons/point_of_sale/static/tests/unit/components/orderline_note_button.test.js)
- [addons/point_of_sale/static/tests/unit/components/product_screen.test.js](addons/point_of_sale/static/tests/unit/components/product_screen.test.js)
- [addons/point_of_sale/static/tests/unit/components/ticket_screen.test.js](addons/point_of_sale/static/tests/unit/components/ticket_screen.test.js)
- [addons/point_of_sale/static/tests/unit/data/pos_preset.data.js](addons/point_of_sale/static/tests/unit/data/pos_preset.data.js)
- [addons/point_of_sale/static/tests/unit/data/pos_printer.data.js](addons/point_of_sale/static/tests/unit/data/pos_printer.data.js)
- [addons/point_of_sale/static/tests/unit/data/res_country.data.js](addons/point_of_sale/static/tests/unit/data/res_country.data.js)
- [addons/point_of_sale/static/tests/unit/models/pos_order.test.js](addons/point_of_sale/static/tests/unit/models/pos_order.test.js)
- [addons/point_of_sale/tests/test_frontend.py](addons/point_of_sale/tests/test_frontend.py)
- [addons/point_of_sale/tests/test_pos_invoice_consolidation.py](addons/point_of_sale/tests/test_pos_invoice_consolidation.py)
- [addons/point_of_sale/tests/test_pos_product_variants.py](addons/point_of_sale/tests/test_pos_product_variants.py)
- [addons/point_of_sale/wizard/pos_make_invoice.py](addons/point_of_sale/wizard/pos_make_invoice.py)
- [addons/point_of_sale/wizard/pos_payment.py](addons/point_of_sale/wizard/pos_payment.py)
- [addons/pos_discount/static/src/app/screens/ticket_screen/ticket_screen.js](addons/pos_discount/static/src/app/screens/ticket_screen/ticket_screen.js)
- [addons/pos_discount/static/tests/tours/test_pos_global_discount_flow.js](addons/pos_discount/static/tests/tours/test_pos_global_discount_flow.js)
- [addons/pos_hr/models/pos_order.py](addons/pos_hr/models/pos_order.py)
- [addons/pos_hr/static/src/app/services/pos_store.js](addons/pos_hr/static/src/app/services/pos_store.js)
- [addons/pos_hr/static/tests/unit/components/screens/ticket_screen.test.js](addons/pos_hr/static/tests/unit/components/screens/ticket_screen.test.js)
- [addons/pos_hr/static/tests/unit/services/pos_store.test.js](addons/pos_hr/static/tests/unit/services/pos_store.test.js)
- [addons/pos_hr_restaurant/static/tests/tours/pos_hr_restaurant_tour.js](addons/pos_hr_restaurant/static/tests/tours/pos_hr_restaurant_tour.js)
- [addons/pos_hr_restaurant/tests/test_frontend.py](addons/pos_hr_restaurant/tests/test_frontend.py)
- [addons/pos_loyalty/models/loyalty_program.py](addons/pos_loyalty/models/loyalty_program.py)
- [addons/pos_loyalty/models/loyalty_reward.py](addons/pos_loyalty/models/loyalty_reward.py)
- [addons/pos_loyalty/models/loyalty_rule.py](addons/pos_loyalty/models/loyalty_rule.py)
- [addons/pos_loyalty/models/pos_config.py](addons/pos_loyalty/models/pos_config.py)
- [addons/pos_loyalty/models/pos_order.py](addons/pos_loyalty/models/pos_order.py)
- [addons/pos_loyalty/models/pos_order_line.py](addons/pos_loyalty/models/pos_order_line.py)
- [addons/pos_loyalty/receipt/pos_order_receipt.py](addons/pos_loyalty/receipt/pos_order_receipt.py)
- [addons/pos_loyalty/receipt/pos_order_receipt.xml](addons/pos_loyalty/receipt/pos_order_receipt.xml)
- [addons/pos_loyalty/static/src/app/models/pos_order.js](addons/pos_loyalty/static/src/app/models/pos_order.js)
- [addons/pos_loyalty/static/src/app/models/pos_order_line.js](addons/pos_loyalty/static/src/app/models/pos_order_line.js)
- [addons/pos_loyalty/static/src/app/screens/partner_list_screen/partner_line/partner_line.xml](addons/pos_loyalty/static/src/app/screens/partner_list_screen/partner_line/partner_line.xml)
- [addons/pos_loyalty/static/src/app/screens/product_screen/control_buttons/control_buttons.js](addons/pos_loyalty/static/src/app/screens/product_screen/control_buttons/control_buttons.js)
- [addons/pos_loyalty/static/src/app/screens/product_screen/order_summary/order_summary.xml](addons/pos_loyalty/static/src/app/screens/product_screen/order_summary/order_summary.xml)
- [addons/pos_loyalty/static/src/app/screens/ticket_screen/ticket_screen.js](addons/pos_loyalty/static/src/app/screens/ticket_screen/ticket_screen.js)
- [addons/pos_loyalty/static/src/app/services/pos_store.js](addons/pos_loyalty/static/src/app/services/pos_store.js)
- [addons/pos_loyalty/static/src/app/utils/printer/generate_printer_data.js](addons/pos_loyalty/static/src/app/utils/printer/generate_printer_data.js)
- [addons/pos_loyalty/static/tests/tours/gift_card_program_tour.js](addons/pos_loyalty/static/tests/tours/gift_card_program_tour.js)
- [addons/pos_loyalty/static/tests/tours/loyalty_history_tour.js](addons/pos_loyalty/static/tests/tours/loyalty_history_tour.js)
- [addons/pos_loyalty/static/tests/tours/order_receipt.js](addons/pos_loyalty/static/tests/tours/order_receipt.js)
- [addons/pos_loyalty/static/tests/tours/pos_loyalty_loyalty_program_tour.js](addons/pos_loyalty/static/tests/tours/pos_loyalty_loyalty_program_tour.js)
- [addons/pos_loyalty/static/tests/tours/pos_loyalty_reward_button_tour.js](addons/pos_loyalty/static/tests/tours/pos_loyalty_reward_button_tour.js)
- [addons/pos_loyalty/static/tests/tours/pos_loyalty_tour.js](addons/pos_loyalty/static/tests/tours/pos_loyalty_tour.js)
- [addons/pos_loyalty/static/tests/unit/data/loyalty_program.data.js](addons/pos_loyalty/static/tests/unit/data/loyalty_program.data.js)
- [addons/pos_loyalty/static/tests/unit/data/loyalty_reward.data.js](addons/pos_loyalty/static/tests/unit/data/loyalty_reward.data.js)
- [addons/pos_loyalty/static/tests/unit/data/product_product.data.js](addons/pos_loyalty/static/tests/unit/data/product_product.data.js)
- [addons/pos_loyalty/static/tests/unit/data/product_template.data.js](addons/pos_loyalty/static/tests/unit/data/product_template.data.js)
- [addons/pos_loyalty/static/tests/unit/models/pos_order.test.js](addons/pos_loyalty/static/tests/unit/models/pos_order.test.js)
- [addons/pos_loyalty/static/tests/unit/models/pos_order_line.test.js](addons/pos_loyalty/static/tests/unit/models/pos_order_line.test.js)
- [addons/pos_loyalty/static/tests/unit/utils.js](addons/pos_loyalty/static/tests/unit/utils.js)
- [addons/pos_loyalty/tests/test_frontend.py](addons/pos_loyalty/tests/test_frontend.py)
- [addons/pos_loyalty/tests/test_loyalty_history.py](addons/pos_loyalty/tests/test_loyalty_history.py)
- [addons/pos_online_payment_self_order/static/tests/tours/pos_self_order_mobile_online_payment_tour.js](addons/pos_online_payment_self_order/static/tests/tours/pos_self_order_mobile_online_payment_tour.js)
- [addons/pos_online_payment_self_order/tests/test_self_order_mobile.py](addons/pos_online_payment_self_order/tests/test_self_order_mobile.py)
- [addons/pos_restaurant/models/pos_order.py](addons/pos_restaurant/models/pos_order.py)
- [addons/pos_restaurant/models/pos_restaurant.py](addons/pos_restaurant/models/pos_restaurant.py)
- [addons/pos_restaurant/receipt/pos_order_change_receipt.xml](addons/pos_restaurant/receipt/pos_order_change_receipt.xml)
- [addons/pos_restaurant/receipt/pos_order_receipt.py](addons/pos_restaurant/receipt/pos_order_receipt.py)
- [addons/pos_restaurant/static/src/app/models/pos_order.js](addons/pos_restaurant/static/src/app/models/pos_order.js)
- [addons/pos_restaurant/static/src/app/models/restaurant_table.js](addons/pos_restaurant/static/src/app/models/restaurant_table.js)
- [addons/pos_restaurant/static/src/app/screens/floor_screen/floor_plan/floor_plan.js](addons/pos_restaurant/static/src/app/screens/floor_screen/floor_plan/floor_plan.js)
- [addons/pos_restaurant/static/src/app/screens/floor_screen/floor_plan/floor_plan.xml](addons/pos_restaurant/static/src/app/screens/floor_screen/floor_plan/floor_plan.xml)
- [addons/pos_restaurant/static/src/app/screens/floor_screen/floor_plan_editor/floor_plan_editor.xml](addons/pos_restaurant/static/src/app/screens/floor_screen/floor_plan_editor/floor_plan_editor.xml)
- [addons/pos_restaurant/static/src/app/screens/product_screen/actionpad_widget/actionpad_widget.js](addons/pos_restaurant/static/src/app/screens/product_screen/actionpad_widget/actionpad_widget.js)
- [addons/pos_restaurant/static/src/app/screens/product_screen/control_buttons/control_buttons.js](addons/pos_restaurant/static/src/app/screens/product_screen/control_buttons/control_buttons.js)
- [addons/pos_restaurant/static/src/app/screens/product_screen/order_summary/order_summary.js](addons/pos_restaurant/static/src/app/screens/product_screen/order_summary/order_summary.js)
- [addons/pos_restaurant/static/src/app/screens/product_screen/product_screen.js](addons/pos_restaurant/static/src/app/screens/product_screen/product_screen.js)
- [addons/pos_restaurant/static/src/app/screens/ticket_screen/order_details_dialog/order_details_dialog.js](addons/pos_restaurant/static/src/app/screens/ticket_screen/order_details_dialog/order_details_dialog.js)
- [addons/pos_restaurant/static/src/app/screens/ticket_screen/order_details_dialog/order_details_dialog.xml](addons/pos_restaurant/static/src/app/screens/ticket_screen/order_details_dialog/order_details_dialog.xml)
- [addons/pos_restaurant/static/src/app/services/pos_store.js](addons/pos_restaurant/static/src/app/services/pos_store.js)
- [addons/pos_restaurant/static/src/app/utils/devices_synchronisation.js](addons/pos_restaurant/static/src/app/utils/devices_synchronisation.js)
- [addons/pos_restaurant/static/src/app/utils/printer/generate_printer_data.js](addons/pos_restaurant/static/src/app/utils/printer/generate_printer_data.js)
- [addons/pos_restaurant/static/tests/tours/devices_synchronization_tour.js](addons/pos_restaurant/static/tests/tours/devices_synchronization_tour.js)
- [addons/pos_restaurant/static/tests/tours/pos_restaurant_tour.js](addons/pos_restaurant/static/tests/tours/pos_restaurant_tour.js)
- [addons/pos_restaurant/static/tests/tours/ticket_screen_tour.js](addons/pos_restaurant/static/tests/tours/ticket_screen_tour.js)
- [addons/pos_restaurant/static/tests/unit/components/control_buttons.test.js](addons/pos_restaurant/static/tests/unit/components/control_buttons.test.js)
- [addons/pos_restaurant/static/tests/unit/components/floor_screen.test.js](addons/pos_restaurant/static/tests/unit/components/floor_screen.test.js)
- [addons/pos_restaurant/static/tests/unit/components/popup/order_details_dialog.test.js](addons/pos_restaurant/static/tests/unit/components/popup/order_details_dialog.test.js)
- [addons/pos_restaurant/static/tests/unit/components/product_screen.test.js](addons/pos_restaurant/static/tests/unit/components/product_screen.test.js)
- [addons/pos_restaurant/static/tests/unit/services/pos_service.test.js](addons/pos_restaurant/static/tests/unit/services/pos_service.test.js)
- [addons/pos_restaurant/tests/test_devices_synchronization.py](addons/pos_restaurant/tests/test_devices_synchronization.py)
- [addons/pos_restaurant/tests/test_frontend.py](addons/pos_restaurant/tests/test_frontend.py)
- [addons/pos_restaurant/tests/test_pos_restaurant_flow.py](addons/pos_restaurant/tests/test_pos_restaurant_flow.py)
- [addons/pos_restaurant/views/pos_restaurant_views.xml](addons/pos_restaurant/views/pos_restaurant_views.xml)
- [addons/pos_sale_loyalty/static/src/overrides/components/control_buttons/control_buttons.js](addons/pos_sale_loyalty/static/src/overrides/components/control_buttons/control_buttons.js)
- [addons/pos_sale_loyalty/static/src/overrides/models/pos_store.js](addons/pos_sale_loyalty/static/src/overrides/models/pos_store.js)
- [addons/pos_self_order/__manifest__.py](addons/pos_self_order/__manifest__.py)
- [addons/pos_self_order/receipt/pos_order_change_receipt.xml](addons/pos_self_order/receipt/pos_order_change_receipt.xml)
- [addons/pos_self_order/receipt/pos_order_receipt.py](addons/pos_self_order/receipt/pos_order_receipt.py)
- [addons/pos_self_order/static/src/app/components/language_popup/language_popup.xml](addons/pos_self_order/static/src/app/components/language_popup/language_popup.xml)
- [addons/pos_self_order/static/src/app/components/pills_selection_popup/pills_selection_popup.js](addons/pos_self_order/static/src/app/components/pills_selection_popup/pills_selection_popup.js)
- [addons/pos_self_order/static/src/app/components/pills_selection_popup/pills_selection_popup.xml](addons/pos_self_order/static/src/app/components/pills_selection_popup/pills_selection_popup.xml)
- [addons/pos_self_order/static/src/app/components/preset_info_popup/preset_info_popup.js](addons/pos_self_order/static/src/app/components/preset_info_popup/preset_info_popup.js)
- [addons/pos_self_order/static/src/app/components/preset_info_popup/preset_info_popup.xml](addons/pos_self_order/static/src/app/components/preset_info_popup/preset_info_popup.xml)
- [addons/pos_self_order/static/src/app/models/pos_order.js](addons/pos_self_order/static/src/app/models/pos_order.js)
- [addons/pos_self_order/static/src/app/models/pos_order_line.js](addons/pos_self_order/static/src/app/models/pos_order_line.js)
- [addons/pos_self_order/static/src/app/models/pos_preset.js](addons/pos_self_order/static/src/app/models/pos_preset.js)
- [addons/pos_self_order/static/src/app/pages/cart_page/cart_page.js](addons/pos_self_order/static/src/app/pages/cart_page/cart_page.js)
- [addons/pos_self_order/static/src/app/pages/eating_location_page/eating_location_page.js](addons/pos_self_order/static/src/app/pages/eating_location_page/eating_location_page.js)
- [addons/pos_self_order/static/src/app/pages/eating_location_page/eating_location_page.xml](addons/pos_self_order/static/src/app/pages/eating_location_page/eating_location_page.xml)
- [addons/pos_self_order/static/src/app/services/self_order_service.js](addons/pos_self_order/static/src/app/services/self_order_service.js)
- [addons/pos_self_order/static/src/overrides/utils/printer/generate_printer_data.js](addons/pos_self_order/static/src/overrides/utils/printer/generate_printer_data.js)
- [addons/pos_self_order/static/tests/tours/self_order_preset_tour.js](addons/pos_self_order/static/tests/tours/self_order_preset_tour.js)
- [addons/pos_self_order/static/tests/tours/utils/cart_page_util.js](addons/pos_self_order/static/tests/tours/utils/cart_page_util.js)
- [addons/pos_self_order/static/tests/tours/utils/common.js](addons/pos_self_order/static/tests/tours/utils/common.js)
- [addons/pos_self_order/static/tests/unit/data/res_country.data.js](addons/pos_self_order/static/tests/unit/data/res_country.data.js)
- [addons/pos_self_order/static/tests/unit/pages/cart_page.test.js](addons/pos_self_order/static/tests/unit/pages/cart_page.test.js)
- [addons/pos_self_order/static/tests/unit/pages/product_page.test.js](addons/pos_self_order/static/tests/unit/pages/product_page.test.js)
- [addons/pos_self_order/static/tests/unit/scenario/pos_self_order_flow.test.js](addons/pos_self_order/static/tests/unit/scenario/pos_self_order_flow.test.js)
- [addons/pos_self_order/static/tests/unit/services/preparation_receipt.test.js](addons/pos_self_order/static/tests/unit/services/preparation_receipt.test.js)
- [addons/pos_self_order/static/tests/unit/services/self_order_service.test.js](addons/pos_self_order/static/tests/unit/services/self_order_service.test.js)
- [addons/pos_self_order/static/tests/unit/ui_utils.js](addons/pos_self_order/static/tests/unit/ui_utils.js)
- [addons/pos_self_order/static/tests/unit/utils.js](addons/pos_self_order/static/tests/unit/utils.js)
- [addons/pos_self_order/tests/test_self_order_common.py](addons/pos_self_order/tests/test_self_order_common.py)
- [addons/pos_self_order/tests/test_self_order_preset.py](addons/pos_self_order/tests/test_self_order_preset.py)
- [addons/pos_self_order/tests/test_takeaway_preset_mail.py](addons/pos_self_order/tests/test_takeaway_preset_mail.py)
- [addons/pos_self_order_sms/__init__.py](addons/pos_self_order_sms/__init__.py)
- [addons/pos_self_order_sms/__manifest__.py](addons/pos_self_order_sms/__manifest__.py)
- [addons/pos_self_order_sms/data/preset_data.xml](addons/pos_self_order_sms/data/preset_data.xml)
- [addons/pos_self_order_sms/models/__init__.py](addons/pos_self_order_sms/models/__init__.py)
- [addons/pos_stock/models/__init__.py](addons/pos_stock/models/__init__.py)
- [addons/pos_stock/models/product_category.py](addons/pos_stock/models/product_category.py)
- [addons/pos_stock/models/product_removal.py](addons/pos_stock/models/product_removal.py)
- [addons/pos_stock/receipt/pos_order_receipt.xml](addons/pos_stock/receipt/pos_order_receipt.xml)
- [addons/pos_stock/static/src/app/services/pos_store.js](addons/pos_stock/static/src/app/services/pos_store.js)
- [addons/pos_stock/static/tests/pos/tours/barcode_scanning_tour.js](addons/pos_stock/static/tests/pos/tours/barcode_scanning_tour.js)
- [addons/pos_stock/static/tests/pos/tours/product_screen_tour.js](addons/pos_stock/static/tests/pos/tours/product_screen_tour.js)
- [addons/pos_stock/tests/test_frontend.py](addons/pos_stock/tests/test_frontend.py)
- [addons/web/static/src/libs/bootstrap.js](addons/web/static/src/libs/bootstrap.js)
- [addons/web/static/tests/libs/bootstrap.test.js](addons/web/static/tests/libs/bootstrap.test.js)

</details>



## Purpose and Scope

This document provides a detailed technical description of the frontend of Odoo's Point of Sale (POS) system. It covers the core frontend state management via the `PosStore` service, order lifecycle control, screen and popup components, extensions introduced by the Restaurant module, the Self-Order service for kiosks/mobiles, loyalty program integration, and mechanisms for data synchronization with the backend.

The frontend is a single-page reactive application built using OWL (Odoo Web Library) that communicates with backend services primarily through `pos_data` and RPC calls. The document references code entities and emphasizes critical implementation details, data flow, and key functions/classes.

---

## Architecture Overview

The POS frontend architecture is centered around a reactive state container called `PosStore`. It manages the order data, navigation between screens, interaction with plugins, and synchronization with backend data sources.

### Mapping System Concepts to Code Entities

```mermaid
graph TB
    subgraph "POS Frontend Core"
        PosStore["class PosStore<br/>(static/src/app/services/pos_store.js)"]
        PosOrder["class PosOrder<br/>(static/src/app/models/pos_order.js)"]
        PosOrderLine["class PosOrderLine<br/>(models/pos_order_line.py)"]
        Router["PosRouterPlugin (plugin)<br/>(static/src/app/plugins/pos_router_plugin.js)"]
        DataPlugin["PosDataPlugin (plugin)<br/>(static/src/app/plugins/pos_data_plugin.js)"]
        TicketPrinter["PosTicketPrinterPlugin (plugin)<br/>(static/src/app/plugins/pos_ticket_printer_plugin.js)"]
        AlertPlugin["PosAlertPlugin (plugin)<br/>(static/src/app/plugins/pos_alert_plugin.js)"]
    end

    subgraph "POS Screens"
        ProductScreen["ProductScreen<br/>(static/src/app/screens/product_screen/product_screen.js)"]
        PaymentScreen["PaymentScreen<br/>(static/src/app/screens/payment_screen/payment_screen.js)"]
        TicketScreen["TicketScreen<br/>(static/src/app/screens/ticket_screen/ticket_screen.js)"]
        PartnerListScreen["PartnerList<br/>(static/src/app/screens/partner_list/partner_list.js)"]
    end

    subgraph "Restaurant Extensions"
        PosStorePatch["PosStore Patch for pos_restaurant<br/>(pos_restaurant/static/src/app/services/pos_store.js)"]
        FloorScreen["FloorScreen<br/>(pos_restaurant/static/src/app/screens/floor_screen/floor_screen.js)"]
        TableModel["restaurant.table (model)"]
        FloorModel["restaurant.floor (model)"]
    end

    subgraph "Self-Order Service"
        SelfOrder["class SelfOrder<br/>(pos_self_order/static/src/app/services/self_order_service.js)"]
        SelfOrderPages["Self-Order Pages & Popups"]
    end

    PosStore --> PosOrder
    PosOrder --> PosOrderLine
    PosStore --> Router
    PosStore --> DataPlugin
    PosStore --> TicketPrinter
    PosStore --> AlertPlugin

    PosStore --> ProductScreen
    ProductScreen --> PaymentScreen
    ProductScreen --> TicketScreen
    PosStore --> PartnerListScreen

    PosStorePatch -.extends.-> PosStore
    PosStorePatch --> FloorScreen
    FloorScreen --> TableModel
    FloorScreen --> FloorModel

    SelfOrder ..> PosStore : shares partial logic
```

**Sources:**  
- `addons/point_of_sale/static/src/app/services/pos_store.js:1-151`  
- `addons/point_of_sale/static/src/app/models/pos_order.js:1-214`  
- `addons/pos_restaurant/static/src/app/services/pos_store.js:1-179`  
- `addons/pos_self_order/static/src/app/services/self_order_service.js:1-159`

---

## PosStore Service

### Overview

`PosStore` is the centralized reactive state service managing all point of sale frontend state and logic [addons/point_of_sale/static/src/app/services/pos_store.js:68-151](). It is built on OWL's reactive system and proxies all of its properties for efficient UI updates.

### Key Features and Implementation Details

| Feature                                | Implementation & Details                                                                                                                 |
|--------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------|
| **Reactive Data Store**               | Manages POS data models via `this.data` (instance of `PosDataPlugin`), including orders, products, partners, etc.                       |
| **Order Management**                  | Tracks current order (`selectedOrderUuid`), manages order creation, deletion, synchronization, and persistence with backend.             |
| **Pending Orders Tracking**           | Uses sets `pendingOrder.write`, `.delete`, `.create` to track unsynced entity IDs, ensuring consistent backend sync.                    |
| **Navigation & Routing**              | Integrates with `PosRouterPlugin` (`this.router`) to manage screen transitions, URL parameter handling, and back navigation.             |
| **Concurrency Control**               | Employs a `Mutex` (`this.pushOrderMutex`) to serialize push order operations, avoiding race conditions during order synchronization.   |
| **Plugins Integration**               | Utilizes plugins like `PosDataPlugin`, `PosTicketPrinterPlugin`, `PosAlertPlugin`, and OWL service dependencies for barcode, UI, dialog, etc. |
| **Customer Display QRs & Notifications** | Generates QR codes for customer display terminals and shows alerts/notifications using integrated dialogs and alert plugins.           |

### Lifecycle

- The constructor initializes the service and proxies its reactive properties.
- `setup()` asynchronously receives environment and service dependencies, initializes plugins and state.
- Registers pop state callback to handle browser back navigation.
- Maintains internal maps from order names (UUID-based) to backend database IDs.
- Exposes methods to manage orders, screens navigation, and synchronization.

```mermaid
flowchart LR
    Start["constructor"] --> Setup["async setup(env, services)"]
    Setup --> InitPlugins["Initialize plugins\n(PosData, TicketPrinter, Alert)"]
    InitPlugins --> BindRouter["Setup popState Callback\nfor routing"]
    BindRouter --> InitState["Initialize state:\nselectedOrderUuid,\npendingOrder sets"]
    InitState --> Ready["Ready to manage orders & sync"]
    Ready --> OrderOps["Order management\nCRUD, sync"]
    Ready --> Navigation["Screen navigation via Router"]
```

**Sources:** [addons/point_of_sale/static/src/app/services/pos_store.js:68-151]()

---

## Order Management and Persistence

### PosOrder Model

- `PosOrder` class extends `PosOrderAccounting` and models frontend order data, containing reactive attributes and UI state [addons/point_of_sale/static/src/app/models/pos_order.js:8-214]().
- Has fields like `name`, `state` ('draft', 'paid', etc.), `nb_print`, `to_invoice`, and notes.
- Manages frontend-only UI state for selection, refund mappings, and screen-specific data.
- Includes methods to format preset times, check if the order is a refund, if invoice creation is pending, and currency-related computations.
- Tracks whether the order and lines are synced or unsynced to the server.

### Order UI State

- The order maintains an `uiState` object to store selection states like `selected_orderline_uuid`, flags (e.g. `booked`), and other UI-specific information.

### IndexedDB and Synchronization

- Orders are persisted locally in IndexedDB to allow offline use and page refresh survival.
- The POS frontend tracks local changes in collections (`pendingOrder.write`, `.delete`, `.create`) and pushes them to the server for synchronization with a debounced mechanism.
- A map `validated_orders_name_server_id_map` ties temporary frontend UUIDs to persistent server identifiers.

```mermaid
graph LR
    IndexedDB["IndexedDB (local storage)"]
    PendingOrders["Pending Orders\n(write, create, delete sets)"]
    OrderSync["syncAllOrdersDebounced()"]
    Server["Backend RPC"]
    ValidatedNamesMap["validated_orders_name_server_id_map"]
    PosOrder["PosOrder Model"]
    
    PosOrder -.writes-> IndexedDB
    PendingOrders --> OrderSync
    OrderSync --> Server
    Server --> ValidatedNamesMap
    ValidatedNamesMap --> PosOrder
```

**Sources:**  
- `addons/point_of_sale/static/src/app/models/pos_order.js:44-162`  
- `addons/point_of_sale/static/src/app/services/pos_store.js:130-151`  

---

## Product, Payment and Ticket Screens; Popups

- **ProductScreen** manages product browsing, filtering by category, and adding products to orders.
- **TicketScreen** is responsible for displaying orders and their lines, managing line selection, refunds, tip inputs, and various UI elements like progress bars and filters.
- **PaymentScreen** handles payment lines, validation, and modal dialogs for payment methods.
- Multiple popup components exist, such as `NumberPopup`, `OrderDetailsDialog`, `ProductConfiguratorPopup`, and `SelectionPopup` for user input and configurations.

These screens interact tightly with the `PosStore` state and use plugins like `PosNumberBufferPlugin` for numeric input buffering and `PosTicketPrinterPlugin` for managing printing jobs.

**Sources:**  
- `addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.js:1-172`  
- `addons/point_of_sale/static/src/app/services/pos_store.js:25-151` (imports of popups)

---

## Restaurant Module Extensions

The `pos_restaurant` module patches `PosStore` to introduce restaurant-specific functionality and UI flows [addons/pos_restaurant/static/src/app/services/pos_store.js:13-179]().

### Key Additions

- **Default Page**: Overrides `defaultPage` property to show a floor plan (`FloorScreen`) if restaurant mode is enabled and configured to start on "tables" screen.
- **Open Orders**: Modifies logic for the currently open order to prefer a draft direct sale order if restaurant mode is active.
- **Customer Count Management**: Supports setting the guest count for orders with UI dialogs; removes orders if customer count is zero and order empty.
- **Order Preparation & Printing**: Handles sending orders to kitchen printers, updating preparation status, and notifying the frontend.
- **Course Management**: Manages course firing logic for restaurant orders, marking courses as "fired" and controlling printing of course tickets.
- **Table and Floating Orders**: Supports handling floating orders (orders without fixed table) with temporary names and syncing logic to keep multiple devices in sync.

```mermaid
graph TD
    PosStorePatch["Patched PosStore\n(pos_restaurant patch)"] --> FloorScreen
    FloorScreen --> TableModel["restaurant.table (model)"]
    FloorScreen --> FloorModel["restaurant.floor (model)"]
    
    PosStorePatch -->|Overrides| defaultPage
    PosStorePatch -->|Overrides| openOrder
    PosStorePatch -->|Adds| setCustomerCount
    PosStorePatch -->|Adds| sendOrderInPreparation
    PosStorePatch -->|Manages| CourseFiring
```

**Sources:** [addons/pos_restaurant/static/src/app/services/pos_store.js:13-179]()

---

## Self-Order Service

The Self-Order service supports kiosks and mobile client-style POS interfaces, providing a customer-facing ordering experience [addons/pos_self_order/static/src/app/services/self_order_service.js:30-159]().

### Features and Workflow

- **Reactive Service**: Class `SelfOrder` extends `Reactive` from OWL, manages its own reactive state and acts as a specialized counterpart of `PosStore`.
- **Initialization Modes**: Initializes differently depending on configuration; kiosk mode for full kiosks, or mobile data mode for mobile self-ordering.
- **Real-time Connections**: Uses WebSocket listeners connected via `PosDataPlugin` to detect session changes, order updates, snooze changes, product changes, and payment status updates.
- **Barcode Handling**: Listens for barcode scans and integrates scanned items quickly into the order.
- **Payment and Printer Status**: Manages payment success/failure notifications and receipt printing, supporting direct IP Epson printers.
- **UI Components**: Employs popup dialogs for user inputs, confirmation, notifications, and error handling.

```mermaid
flowchart LR
    SelfOrder["SelfOrder service"] --> PosDataPlugin
    SelfOrder --> BarcodeService
    SelfOrder --> DialogService
    SelfOrder --> NotificationService
    SelfOrder --> PrinterService
    SelfOrder -- WebSocket Events --> OrderUpdates
    SelfOrder -- WebSocket Events --> ProductUpdates
    SelfOrder -- WebSocket Events --> PaymentStatus
```

**Sources:** [addons/pos_self_order/static/src/app/services/self_order_service.js:1-159]()

---

## Loyalty Integration

The `pos_loyalty` module augments the POS frontend with loyalty programs, coupons, and gift card features.

### Implementation Highlights

- **Dynamic Program Updates**: `PosStore` is patched to refresh loyalty programs and points upon order changes or partner selection [addons/pos_loyalty/static/src/app/services/pos_store.js:28-166]().
- **Reward Types**: Supports automatic discounts, percentage discounts on specific products, coupon program discounts, and free products.
- **Coupon Generation and Management**: Programs generate coupons with unique codes that are consumed during POS transactions.
- **Testing**: Extensive frontend tour tests simulate scenarios verifying coupon usage, reward application, and promo programs [addons/pos_loyalty/tests/test_frontend.py:15-166]().

```mermaid
graph LR
    PosStore --> LoyaltyPatch["PosStore Loyalty Patch"]
    LoyaltyPatch --> LoyaltyPrograms["loyalty.program model"]
    LoyaltyPatch --> Coupons
    Coupons --> PosOrder
    LoyaltyPatch --> RewardsApplied["Reactive reward calculation"]
```

**Sources:**  
- `addons/pos_loyalty/static/src/app/services/pos_store.js:1-166`  
- `addons/pos_loyalty/tests/test_frontend.py:15-166`  

---

## Data Synchronization and Concurrency

### Devices Synchronization

The POS frontend synchronizes orders and other data with multiple devices and backend instances using coordinated mechanisms. The `DevicesSynchronisation` utility merges orders that share tables or sessions, ensuring consistency across terminals [addons/pos_restaurant/static/tests/unit/services/pos_service.test.js:84-140]().

### Debounced Sync

- To avoid excessive RPC calls, syncing calls are debounced.
- The mutex (`pushOrderMutex`) prevents concurrent pushes.
- The system converts order data for backend consumption, processes return mapping, and publishes state updates.

**Sources:**  
- `addons/point_of_sale/static/src/app/services/pos_store.js:110-151`  
- `addons/pos_restaurant/static/tests/unit/services/pos_service.test.js:14-142`  

---

## Testing Infrastructure

POS frontend functionality is comprehensively tested via:

- **Python HttpCase Tests:** Simulate UI interactions using browser automation and tour scripts [addons/point_of_sale/tests/test_frontend.py:51-53]()  
- **JavaScript Tours:** Automate sequences on UI like product selection, numpad usage, payment, and ticket issuance [addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js:22-122]()  
- **Restaurant Sync Tours:** Validate multi-device synchronization and table workflow in the restaurant module [addons/pos_restaurant/static/tests/tours/pos_restaurant_tour.js:28-139]()  
- **Loyalty Tests:** Verify reward lifecycle, coupon usage, and program application correctness [addons/pos_loyalty/tests/test_frontend.py:15-166]()  

---

# Summary Table: Key POS Frontend Classes and Files

| Concept                       | Code Symbol                          | File Path                                               | Lines (approx.)    | Description                            |
|------------------------------|------------------------------------|---------------------------------------------------------|-------------------|------------------------------------|
| Main POS State Store          | `PosStore`                         | `addons/point_of_sale/static/src/app/services/pos_store.js`         | 1-151             | Central frontend state and logic    |
| POS Order Model              | `PosOrder`                        | `addons/point_of_sale/static/src/app/models/pos_order.js`                  | 1-214             | Frontend order model with UI state  |
| POS Order Line Model         | `pos.order.line` (Odoo model)     | `addons/point_of_sale/models/pos_order_line.py`                 | 1-136             | Database order line model           |
| Restaurant Extensions         | Patched `PosStore`                | `addons/pos_restaurant/static/src/app/services/pos_store.js`            | 13-179            | Restaurant-specific alterations     |
| Self-Order Networking         | `SelfOrder`                      | `addons/pos_self_order/static/src/app/services/self_order_service.js`    | 1-159             | Reactive service for self-order UI  |
| Ticket and Product Screens    | `TicketScreen`, `ProductScreen`   | `addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.js`  | 1-172             | UI views for ordering & payment     |
| Loyalty Integration           | Patched `PosStore`, tests         | `addons/pos_loyalty/static/src/app/services/pos_store.js`, `tests/test_frontend.py` | 1-166; 1-166       | Loyalty programs & coupon handling  |

---

This page provides a thorough understanding of the POS frontend internals, including state management, UI flows, modular extensions for restaurants and kiosks, loyalty integration, and synchronization protocols.

# End of Document

---

**Sources:**

- addons/point_of_sale/static/src/app/services/pos_store.js:1-151  
- addons/point_of_sale/static/src/app/models/pos_order.js:1-214  
- addons/pos_restaurant/static/src/app/services/pos_store.js:13-179  
- addons/pos_self_order/static/src/app/services/self_order_service.js:1-159  
- addons/point_of_sale/static/src/app/screens/ticket_screen/ticket_screen.js:1-172  
- addons/point_of_sale/models/pos_order_line.py:1-136  
- addons/pos_loyalty/static/src/app/services/pos_store.js:1-166  
- addons/pos_loyalty/tests/test_frontend.py:15-166  
- addons/pos_restaurant/static/tests/unit/services/pos_service.test.js:14-142  
- addons/point_of_sale/tests/test_frontend.py:51-53  
- addons/point_of_sale/static/tests/pos/tours/product_screen_tour.js:22-122  
- addons/pos_restaurant/static/tests/tours/pos_restaurant_tour.js:28-139

---

