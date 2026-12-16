<!-- source: DeepWiki mcp.deepwiki.com · repo magento/magento2 · page 1 Magento 2 Overview · fetched 2026-11-17 -->

# Magento 2 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)
- [.htaccess](.htaccess)
- [.htaccess.sample](.htaccess.sample)
- [README.md](README.md)
- [app/code/Magento/AdminNotification/Test/Mftf/Test/AdminSystemNotificationNavigateMenuTest.xml](app/code/Magento/AdminNotification/Test/Mftf/Test/AdminSystemNotificationNavigateMenuTest.xml)
- [app/code/Magento/Analytics/Model/ReportUrlProvider.php](app/code/Magento/Analytics/Model/ReportUrlProvider.php)
- [app/code/Magento/Analytics/Test/Mftf/ActionGroup/AdminOpenConfigGeneralAnalyticsPageActionGroup.xml](app/code/Magento/Analytics/Test/Mftf/ActionGroup/AdminOpenConfigGeneralAnalyticsPageActionGroup.xml)
- [app/code/Magento/Analytics/Test/Mftf/ActionGroup/AssertAdminAdvancedReportingPageUrlActionGroup.xml](app/code/Magento/Analytics/Test/Mftf/ActionGroup/AssertAdminAdvancedReportingPageUrlActionGroup.xml)
- [app/code/Magento/Analytics/Test/Mftf/Section/AdminAdvancedReportingSection.xml](app/code/Magento/Analytics/Test/Mftf/Section/AdminAdvancedReportingSection.xml)
- [app/code/Magento/Analytics/Test/Mftf/Test/AdminAdvancedReportingButtonTest.xml](app/code/Magento/Analytics/Test/Mftf/Test/AdminAdvancedReportingButtonTest.xml)
- [app/code/Magento/Analytics/Test/Mftf/Test/AdminAdvancedReportingNavigateMenuTest.xml](app/code/Magento/Analytics/Test/Mftf/Test/AdminAdvancedReportingNavigateMenuTest.xml)
- [app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationBlankIndustryTest.xml](app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationBlankIndustryTest.xml)
- [app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationEnableDisableAnalyticsTest.xml](app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationEnableDisableAnalyticsTest.xml)
- [app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationIndustryTest.xml](app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationIndustryTest.xml)
- [app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationPermissionTest.xml](app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationPermissionTest.xml)
- [app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationTimeToSendDataTest.xml](app/code/Magento/Analytics/Test/Mftf/Test/AdminConfigurationTimeToSendDataTest.xml)
- [app/code/Magento/Analytics/Test/Unit/Model/ReportUrlProviderTest.php](app/code/Magento/Analytics/Test/Unit/Model/ReportUrlProviderTest.php)
- [app/code/Magento/Analytics/etc/config.xml](app/code/Magento/Analytics/etc/config.xml)
- [app/code/Magento/Authorization/Model/Role.php](app/code/Magento/Authorization/Model/Role.php)
- [app/code/Magento/Backend/Block/System/Account/Edit/Form.php](app/code/Magento/Backend/Block/System/Account/Edit/Form.php)
- [app/code/Magento/Backend/Model/Auth/Session.php](app/code/Magento/Backend/Model/Auth/Session.php)
- [app/code/Magento/Backend/Test/Mftf/ActionGroup/AdminClickLogoActionGroup.xml](app/code/Magento/Backend/Test/Mftf/ActionGroup/AdminClickLogoActionGroup.xml)
- [app/code/Magento/Backend/Test/Mftf/ActionGroup/AdminNavigateMenuActionGroup.xml](app/code/Magento/Backend/Test/Mftf/ActionGroup/AdminNavigateMenuActionGroup.xml)
- [app/code/Magento/Backend/Test/Mftf/Section/AdminMenuSection.xml](app/code/Magento/Backend/Test/Mftf/Section/AdminMenuSection.xml)
- [app/code/Magento/Backend/Test/Mftf/Test/AdminContentScheduleNavigateMenuTest.xml](app/code/Magento/Backend/Test/Mftf/Test/AdminContentScheduleNavigateMenuTest.xml)
- [app/code/Magento/Backend/Test/Mftf/Test/AdminDashboardNavigateMenuTest.xml](app/code/Magento/Backend/Test/Mftf/Test/AdminDashboardNavigateMenuTest.xml)
- [app/code/Magento/Backend/Test/Mftf/Test/AdminStoresAllStoresNavigateMenuTest.xml](app/code/Magento/Backend/Test/Mftf/Test/AdminStoresAllStoresNavigateMenuTest.xml)
- [app/code/Magento/Backend/Test/Mftf/Test/AdminStoresConfigurationNavigateMenuTest.xml](app/code/Magento/Backend/Test/Mftf/Test/AdminStoresConfigurationNavigateMenuTest.xml)
- [app/code/Magento/Backend/Test/Mftf/Test/AdminSystemCacheManagementNavigateMenuTest.xml](app/code/Magento/Backend/Test/Mftf/Test/AdminSystemCacheManagementNavigateMenuTest.xml)
- [app/code/Magento/Backend/composer.json](app/code/Magento/Backend/composer.json)
- [app/code/Magento/Backend/view/adminhtml/templates/dashboard/chart.phtml](app/code/Magento/Backend/view/adminhtml/templates/dashboard/chart.phtml)
- [app/code/Magento/Backend/view/adminhtml/web/js/dashboard/chart.js](app/code/Magento/Backend/view/adminhtml/web/js/dashboard/chart.js)
- [app/code/Magento/Backup/README.md](app/code/Magento/Backup/README.md)
- [app/code/Magento/Captcha/composer.json](app/code/Magento/Captcha/composer.json)
- [app/code/Magento/Catalog/Test/Mftf/Test/AdminCatalogCategoriesNavigateMenuTest.xml](app/code/Magento/Catalog/Test/Mftf/Test/AdminCatalogCategoriesNavigateMenuTest.xml)
- [app/code/Magento/Catalog/Test/Mftf/Test/AdminCatalogProductsNavigateMenuTest.xml](app/code/Magento/Catalog/Test/Mftf/Test/AdminCatalogProductsNavigateMenuTest.xml)
- [app/code/Magento/Catalog/Test/Mftf/Test/AdminStoresAttributeSetNavigateMenuTest.xml](app/code/Magento/Catalog/Test/Mftf/Test/AdminStoresAttributeSetNavigateMenuTest.xml)
- [app/code/Magento/Catalog/Ui/Component/Listing/Columns/Thumbnail.php](app/code/Magento/Catalog/Ui/Component/Listing/Columns/Thumbnail.php)
- [app/code/Magento/CatalogUrlRewrite/Model/ObjectRegistry.php](app/code/Magento/CatalogUrlRewrite/Model/ObjectRegistry.php)
- [app/code/Magento/Cms/Test/Mftf/ActionGroup/AdminCloseContentMenuTabActionGroup.xml](app/code/Magento/Cms/Test/Mftf/ActionGroup/AdminCloseContentMenuTabActionGroup.xml)
- [app/code/Magento/Cms/Test/Mftf/ActionGroup/AdminOpenContentMenuTabActionGroup.xml](app/code/Magento/Cms/Test/Mftf/ActionGroup/AdminOpenContentMenuTabActionGroup.xml)
- [app/code/Magento/Cms/Test/Mftf/Test/AdminContentPagesNavigateMenuTest.xml](app/code/Magento/Cms/Test/Mftf/Test/AdminContentPagesNavigateMenuTest.xml)
- [app/code/Magento/Config/App/Config/Source/ConfigStructureSource.php](app/code/Magento/Config/App/Config/Source/ConfigStructureSource.php)
- [app/code/Magento/Config/App/Config/Source/ModularConfigSource.php](app/code/Magento/Config/App/Config/Source/ModularConfigSource.php)
- [app/code/Magento/Config/Test/Unit/App/Config/Source/ConfigStructureSourceTest.php](app/code/Magento/Config/Test/Unit/App/Config/Source/ConfigStructureSourceTest.php)
- [app/code/Magento/Config/Test/Unit/App/Config/Source/DumpConfigSourceAggregatedTest.php](app/code/Magento/Config/Test/Unit/App/Config/Source/DumpConfigSourceAggregatedTest.php)
- [app/code/Magento/Config/Test/Unit/App/Config/Source/EnvironmentConfigSourceTest.php](app/code/Magento/Config/Test/Unit/App/Config/Source/EnvironmentConfigSourceTest.php)
- [app/code/Magento/Config/Test/Unit/App/Config/Source/ModularConfigSourceTest.php](app/code/Magento/Config/Test/Unit/App/Config/Source/ModularConfigSourceTest.php)
- [app/code/Magento/Config/Test/Unit/Block/System/Config/DwstreeTest.php](app/code/Magento/Config/Test/Unit/Block/System/Config/DwstreeTest.php)
- [app/code/Magento/Config/Test/Unit/Block/System/Config/EditTest.php](app/code/Magento/Config/Test/Unit/Block/System/Config/EditTest.php)
- [app/code/Magento/Config/Test/Unit/Block/System/Config/Form/Field/FieldArray/AbstractTest.php](app/code/Magento/Config/Test/Unit/Block/System/Config/Form/Field/FieldArray/AbstractTest.php)
- [app/code/Magento/Config/Test/Unit/Model/Config/Structure/Element/Iterator/FieldTest.php](app/code/Magento/Config/Test/Unit/Model/Config/Structure/Element/Iterator/FieldTest.php)
- [app/code/Magento/Customer/Block/Adminhtml/Edit/Tab/View/Sales.php](app/code/Magento/Customer/Block/Adminhtml/Edit/Tab/View/Sales.php)
- [app/code/Magento/Customer/Model/Address/AbstractAddress.php](app/code/Magento/Customer/Model/Address/AbstractAddress.php)
- [app/code/Magento/Customer/Test/Unit/Model/Address/AbstractAddressTest.php](app/code/Magento/Customer/Test/Unit/Model/Address/AbstractAddressTest.php)
- [app/code/Magento/Elasticsearch/composer.json](app/code/Magento/Elasticsearch/composer.json)
- [app/code/Magento/GraphQl/composer.json](app/code/Magento/GraphQl/composer.json)
- [app/code/Magento/GraphQl/etc/module.xml](app/code/Magento/GraphQl/etc/module.xml)
- [app/code/Magento/InstantPurchase/PaymentMethodIntegration/IntegrationFactory.php](app/code/Magento/InstantPurchase/PaymentMethodIntegration/IntegrationFactory.php)
- [app/code/Magento/Integration/Block/Adminhtml/Integration/Edit/Tab/Info.php](app/code/Magento/Integration/Block/Adminhtml/Integration/Edit/Tab/Info.php)
- [app/code/Magento/Integration/Controller/Adminhtml/Integration.php](app/code/Magento/Integration/Controller/Adminhtml/Integration.php)
- [app/code/Magento/Integration/Controller/Adminhtml/Integration/Save.php](app/code/Magento/Integration/Controller/Adminhtml/Integration/Save.php)
- [app/code/Magento/Integration/i18n/en_US.csv](app/code/Magento/Integration/i18n/en_US.csv)
- [app/code/Magento/MediaGalleryUi/Test/Mftf/Test/AdminLeftNavigationMenuSubTitlesVisibleTest.xml](app/code/Magento/MediaGalleryUi/Test/Mftf/Test/AdminLeftNavigationMenuSubTitlesVisibleTest.xml)
- [app/code/Magento/Newsletter/view/frontend/email/subscr_confirm.html](app/code/Magento/Newsletter/view/frontend/email/subscr_confirm.html)
- [app/code/Magento/OrderCancellation/Block/Adminhtml/Form/Field/Reasons.php](app/code/Magento/OrderCancellation/Block/Adminhtml/Form/Field/Reasons.php)
- [app/code/Magento/OrderCancellation/Model/Config/Backend/Reasons.php](app/code/Magento/OrderCancellation/Model/Config/Backend/Reasons.php)
- [app/code/Magento/OrderCancellation/Model/Config/Config.php](app/code/Magento/OrderCancellation/Model/Config/Config.php)
- [app/code/Magento/OrderCancellation/README.md](app/code/Magento/OrderCancellation/README.md)
- [app/code/Magento/OrderCancellation/Test/Mftf/Page/AdminOrderCancellationConfigPage.xml](app/code/Magento/OrderCancellation/Test/Mftf/Page/AdminOrderCancellationConfigPage.xml)
- [app/code/Magento/OrderCancellation/Test/Mftf/Section/AdminOrderCancellationConfigSection.xml](app/code/Magento/OrderCancellation/Test/Mftf/Section/AdminOrderCancellationConfigSection.xml)
- [app/code/Magento/OrderCancellation/Test/Mftf/Test/AdminOrderCancellationConfigTest.xml](app/code/Magento/OrderCancellation/Test/Mftf/Test/AdminOrderCancellationConfigTest.xml)
- [app/code/Magento/OrderCancellation/Test/Mftf/Test/AdminOrderCancellationReasonsConfigCreateEditTest.xml](app/code/Magento/OrderCancellation/Test/Mftf/Test/AdminOrderCancellationReasonsConfigCreateEditTest.xml)
- [app/code/Magento/OrderCancellation/Test/Mftf/Test/AdminOrderCancellationReasonsConfigRemoveAllTest.xml](app/code/Magento/OrderCancellation/Test/Mftf/Test/AdminOrderCancellationReasonsConfigRemoveAllTest.xml)
- [app/code/Magento/OrderCancellation/composer.json](app/code/Magento/OrderCancellation/composer.json)
- [app/code/Magento/OrderCancellation/etc/adminhtml/system.xml](app/code/Magento/OrderCancellation/etc/adminhtml/system.xml)
- [app/code/Magento/OrderCancellation/etc/config.xml](app/code/Magento/OrderCancellation/etc/config.xml)
- [app/code/Magento/OrderCancellation/etc/module.xml](app/code/Magento/OrderCancellation/etc/module.xml)
- [app/code/Magento/OrderCancellation/registration.php](app/code/Magento/OrderCancellation/registration.php)
- [app/code/Magento/OrderCancellationGraphQl/Model/Resolver/CancellationReason.php](app/code/Magento/OrderCancellationGraphQl/Model/Resolver/CancellationReason.php)
- [app/code/Magento/ProductVideo/etc/config.xml](app/code/Magento/ProductVideo/etc/config.xml)
- [app/code/Magento/QuoteBundleOptions/README.md](app/code/Magento/QuoteBundleOptions/README.md)
- [app/code/Magento/QuoteConfigurableOptions/README.md](app/code/Magento/QuoteConfigurableOptions/README.md)
- [app/code/Magento/QuoteDownloadableLinks/README.md](app/code/Magento/QuoteDownloadableLinks/README.md)
- [app/code/Magento/RelatedProductGraphQl/Model/DataProvider/RelatedProductDataProvider.php](app/code/Magento/RelatedProductGraphQl/Model/DataProvider/RelatedProductDataProvider.php)
- [app/code/Magento/RelatedProductGraphQl/Model/Resolver/CrossSellProducts.php](app/code/Magento/RelatedProductGraphQl/Model/Resolver/CrossSellProducts.php)
- [app/code/Magento/RelatedProductGraphQl/Model/Resolver/RelatedProducts.php](app/code/Magento/RelatedProductGraphQl/Model/Resolver/RelatedProducts.php)
- [app/code/Magento/RelatedProductGraphQl/Model/Resolver/UpSellProducts.php](app/code/Magento/RelatedProductGraphQl/Model/Resolver/UpSellProducts.php)
- [app/code/Magento/RelatedProductGraphQl/README.md](app/code/Magento/RelatedProductGraphQl/README.md)
- [app/code/Magento/ReleaseNotification/README.md](app/code/Magento/ReleaseNotification/README.md)
- [app/code/Magento/ReleaseNotification/Ui/DataProvider/NotificationDataProvider.php](app/code/Magento/ReleaseNotification/Ui/DataProvider/NotificationDataProvider.php)
- [app/code/Magento/RemoteStorage/Plugin/File/Storage/SynchronizationFactory.php](app/code/Magento/RemoteStorage/Plugin/File/Storage/SynchronizationFactory.php)
- [app/code/Magento/Sales/Model/Order/Address.php](app/code/Magento/Sales/Model/Order/Address.php)
- [app/code/Magento/Sales/Model/Order/Payment/Info.php](app/code/Magento/Sales/Model/Order/Payment/Info.php)
- [app/code/Magento/Sales/Model/Order/Payment/Transaction.php](app/code/Magento/Sales/Model/Order/Payment/Transaction.php)
- [app/code/Magento/Sales/Test/Fixture/Transaction.php](app/code/Magento/Sales/Test/Fixture/Transaction.php)
- [app/code/Magento/Security/etc/adminhtml/di.xml](app/code/Magento/Security/etc/adminhtml/di.xml)
- [app/code/Magento/SendFriend/view/frontend/email/product_share.html](app/code/Magento/SendFriend/view/frontend/email/product_share.html)
- [app/code/Magento/Store/Model/Store.php](app/code/Magento/Store/Model/Store.php)
- [app/code/Magento/Ui/view/base/requirejs-config.js](app/code/Magento/Ui/view/base/requirejs-config.js)
- [app/code/Magento/User/Api/Data/UserInterface.php](app/code/Magento/User/Api/Data/UserInterface.php)
- [app/code/Magento/User/Block/Role/Tab/Info.php](app/code/Magento/User/Block/Role/Tab/Info.php)
- [app/code/Magento/User/Block/User/Edit/Tab/Main.php](app/code/Magento/User/Block/User/Edit/Tab/Main.php)
- [app/code/Magento/User/Model/ResourceModel/User/Collection.php](app/code/Magento/User/Model/ResourceModel/User/Collection.php)
- [app/code/Magento/User/Model/User.php](app/code/Magento/User/Model/User.php)
- [app/code/Magento/User/Model/UserValidationRules.php](app/code/Magento/User/Model/UserValidationRules.php)
- [app/code/Magento/User/Test/Unit/Model/UserValidationRulesTest.php](app/code/Magento/User/Test/Unit/Model/UserValidationRulesTest.php)
- [app/code/Magento/User/etc/adminhtml/system.xml](app/code/Magento/User/etc/adminhtml/system.xml)
- [app/code/Magento/User/etc/db_schema_whitelist.json](app/code/Magento/User/etc/db_schema_whitelist.json)
- [app/code/Magento/User/i18n/en_US.csv](app/code/Magento/User/i18n/en_US.csv)
- [app/code/Magento/User/view/adminhtml/email/new_user_notification.html](app/code/Magento/User/view/adminhtml/email/new_user_notification.html)
- [app/code/Magento/User/view/adminhtml/email/password_reset_confirmation.html](app/code/Magento/User/view/adminhtml/email/password_reset_confirmation.html)
- [app/code/Magento/User/view/adminhtml/email/user_notification.html](app/code/Magento/User/view/adminhtml/email/user_notification.html)
- [app/code/Magento/Widget/Model/ResourceModel/Layout/Update.php](app/code/Magento/Widget/Model/ResourceModel/Layout/Update.php)
- [app/code/Magento/Wishlist/view/frontend/email/share_notification.html](app/code/Magento/Wishlist/view/frontend/email/share_notification.html)
- [app/etc/db_schema.xml](app/etc/db_schema.xml)
- [app/etc/registration_globlist.php](app/etc/registration_globlist.php)
- [app/etc/vendor_path.php](app/etc/vendor_path.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/OrderCancellation/OrderCancellationReasonsTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/OrderCancellation/OrderCancellationReasonsTest.php)
- [dev/tests/api-functional/testsuite/Magento/GraphQl/RelatedProduct/GetRelatedProductsTest.php](dev/tests/api-functional/testsuite/Magento/GraphQl/RelatedProduct/GetRelatedProductsTest.php)
- [dev/tests/integration/testsuite/Magento/Analytics/Controller/Adminhtml/Reports/ShowTest.php](dev/tests/integration/testsuite/Magento/Analytics/Controller/Adminhtml/Reports/ShowTest.php)
- [dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled.php](dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled.php)
- [dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled_in_store.php](dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled_in_store.php)
- [dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled_in_store_rollback.php](dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled_in_store_rollback.php)
- [dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled_rollback.php](dev/tests/integration/testsuite/Magento/Catalog/_files/products_related_disabled_rollback.php)
- [dev/tests/integration/testsuite/Magento/Config/Model/Config/Export/CommentTest.php](dev/tests/integration/testsuite/Magento/Config/Model/Config/Export/CommentTest.php)
- [dev/tests/integration/testsuite/Magento/Email/Model/_files/email_template_new_user_notification.php](dev/tests/integration/testsuite/Magento/Email/Model/_files/email_template_new_user_notification.php)
- [dev/tests/integration/testsuite/Magento/Email/Model/_files/email_template_reset_password_user_notification.php](dev/tests/integration/testsuite/Magento/Email/Model/_files/email_template_reset_password_user_notification.php)
- [dev/tests/integration/testsuite/Magento/Framework/Composer/ComposerInformationTest.php](dev/tests/integration/testsuite/Magento/Framework/Composer/ComposerInformationTest.php)
- [dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testFromClone/composer.json](dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testFromClone/composer.json)
- [dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testFromClone/composer.lock](dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testFromClone/composer.lock)
- [dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testFromCreateProject/composer.lock](dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testFromCreateProject/composer.lock)
- [dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testSkeleton/composer.lock](dev/tests/integration/testsuite/Magento/Framework/Composer/_files/testSkeleton/composer.lock)
- [dev/tests/integration/testsuite/Magento/MemoryUsageTest.php](dev/tests/integration/testsuite/Magento/MemoryUsageTest.php)
- [dev/tests/integration/testsuite/Magento/Payment/Model/PaymentInfoTest.php](dev/tests/integration/testsuite/Magento/Payment/Model/PaymentInfoTest.php)
- [dev/tests/integration/testsuite/Magento/Payment/_files/payment_info.php](dev/tests/integration/testsuite/Magento/Payment/_files/payment_info.php)
- [dev/tests/integration/testsuite/Magento/Phpserver/PhpserverTest.php](dev/tests/integration/testsuite/Magento/Phpserver/PhpserverTest.php)
- [dev/tests/integration/testsuite/Magento/Sales/Model/Order/Payment/TransactionTest.php](dev/tests/integration/testsuite/Magento/Sales/Model/Order/Payment/TransactionTest.php)
- [dev/tests/integration/testsuite/Magento/Setup/Model/_files/testSkeleton/composer.lock](dev/tests/integration/testsuite/Magento/Setup/Model/_files/testSkeleton/composer.lock)
- [dev/tests/integration/testsuite/Magento/Theme/Block/Adminhtml/System/Design/Theme/Edit/Tab/GeneralTest.php](dev/tests/integration/testsuite/Magento/Theme/Block/Adminhtml/System/Design/Theme/Edit/Tab/GeneralTest.php)
- [dev/tests/integration/testsuite/Magento/User/Model/ResourceModel/User/CollectionTest.php](dev/tests/integration/testsuite/Magento/User/Model/ResourceModel/User/CollectionTest.php)
- [dev/tests/integration/testsuite/Magento/User/Model/UserTest.php](dev/tests/integration/testsuite/Magento/User/Model/UserTest.php)
- [dev/tests/js/jasmine/tests/app/code/Magento/Backend/view/adminhtml/web/js/dashboard/chart.test.js](dev/tests/js/jasmine/tests/app/code/Magento/Backend/view/adminhtml/web/js/dashboard/chart.test.js)
- [dev/tests/static/framework/Magento/PhpStan/Formatters/FilteredErrorFormatter.php](dev/tests/static/framework/Magento/PhpStan/Formatters/FilteredErrorFormatter.php)
- [dev/tests/static/framework/Magento/PhpStan/autoload.php](dev/tests/static/framework/Magento/PhpStan/autoload.php)
- [dev/tests/static/framework/tests/unit/testsuite/Magento/PhpStan/Formatters/Fixtures/ClassWithIgnoreAnnotation.php](dev/tests/static/framework/tests/unit/testsuite/Magento/PhpStan/Formatters/Fixtures/ClassWithIgnoreAnnotation.php)
- [dev/tests/static/framework/tests/unit/testsuite/Magento/PhpStan/Formatters/Fixtures/ClassWithoutIgnoreAnnotation.php](dev/tests/static/framework/tests/unit/testsuite/Magento/PhpStan/Formatters/Fixtures/ClassWithoutIgnoreAnnotation.php)
- [generated/.htaccess](generated/.htaccess)
- [lib/internal/Magento/Framework/Amqp/composer.json](lib/internal/Magento/Framework/Amqp/composer.json)
- [lib/internal/Magento/Framework/Api/AbstractExtensibleObject.php](lib/internal/Magento/Framework/Api/AbstractExtensibleObject.php)
- [lib/internal/Magento/Framework/Api/SearchCriteria/CollectionProcessor/FilterProcessor.php](lib/internal/Magento/Framework/Api/SearchCriteria/CollectionProcessor/FilterProcessor.php)
- [lib/internal/Magento/Framework/Api/SearchCriteria/CollectionProcessor/SortingProcessor.php](lib/internal/Magento/Framework/Api/SearchCriteria/CollectionProcessor/SortingProcessor.php)
- [lib/internal/Magento/Framework/App/DefaultPath/DefaultPath.php](lib/internal/Magento/Framework/App/DefaultPath/DefaultPath.php)
- [lib/internal/Magento/Framework/App/Response/Http.php](lib/internal/Magento/Framework/App/Response/Http.php)
- [lib/internal/Magento/Framework/App/Test/Unit/_files/test.composer.json](lib/internal/Magento/Framework/App/Test/Unit/_files/test.composer.json)
- [lib/internal/Magento/Framework/Bulk/BulkManagementInterface.php](lib/internal/Magento/Framework/Bulk/BulkManagementInterface.php)
- [lib/internal/Magento/Framework/Bulk/BulkStatusInterface.php](lib/internal/Magento/Framework/Bulk/BulkStatusInterface.php)
- [lib/internal/Magento/Framework/Bulk/BulkSummaryInterface.php](lib/internal/Magento/Framework/Bulk/BulkSummaryInterface.php)
- [lib/internal/Magento/Framework/Bulk/README.md](lib/internal/Magento/Framework/Bulk/README.md)
- [lib/internal/Magento/Framework/Bulk/composer.json](lib/internal/Magento/Framework/Bulk/composer.json)
- [lib/internal/Magento/Framework/Bulk/registration.php](lib/internal/Magento/Framework/Bulk/registration.php)
- [lib/internal/Magento/Framework/Composer/ComposerInformation.php](lib/internal/Magento/Framework/Composer/ComposerInformation.php)
- [lib/internal/Magento/Framework/Data/Form/Element/Password.php](lib/internal/Magento/Framework/Data/Form/Element/Password.php)
- [lib/internal/Magento/Framework/MessageQueue/composer.json](lib/internal/Magento/Framework/MessageQueue/composer.json)
- [lib/internal/Magento/Framework/Model/AbstractExtensibleModel.php](lib/internal/Magento/Framework/Model/AbstractExtensibleModel.php)
- [lib/internal/Magento/Framework/Model/AbstractModel.php](lib/internal/Magento/Framework/Model/AbstractModel.php)
- [lib/internal/Magento/Framework/Stomp/composer.json](lib/internal/Magento/Framework/Stomp/composer.json)
- [lib/internal/Magento/Framework/Translate/Inline/Proxy.php](lib/internal/Magento/Framework/Translate/Inline/Proxy.php)
- [lib/internal/Magento/Framework/composer.json](lib/internal/Magento/Framework/composer.json)
- [lib/web/chartjs/Chart.min.js](lib/web/chartjs/Chart.min.js)
- [lib/web/chartjs/chartjs-adapter-moment.js](lib/web/chartjs/chartjs-adapter-moment.js)
- [lib/web/chartjs/es6-shim.min.js](lib/web/chartjs/es6-shim.min.js)
- [nginx.conf.sample](nginx.conf.sample)
- [pub/.htaccess](pub/.htaccess)
- [pub/errors/.htaccess](pub/errors/.htaccess)
- [pub/media/.htaccess](pub/media/.htaccess)
- [pub/media/custom_options/.htaccess](pub/media/custom_options/.htaccess)
- [pub/media/customer/.htaccess](pub/media/customer/.htaccess)
- [pub/media/downloadable/.htaccess](pub/media/downloadable/.htaccess)
- [pub/media/import/.htaccess](pub/media/import/.htaccess)
- [pub/media/theme_customization/.htaccess](pub/media/theme_customization/.htaccess)
- [pub/static/.htaccess](pub/static/.htaccess)
- [var/.htaccess](var/.htaccess)

</details>



## Purpose and Scope

This document provides a high-level introduction to Magento 2 (Open Source), an enterprise-grade e-commerce platform written in PHP. It covers the fundamental architectural patterns, core systems, and technology stack that form the foundation of the platform. This overview is intended for developers, architects, and technical stakeholders who need to understand how Magento 2 is structured and how its major components interact.

For detailed information about specific subsystems:
- Module system and Composer dependencies: see [Architecture Fundamentals: Module System and Composer](#1.1)
- Dependency injection and plugin mechanisms: see [Dependency Injection and Plugin System](#1.2)
- GraphQL API implementation: see [GraphQL API Infrastructure](#2)
- Domain-specific logic: see [E-commerce Domain Logic](#3)
- Administrative interfaces: see [Admin Interface Systems](#4)
- Deployment and infrastructure: see [Installation and Infrastructure](#5)

## What is Magento 2

Magento 2 is an open-source e-commerce platform that delivers capabilities for building online stores. The platform is designed with enterprise-scale requirements in mind, supporting large product catalogs, high-traffic storefronts, and complex business rules. It is licensed under OSL-3.0 and AFL-3.0 licenses as indicated in [composer.json:5-8]().

The platform provides:
- Product catalog management with configurable, bundled, and grouped product types.
- Shopping cart and checkout functionality.
- Order management and fulfillment.
- Customer account management.
- Admin interface for store operations.
- REST and GraphQL APIs for headless commerce.
- Extensibility through modules and plugins.

**Sources:** [composer.json:1-8](), [README.md:10-14]()

## Technology Stack

Magento 2 is built on PHP and requires specific runtime dependencies:

| Category | Requirement | Version |
|----------|-------------|---------|
| **PHP** | Runtime | ~8.3.0 \|\| ~8.4.0 \|\| ~8.5.0 |
| **Database** | MySQL | PDO MySQL extension required |
| **Cache** | Redis/File | Via colinmollenhour packages |
| **Search** | Elasticsearch/OpenSearch | elasticsearch/elasticsearch ^8.15 |
| **Message Queue** | AMQP/MySQL-MQ | php-amqplib/php-amqplib ^3.2 |
| **GraphQL** | webonyx/graphql-php | ^15.0 |

**Required PHP Extensions:**
- bcmath, ctype, curl, dom, ftp, gd, hash, iconv, intl
- mbstring, openssl, pdo_mysql, simplexml, soap
- sodium, xsl, zip

**Sources:** [composer.json:20-37](), [lib/internal/Magento/Framework/composer.json:13-26]()

## Core Architectural Patterns

### Dependency Management with Composer

Magento 2 uses Composer as its primary dependency manager, orchestrating 400+ PHP packages. The root [composer.json]() defines the project structure, while individual modules have their own `composer.json` files for granular dependency declaration.

**Diagram: Composer Dependency Hierarchy**
```mermaid
graph TB
    RootComposer["composer.json<br/>(Root Project)"]
    ComposerLock["composer.lock<br/>(Locked Dependencies)"]
    FrameworkComposer["lib/internal/Magento/Framework/composer.json"]
    ModuleComposer["app/code/Magento/*/composer.json"]
    VendorPackages["vendor/<br/>(400+ Third-party Packages)"]
    
    RootComposer --> ComposerLock
    RootComposer --> FrameworkComposer
    RootComposer --> ModuleComposer
    ComposerLock --> VendorPackages
    
    subgraph "Key Dependencies"
        Symfony["symfony/console ^7.4<br/>symfony/process ^7.4"]
        Laminas["laminas/laminas-*"]
        GraphQL["webonyx/graphql-php ^15.0"]
        ES["elasticsearch/elasticsearch ^8.15"]
        AMQP["php-amqplib/php-amqplib ^3.2"]
    end
    
    VendorPackages --> Symfony
    VendorPackages --> Laminas
    VendorPackages --> GraphQL
    VendorPackages --> ES
    VendorPackages --> AMQP
```

**Package Organization:**
The `replace` section in the root [composer.json]() declares that the root package provides hundreds of Magento modules, themes, and language packs, enabling the entire platform to be managed as a single project while maintaining modular structure.

**Sources:** [composer.json:1-100](), [lib/internal/Magento/Framework/composer.json:1-76]()

### Public Entry Points and Server Configuration

Magento 2 isolates public-facing files in the `pub/` directory to improve security.

- **`pub/index.php`**: The main entry point for HTTP requests.
- **`pub/static.php`**: Handles requests for static assets (JS, CSS, images) when they haven't been materialized yet.
- **`pub/get.php`**: Facilitates media file retrieval and resizing [app/code/Magento/Store/Model/Store.php:114]().
- **`phpserver/router.php`**: Router for the PHP built-in web server.

Web server configuration samples are provided for Nginx (`nginx.conf.sample`) and Apache (`.htaccess`). The Nginx configuration ensures that requests for static files are routed to `static.php` if the file does not exist [nginx.conf.sample:124-126]().

**Sources:** [nginx.conf.sample:32-34](), [nginx.conf.sample:124-126](), [pub/static/.htaccess:24](), [app/code/Magento/Store/Model/Store.php:114]()

## Dependency Injection and Extensibility

Magento 2 implements a sophisticated dependency injection (DI) system. The `\Magento\Framework\App\ObjectManager` [app/code/Magento/Store/Model/Store.php:17]() serves as the DI container, resolving type dependencies and managing object lifecycle.

### Extensibility Mechanisms
1.  **Preferences**: Interface-to-implementation mappings.
2.  **Plugins (Interceptors)**: Method interception for before/after/around behavior.
3.  **Virtual Types**: Configuration-based class variants.

For details, see [Dependency Injection and Plugin System](#1.2).

**Sources:** [app/code/Magento/Store/Model/Store.php:17](), [composer.json:10-15]()

## Domain Layer Overview

The e-commerce domain is organized into several core modules that handle business logic. These models often extend `AbstractModel` [lib/internal/Magento/Framework/Model/AbstractModel.php:39]() or `AbstractExtensibleModel` [lib/internal/Magento/Framework/Model/AbstractExtensibleModel.php]().

| Module | Purpose | Key Entities |
|--------|---------|--------------|
| **Magento_Catalog** | Product management | `Product`, `Category` |
| **Magento_Quote** | Shopping cart | `Quote`, `QuoteItem` |
| **Magento_Sales** | Order processing | `Order`, `Invoice`, `Shipment` |
| **Magento_Customer** | Customer accounts | `Customer`, `Address` [app/code/Magento/Customer/Model/Address/AbstractAddress.php:43]() |
| **Magento_Store** | Scope management | `Store` [app/code/Magento/Store/Model/Store.php:45](), `Website` |
| **Magento_User** | Admin users | `User` [app/code/Magento/User/Model/User.php:40]() |

**Diagram: Core Domain Entity Relationships**
```mermaid
graph LR
    User["Magento\User\Model\User"]
    Store["Magento\Store\Model\Store"]
    Address["Magento\Customer\Model\Address\AbstractAddress"]
    Order["Magento\Sales\Model\Order"]
    
    User -- "manages" --> Store
    Store -- "contains" --> Order
    Order -- "uses" --> Address
```

**Sources:** [app/code/Magento/Store/Model/Store.php:45](), [app/code/Magento/User/Model/User.php:40](), [app/code/Magento/Customer/Model/Address/AbstractAddress.php:43](), [lib/internal/Magento/Framework/Model/AbstractModel.php:39]()

## Infrastructure Systems

### Caching and Search
Magento 2 uses a multi-tier caching strategy and enterprise search integrations:
- **Redis**: Supported for cache and session storage via `colinmollenhour/cache-backend-redis` [composer.json:40]().
- **Elasticsearch/OpenSearch**: Primary search engines [app/code/Magento/Elasticsearch/composer.json:15]().

### Message Queue
Asynchronous processing is handled via AMQP (RabbitMQ) or MySQL-based queues [composer.json:79]().

**Sources:** [composer.json:40-42](), [composer.json:46](), [composer.json:77](), [composer.json:79]()

## System Architecture Summary

**Diagram: Request Flow and Interaction**
```mermaid
graph TB
    subgraph "Entry Points"
        HTTP["pub/index.php"]
        Static["pub/static.php"]
        Media["pub/get.php"]
    end
    
    subgraph "Application Layer"
        Bootstrap["Magento\Framework\App\Bootstrap"]
        OM["Magento\Framework\App\ObjectManager"]
        Router["Magento\Framework\App\RouterList"]
    end
    
    subgraph "Data Layer"
        DB["MySQL (PDO)"]
        Cache["Redis / File"]
        Search["Elasticsearch / OpenSearch"]
    end
    
    HTTP --> Bootstrap
    Bootstrap --> OM
    OM --> Router
    Router --> DB
    Router --> Cache
    Router --> Search
    Static --> Cache
    Media --> DB
```

**Sources:** [nginx.conf.sample:211-225](), [app/code/Magento/Store/Model/Store.php:114](), [composer.json:32](), [composer.json:40](), [composer.json:46]()

---

