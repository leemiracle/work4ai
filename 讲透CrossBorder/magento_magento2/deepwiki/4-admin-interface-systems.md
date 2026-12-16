<!-- source: DeepWiki mcp.deepwiki.com · repo magento/magento2 · page 4 Admin Interface Systems · fetched 2026-11-17 -->

# Admin Interface Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/code/Magento/Backend/Block/Store/Switcher.php](app/code/Magento/Backend/Block/Store/Switcher.php)
- [app/code/Magento/Backend/Model/Session/Quote.php](app/code/Magento/Backend/Model/Session/Quote.php)
- [app/code/Magento/Backend/Test/Mftf/ActionGroup/AdminClearGridFiltersActionGroup.xml](app/code/Magento/Backend/Test/Mftf/ActionGroup/AdminClearGridFiltersActionGroup.xml)
- [app/code/Magento/Backend/Test/Unit/Block/Store/SwitcherTest.php](app/code/Magento/Backend/Test/Unit/Block/Store/SwitcherTest.php)
- [app/code/Magento/Bundle/Model/Product/SingleChoiceProvider.php](app/code/Magento/Bundle/Model/Product/SingleChoiceProvider.php)
- [app/code/Magento/Bundle/Plugin/Catalog/Model/Product/Type/AbstractType.php](app/code/Magento/Bundle/Plugin/Catalog/Model/Product/Type/AbstractType.php)
- [app/code/Magento/Catalog/Model/Category/Attribute/Source/Sortby.php](app/code/Magento/Catalog/Model/Category/Attribute/Source/Sortby.php)
- [app/code/Magento/Catalog/Model/Category/DataProvider.php](app/code/Magento/Catalog/Model/Category/DataProvider.php)
- [app/code/Magento/Catalog/Model/Category/Image.php](app/code/Magento/Catalog/Model/Category/Image.php)
- [app/code/Magento/Catalog/Setup/Patch/Data/UpdateProductUrlKey.php](app/code/Magento/Catalog/Setup/Patch/Data/UpdateProductUrlKey.php)
- [app/code/Magento/Catalog/Test/Mftf/ActionGroup/DisableProductLabelActionGroup.xml](app/code/Magento/Catalog/Test/Mftf/ActionGroup/DisableProductLabelActionGroup.xml)
- [app/code/Magento/Catalog/Test/Mftf/Test/AdminDisableProductOnChangingAttributeSetTest.xml](app/code/Magento/Catalog/Test/Mftf/Test/AdminDisableProductOnChangingAttributeSetTest.xml)
- [app/code/Magento/Catalog/Test/Unit/Model/Category/DataProviderTest.php](app/code/Magento/Catalog/Test/Unit/Model/Category/DataProviderTest.php)
- [app/code/Magento/Catalog/Test/Unit/Model/Category/ImageTest.php](app/code/Magento/Catalog/Test/Unit/Model/Category/ImageTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/AttributeSetTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/AttributeSetTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/AttributesTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/AttributesTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/CategoriesTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/CategoriesTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/CurrencySymbolProviderTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/CurrencySymbolProviderTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/EavTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/EavTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/GeneralTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/GeneralTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/ScheduleDesignUpdateTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/ScheduleDesignUpdateTest.php)
- [app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/WebsitesTest.php](app/code/Magento/Catalog/Test/Unit/Ui/DataProvider/Product/Form/Modifier/WebsitesTest.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/AdvancedPricing.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/AdvancedPricing.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/AttributeSet.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/AttributeSet.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Categories.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Categories.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/CurrencySymbolProvider.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/CurrencySymbolProvider.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav/CompositeConfigProcessor.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav/CompositeConfigProcessor.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav/WysiwygConfigDataProcessor.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav/WysiwygConfigDataProcessor.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav/WysiwygConfigDataProcessorInterface.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav/WysiwygConfigDataProcessorInterface.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/General.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/General.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/ScheduleDesignUpdate.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/ScheduleDesignUpdate.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/TierPrice.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/TierPrice.php)
- [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Websites.php](app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Websites.php)
- [app/code/Magento/Catalog/ViewModel/Category/Image.php](app/code/Magento/Catalog/ViewModel/Category/Image.php)
- [app/code/Magento/Catalog/ViewModel/Category/Output.php](app/code/Magento/Catalog/ViewModel/Category/Output.php)
- [app/code/Magento/Catalog/ViewModel/Product/OptionsData.php](app/code/Magento/Catalog/ViewModel/Product/OptionsData.php)
- [app/code/Magento/Catalog/view/adminhtml/ui_component/category_form.xml](app/code/Magento/Catalog/view/adminhtml/ui_component/category_form.xml)
- [app/code/Magento/Catalog/view/adminhtml/web/js/components/website-currency-symbol.js](app/code/Magento/Catalog/view/adminhtml/web/js/components/website-currency-symbol.js)
- [app/code/Magento/Catalog/view/frontend/layout/catalog_category_view.xml](app/code/Magento/Catalog/view/frontend/layout/catalog_category_view.xml)
- [app/code/Magento/Catalog/view/frontend/templates/category/image.phtml](app/code/Magento/Catalog/view/frontend/templates/category/image.phtml)
- [app/code/Magento/CatalogRule/view/adminhtml/ui_component/catalog_rule_form.xml](app/code/Magento/CatalogRule/view/adminhtml/ui_component/catalog_rule_form.xml)
- [app/code/Magento/CatalogUrlRewrite/Ui/DataProvider/Product/Form/Modifier/ProductUrlRewrite.php](app/code/Magento/CatalogUrlRewrite/Ui/DataProvider/Product/Form/Modifier/ProductUrlRewrite.php)
- [app/code/Magento/Checkout/view/frontend/web/js/action/select-billing-address.js](app/code/Magento/Checkout/view/frontend/web/js/action/select-billing-address.js)
- [app/code/Magento/Checkout/view/frontend/web/js/action/set-billing-address.js](app/code/Magento/Checkout/view/frontend/web/js/action/set-billing-address.js)
- [app/code/Magento/Cms/view/adminhtml/ui_component/cms_block_form.xml](app/code/Magento/Cms/view/adminhtml/ui_component/cms_block_form.xml)
- [app/code/Magento/Cms/view/adminhtml/ui_component/cms_page_form.xml](app/code/Magento/Cms/view/adminhtml/ui_component/cms_page_form.xml)
- [app/code/Magento/ConfigurableProduct/Block/Adminhtml/Product/Edit/Tab/Variations/Config/Matrix.php](app/code/Magento/ConfigurableProduct/Block/Adminhtml/Product/Edit/Tab/Variations/Config/Matrix.php)
- [app/code/Magento/ConfigurableProduct/Test/Unit/Block/Adminhtml/Product/Edit/Tab/Variations/Config/MatrixTest.php](app/code/Magento/ConfigurableProduct/Test/Unit/Block/Adminhtml/Product/Edit/Tab/Variations/Config/MatrixTest.php)
- [app/code/Magento/ConfigurableProduct/Test/Unit/Ui/DataProvider/Product/Form/Modifier/Data/AssociatedProductsTest.php](app/code/Magento/ConfigurableProduct/Test/Unit/Ui/DataProvider/Product/Form/Modifier/Data/AssociatedProductsTest.php)
- [app/code/Magento/ConfigurableProduct/Ui/DataProvider/Product/Form/Modifier/Composite.php](app/code/Magento/ConfigurableProduct/Ui/DataProvider/Product/Form/Modifier/Composite.php)
- [app/code/Magento/ConfigurableProduct/Ui/DataProvider/Product/Form/Modifier/Data/AssociatedProducts.php](app/code/Magento/ConfigurableProduct/Ui/DataProvider/Product/Form/Modifier/Data/AssociatedProducts.php)
- [app/code/Magento/ConfigurableProduct/view/adminhtml/templates/catalog/product/edit/super/wizard.phtml](app/code/Magento/ConfigurableProduct/view/adminhtml/templates/catalog/product/edit/super/wizard.phtml)
- [app/code/Magento/Customer/Model/Metadata/AttributeMetadataHydrator.php](app/code/Magento/Customer/Model/Metadata/AttributeMetadataHydrator.php)
- [app/code/Magento/Customer/Test/Unit/Model/Metadata/AttributeMetadataHydratorTest.php](app/code/Magento/Customer/Test/Unit/Model/Metadata/AttributeMetadataHydratorTest.php)
- [app/code/Magento/GiftMessage/Ui/DataProvider/Product/Modifier/GiftMessage.php](app/code/Magento/GiftMessage/Ui/DataProvider/Product/Modifier/GiftMessage.php)
- [app/code/Magento/MediaGalleryUi/Test/Unit/Model/UploadImageTest.php](app/code/Magento/MediaGalleryUi/Test/Unit/Model/UploadImageTest.php)
- [app/code/Magento/Quote/Api/CartManagementInterface.php](app/code/Magento/Quote/Api/CartManagementInterface.php)
- [app/code/Magento/Quote/Model/QuoteManagement.php](app/code/Magento/Quote/Model/QuoteManagement.php)
- [app/code/Magento/Quote/Model/ShippingAddressAssignment.php](app/code/Magento/Quote/Model/ShippingAddressAssignment.php)
- [app/code/Magento/Quote/Plugin/SendOrderNotification.php](app/code/Magento/Quote/Plugin/SendOrderNotification.php)
- [app/code/Magento/Quote/Test/Unit/Model/QuoteManagementTest.php](app/code/Magento/Quote/Test/Unit/Model/QuoteManagementTest.php)
- [app/code/Magento/Quote/Test/Unit/Plugin/SendOrderNotificationTest.php](app/code/Magento/Quote/Test/Unit/Plugin/SendOrderNotificationTest.php)
- [app/code/Magento/Quote/etc/adminhtml/di.xml](app/code/Magento/Quote/etc/adminhtml/di.xml)
- [app/code/Magento/Sales/Block/Adminhtml/Order/Create/Form/Account.php](app/code/Magento/Sales/Block/Adminhtml/Order/Create/Form/Account.php)
- [app/code/Magento/Sales/Model/AdminOrder/Create.php](app/code/Magento/Sales/Model/AdminOrder/Create.php)
- [app/code/Magento/Sales/Test/Unit/Model/AdminOrder/CreateTest.php](app/code/Magento/Sales/Test/Unit/Model/AdminOrder/CreateTest.php)
- [app/code/Magento/SalesRule/Model/OrderEditUsageOffset.php](app/code/Magento/SalesRule/Model/OrderEditUsageOffset.php)
- [app/code/Magento/SalesRule/Model/Utility.php](app/code/Magento/SalesRule/Model/Utility.php)
- [app/code/Magento/SalesRule/Model/ValidateCoupon.php](app/code/Magento/SalesRule/Model/ValidateCoupon.php)
- [app/code/Magento/SalesRule/Model/ValidateCouponCode.php](app/code/Magento/SalesRule/Model/ValidateCouponCode.php)
- [app/code/Magento/SalesRule/Test/Unit/Model/OrderEditUsageOffsetTest.php](app/code/Magento/SalesRule/Test/Unit/Model/OrderEditUsageOffsetTest.php)
- [app/code/Magento/SalesRule/Test/Unit/Model/UtilityTest.php](app/code/Magento/SalesRule/Test/Unit/Model/UtilityTest.php)
- [app/code/Magento/SalesRule/view/adminhtml/ui_component/sales_rule_form.xml](app/code/Magento/SalesRule/view/adminhtml/ui_component/sales_rule_form.xml)
- [app/code/Magento/SalesRule/view/adminhtml/web/js/form/element/apply_to_shipping.js](app/code/Magento/SalesRule/view/adminhtml/web/js/form/element/apply_to_shipping.js)
- [app/code/Magento/Store/Ui/Component/Form/Field/StoreView.php](app/code/Magento/Store/Ui/Component/Form/Field/StoreView.php)
- [app/code/Magento/Ui/Component/Form/Element/Wysiwyg.php](app/code/Magento/Ui/Component/Form/Element/Wysiwyg.php)
- [app/code/Magento/Ui/view/base/web/js/form/components/button.js](app/code/Magento/Ui/view/base/web/js/form/components/button.js)
- [app/code/Magento/Ui/view/base/web/js/form/components/group.js](app/code/Magento/Ui/view/base/web/js/form/components/group.js)
- [app/code/Magento/Ui/view/base/web/templates/form/element/button.html](app/code/Magento/Ui/view/base/web/templates/form/element/button.html)
- [app/code/Magento/Ui/view/base/web/templates/form/element/helper/tooltip.html](app/code/Magento/Ui/view/base/web/templates/form/element/helper/tooltip.html)
- [dev/tests/integration/testsuite/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/_files/expected_categories.php](dev/tests/integration/testsuite/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/_files/expected_categories.php)
- [dev/tests/integration/testsuite/Magento/Customer/Model/Config/Source/Group/MultiselectTest.php](dev/tests/integration/testsuite/Magento/Customer/Model/Config/Source/Group/MultiselectTest.php)
- [dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_attribute_update.php](dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_attribute_update.php)
- [dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_attribute_update_rollback.php](dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_attribute_update_rollback.php)
- [dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_street_attribute.php](dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_street_attribute.php)
- [dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_street_attribute_rollback.php](dev/tests/integration/testsuite/Magento/Customer/_files/customer_address_street_attribute_rollback.php)
- [dev/tests/integration/testsuite/Magento/Sales/Block/Adminhtml/Order/Create/Form/AccountTest.php](dev/tests/integration/testsuite/Magento/Sales/Block/Adminhtml/Order/Create/Form/AccountTest.php)
- [dev/tests/integration/testsuite/Magento/Sales/Model/AdminOrder/CreateTest.php](dev/tests/integration/testsuite/Magento/Sales/Model/AdminOrder/CreateTest.php)
- [dev/tests/integration/testsuite/Magento/SalesRule/Model/CouponUsageLimitOrderEditTest.php](dev/tests/integration/testsuite/Magento/SalesRule/Model/CouponUsageLimitOrderEditTest.php)
- [dev/tests/js/jasmine/tests/app/code/Magento/Checkout/frontend/js/view/billing-address.test.js](dev/tests/js/jasmine/tests/app/code/Magento/Checkout/frontend/js/view/billing-address.test.js)

</details>



## Purpose and Scope

Admin Interface Systems encompass the backend components that enable store administrators to manage the e-commerce platform through the Magento Admin Panel. This document covers the infrastructure and key workflows for administrative operations, focusing on order creation, product attribute management, and the EAV-based UI component architecture.

For details on specific administrative subsystems, see:
- [Admin Order Creation Interface](#4.1) — Detailed look at the stateful backend session and order orchestration.
- [WYSIWYG Content Editor](#4.2) — Documentation of the TinyMCE-based editor and its plugin architecture.
- [Product Attribute and EAV Admin UI](#4.3) — Technical overview of the UI DataProvider modifier pipeline and EAV attribute forms.

---

## System Architecture Overview

The admin interface systems operate within the `adminhtml` area. The architecture utilizes a combination of traditional PHP-based session orchestration for complex workflows (like order creation) and modern UI Component-based architectures for data-intensive management (like product and category editing).

```mermaid
graph TB
    subgraph "Admin Area Architecture"
        UIComp["UI Components (XML + JS)"]
        DP["Data Providers & Modifiers"]
        Controllers["Admin Controllers"]
        BackendSession["Backend Session Management"]
    end
    
    subgraph "Core Admin Systems"
        OrderCreate["Admin Order Creation<br/>(Sales\Model\AdminOrder\Create)"]
        ProductForm["Product/Category Forms<br/>(Catalog\Ui\DataProvider)"]
        ContentEditor["WYSIWYG Editor<br/>(Ui\Component\Form\Element\Wysiwyg)"]
    end

    UIComp --> DP
    DP --> ProductForm
    Controllers --> OrderCreate
    BackendSession --> OrderCreate
    ProductForm --> ContentEditor
```

**Sources:** [app/code/Magento/Sales/Model/AdminOrder/Create.php:37-38](), [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav.php:52-53]()

---

## Admin Order Creation Interface

The admin order creation system is orchestrated by `\Magento\Sales\Model\AdminOrder\Create`. Unlike the storefront checkout, it relies on a stateful `\Magento\Backend\Model\Session\Quote` to maintain the order context across multiple configuration steps in the admin panel.

### Key Capabilities
- **Initialization from Source:** Can initialize a quote from an existing order (reorder/edit), a customer's active cart, or a wishlist [app/code/Magento/Sales/Model/AdminOrder/Create.php:579-585]().
- **Sidebar Integration:** Allows administrators to move items between the current quote, the customer's permanent cart, and their wishlist via `moveQuoteItem()` [app/code/Magento/Sales/Model/AdminOrder/Create.php:884-890]().
- **Coupon Usage Offsets:** When editing an existing order, the system calculates `OrderEditUsageOffset` to ensure sales rules are applied correctly despite previous coupon usage [app/code/Magento/SalesRule/Model/Utility.php:106-109]().

For details, see [Admin Order Creation Interface](#4.1).

**Sources:** [app/code/Magento/Sales/Model/AdminOrder/Create.php:1-100](), [app/code/Magento/SalesRule/Model/Utility.php:103-131]()

---

## WYSIWYG Content Editor

Magento utilizes a TinyMCE-based editor for content management. The system is encapsulated in the `\Magento\Ui\Component\Form\Element\Wysiwyg` UI component, which handles the rendering and configuration of the editor within admin forms.

### Content Pipeline
- **Encoding/Decoding:** The system uses a pipeline to encode Magento-specific tags (widgets, variables) into placeholder images during editing and decode them back to markup for storage.
- **Config Processors:** The `\Magento\Catalog\Ui\DataProvider\Product\Form\Modifier\Eav\CompositeConfigProcessor` allows modules to inject custom TinyMCE settings and plugins dynamically [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav.php:204-206]().

For details, see [WYSIWYG Content Editor](#4.2).

**Sources:** [app/code/Magento/Ui/Component/Form/Element/Wysiwyg.php:1-50](), [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav.php:239-240]()

---

## Product Attribute and EAV Admin UI

Management of products and categories is driven by the UI Component framework. This system uses a "Modifier" pipeline to dynamically alter the form structure based on the EAV attribute set and product type.

### UI DataProvider Modifiers
The `\Magento\Catalog\Model\Category\DataProvider` and Product DataProvider use a `Pool` of modifiers to build the form metadata [app/code/Magento/Catalog/Model/Category/DataProvider.php:48-49]().

| Modifier | Role |
|----------|------|
| `Eav` | Dynamically adds fields based on the EAV attribute set [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav.php:52](). |
| `General` | Handles standard fields like Status and Weight [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/General.php:21](). |
| `Categories` | Manages the category tree selection and the "New Category" modal [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Categories.php:33](). |

### The Modifier Pipeline Logic
```mermaid
graph LR
    subgraph "Modifier Pipeline"
        BaseMeta["Base XML Metadata"]
        EavMod["Eav Modifier"]
        CatMod["Categories Modifier"]
        GenMod["General Modifier"]
    end

    subgraph "Result"
        FinalMeta["Final UI Component Meta"]
    end

    BaseMeta --> EavMod
    EavMod --> CatMod
    CatMod --> GenMod
    GenMod --> FinalMeta
```

For details, see [Product Attribute and EAV Admin UI](#4.3).

**Sources:** [app/code/Magento/Catalog/Model/Category/DataProvider.php:212-232](), [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/Eav.php:141-150](), [app/code/Magento/Catalog/Ui/DataProvider/Product/Form/Modifier/General.php:141-150]()

---

