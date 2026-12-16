<!-- source: DeepWiki mcp.deepwiki.com · repo magento/magento2 · page 3 E-commerce Domain Logic · fetched 2026-11-17 -->

# E-commerce Domain Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/code/Magento/AdminNotification/etc/db_schema_whitelist.json](app/code/Magento/AdminNotification/etc/db_schema_whitelist.json)
- [app/code/Magento/Authorization/etc/db_schema_whitelist.json](app/code/Magento/Authorization/etc/db_schema_whitelist.json)
- [app/code/Magento/Bundle/etc/db_schema.xml](app/code/Magento/Bundle/etc/db_schema.xml)
- [app/code/Magento/Bundle/etc/db_schema_whitelist.json](app/code/Magento/Bundle/etc/db_schema_whitelist.json)
- [app/code/Magento/Captcha/etc/db_schema_whitelist.json](app/code/Magento/Captcha/etc/db_schema_whitelist.json)
- [app/code/Magento/Catalog/Model/Category.php](app/code/Magento/Catalog/Model/Category.php)
- [app/code/Magento/Catalog/Model/CategoryRepository.php](app/code/Magento/Catalog/Model/CategoryRepository.php)
- [app/code/Magento/Catalog/Model/CategoryRepository/PopulateWithValues.php](app/code/Magento/Catalog/Model/CategoryRepository/PopulateWithValues.php)
- [app/code/Magento/Catalog/Model/Product.php](app/code/Magento/Catalog/Model/Product.php)
- [app/code/Magento/Catalog/Model/ResourceModel/AbstractResource.php](app/code/Magento/Catalog/Model/ResourceModel/AbstractResource.php)
- [app/code/Magento/Catalog/Model/ResourceModel/Category.php](app/code/Magento/Catalog/Model/ResourceModel/Category.php)
- [app/code/Magento/Catalog/Model/ResourceModel/Product.php](app/code/Magento/Catalog/Model/ResourceModel/Product.php)
- [app/code/Magento/Catalog/Plugin/CategoryManagementPerformanceOptimizer.php](app/code/Magento/Catalog/Plugin/CategoryManagementPerformanceOptimizer.php)
- [app/code/Magento/Catalog/Test/Fixture/AttributeSet.php](app/code/Magento/Catalog/Test/Fixture/AttributeSet.php)
- [app/code/Magento/Catalog/Test/Unit/Model/CategoryRepositoryTest.php](app/code/Magento/Catalog/Test/Unit/Model/CategoryRepositoryTest.php)
- [app/code/Magento/Catalog/Test/Unit/Model/Indexer/Product/Flat/Table/BuilderTest.php](app/code/Magento/Catalog/Test/Unit/Model/Indexer/Product/Flat/Table/BuilderTest.php)
- [app/code/Magento/Catalog/Test/Unit/Model/ResourceModel/AbstractTest.php](app/code/Magento/Catalog/Test/Unit/Model/ResourceModel/AbstractTest.php)
- [app/code/Magento/Catalog/etc/db_schema.xml](app/code/Magento/Catalog/etc/db_schema.xml)
- [app/code/Magento/Catalog/etc/db_schema_whitelist.json](app/code/Magento/Catalog/etc/db_schema_whitelist.json)
- [app/code/Magento/CatalogInventory/etc/db_schema.xml](app/code/Magento/CatalogInventory/etc/db_schema.xml)
- [app/code/Magento/CatalogInventory/etc/db_schema_whitelist.json](app/code/Magento/CatalogInventory/etc/db_schema_whitelist.json)
- [app/code/Magento/CatalogRule/etc/db_schema.xml](app/code/Magento/CatalogRule/etc/db_schema.xml)
- [app/code/Magento/CatalogRule/etc/db_schema_whitelist.json](app/code/Magento/CatalogRule/etc/db_schema_whitelist.json)
- [app/code/Magento/CatalogSearch/etc/db_schema.xml](app/code/Magento/CatalogSearch/etc/db_schema.xml)
- [app/code/Magento/CatalogSearch/etc/db_schema_whitelist.json](app/code/Magento/CatalogSearch/etc/db_schema_whitelist.json)
- [app/code/Magento/CatalogUrlRewrite/Plugin/Model/CategorySetSaveRewriteHistory.php](app/code/Magento/CatalogUrlRewrite/Plugin/Model/CategorySetSaveRewriteHistory.php)
- [app/code/Magento/CatalogUrlRewrite/Plugin/Webapi/Controller/Rest/InputParamsResolver.php](app/code/Magento/CatalogUrlRewrite/Plugin/Webapi/Controller/Rest/InputParamsResolver.php)
- [app/code/Magento/CatalogUrlRewrite/Test/Unit/Plugin/Webapi/Controller/Rest/InputParamsResolverTest.php](app/code/Magento/CatalogUrlRewrite/Test/Unit/Plugin/Webapi/Controller/Rest/InputParamsResolverTest.php)
- [app/code/Magento/CatalogUrlRewrite/etc/db_schema.xml](app/code/Magento/CatalogUrlRewrite/etc/db_schema.xml)
- [app/code/Magento/CatalogUrlRewrite/etc/db_schema_whitelist.json](app/code/Magento/CatalogUrlRewrite/etc/db_schema_whitelist.json)
- [app/code/Magento/CatalogUrlRewrite/etc/webapi_rest/di.xml](app/code/Magento/CatalogUrlRewrite/etc/webapi_rest/di.xml)
- [app/code/Magento/CheckoutAgreements/etc/db_schema_whitelist.json](app/code/Magento/CheckoutAgreements/etc/db_schema_whitelist.json)
- [app/code/Magento/Cms/etc/db_schema.xml](app/code/Magento/Cms/etc/db_schema.xml)
- [app/code/Magento/Cms/etc/db_schema_whitelist.json](app/code/Magento/Cms/etc/db_schema_whitelist.json)
- [app/code/Magento/Config/Console/Command/EmulatedAdminhtmlAreaProcessor.php](app/code/Magento/Config/Console/Command/EmulatedAdminhtmlAreaProcessor.php)
- [app/code/Magento/ConfigurableProduct/etc/db_schema_whitelist.json](app/code/Magento/ConfigurableProduct/etc/db_schema_whitelist.json)
- [app/code/Magento/Customer/Api/Data/CustomerInterface.php](app/code/Magento/Customer/Api/Data/CustomerInterface.php)
- [app/code/Magento/Customer/Api/GroupExcludedWebsiteRepositoryInterface.php](app/code/Magento/Customer/Api/GroupExcludedWebsiteRepositoryInterface.php)
- [app/code/Magento/Customer/Model/Cache/GroupExcludedWebsiteCache.php](app/code/Magento/Customer/Model/Cache/GroupExcludedWebsiteCache.php)
- [app/code/Magento/Customer/Model/Plugin/SaveCustomerGroupExcludedWebsite.php](app/code/Magento/Customer/Model/Plugin/SaveCustomerGroupExcludedWebsite.php)
- [app/code/Magento/Customer/Model/Plugin/Website/DeleteCustomerGroupExcludedWebsite.php](app/code/Magento/Customer/Model/Plugin/Website/DeleteCustomerGroupExcludedWebsite.php)
- [app/code/Magento/Customer/Model/ResourceModel/GroupExcludedWebsite.php](app/code/Magento/Customer/Model/ResourceModel/GroupExcludedWebsite.php)
- [app/code/Magento/Customer/Model/ResourceModel/GroupExcludedWebsiteRepository.php](app/code/Magento/Customer/Model/ResourceModel/GroupExcludedWebsiteRepository.php)
- [app/code/Magento/Customer/etc/db_schema.xml](app/code/Magento/Customer/etc/db_schema.xml)
- [app/code/Magento/Customer/etc/db_schema_whitelist.json](app/code/Magento/Customer/etc/db_schema_whitelist.json)
- [app/code/Magento/Directory/Model/Country/Postcode/ConfigInterface.php](app/code/Magento/Directory/Model/Country/Postcode/ConfigInterface.php)
- [app/code/Magento/Directory/Model/Country/Postcode/ValidatorInterface.php](app/code/Magento/Directory/Model/Country/Postcode/ValidatorInterface.php)
- [app/code/Magento/Directory/etc/db_schema.xml](app/code/Magento/Directory/etc/db_schema.xml)
- [app/code/Magento/Downloadable/Api/DomainManagerInterface.php](app/code/Magento/Downloadable/Api/DomainManagerInterface.php)
- [app/code/Magento/Downloadable/Console/Command/DomainsAddCommand.php](app/code/Magento/Downloadable/Console/Command/DomainsAddCommand.php)
- [app/code/Magento/Downloadable/Console/Command/DomainsRemoveCommand.php](app/code/Magento/Downloadable/Console/Command/DomainsRemoveCommand.php)
- [app/code/Magento/Downloadable/Console/Command/DomainsShowCommand.php](app/code/Magento/Downloadable/Console/Command/DomainsShowCommand.php)
- [app/code/Magento/Downloadable/Model/DomainManager.php](app/code/Magento/Downloadable/Model/DomainManager.php)
- [app/code/Magento/Downloadable/Model/Url/DomainValidator.php](app/code/Magento/Downloadable/Model/Url/DomainValidator.php)
- [app/code/Magento/Downloadable/Pricing/Price/LinkPriceInterface.php](app/code/Magento/Downloadable/Pricing/Price/LinkPriceInterface.php)
- [app/code/Magento/Downloadable/Setup/Patch/Data/AddDownloadableHostsConfig.php](app/code/Magento/Downloadable/Setup/Patch/Data/AddDownloadableHostsConfig.php)
- [app/code/Magento/Downloadable/etc/db_schema.xml](app/code/Magento/Downloadable/etc/db_schema.xml)
- [app/code/Magento/Downloadable/etc/di.xml](app/code/Magento/Downloadable/etc/di.xml)
- [app/code/Magento/Eav/Model/Entity/AbstractEntity.php](app/code/Magento/Eav/Model/Entity/AbstractEntity.php)
- [app/code/Magento/Eav/Model/Entity/Attribute/AttributeInterface.php](app/code/Magento/Eav/Model/Entity/Attribute/AttributeInterface.php)
- [app/code/Magento/Eav/Model/Entity/Attribute/Backend/BackendInterface.php](app/code/Magento/Eav/Model/Entity/Attribute/Backend/BackendInterface.php)
- [app/code/Magento/Eav/Model/Entity/Attribute/Group.php](app/code/Magento/Eav/Model/Entity/Attribute/Group.php)
- [app/code/Magento/Eav/Model/Entity/Attribute/Source/SpecificSourceInterface.php](app/code/Magento/Eav/Model/Entity/Attribute/Source/SpecificSourceInterface.php)
- [app/code/Magento/Eav/Model/Entity/Attribute/UniqueValidationInterface.php](app/code/Magento/Eav/Model/Entity/Attribute/UniqueValidationInterface.php)
- [app/code/Magento/Eav/Model/Entity/Attribute/UniqueValidator.php](app/code/Magento/Eav/Model/Entity/Attribute/UniqueValidator.php)
- [app/code/Magento/Eav/Model/Entity/AttributeLoader.php](app/code/Magento/Eav/Model/Entity/AttributeLoader.php)
- [app/code/Magento/Eav/Model/Entity/AttributeLoaderInterface.php](app/code/Magento/Eav/Model/Entity/AttributeLoaderInterface.php)
- [app/code/Magento/Eav/Model/Entity/Setup/PropertyMapperInterface.php](app/code/Magento/Eav/Model/Entity/Setup/PropertyMapperInterface.php)
- [app/code/Magento/Eav/Model/ResourceModel/Attribute/DefaultEntityAttributes/ProviderInterface.php](app/code/Magento/Eav/Model/ResourceModel/Attribute/DefaultEntityAttributes/ProviderInterface.php)
- [app/code/Magento/Eav/Test/Fixture/AttributeSet.php](app/code/Magento/Eav/Test/Fixture/AttributeSet.php)
- [app/code/Magento/Eav/Test/Unit/Model/Attribute/Data/AbstractDataTest.php](app/code/Magento/Eav/Test/Unit/Model/Attribute/Data/AbstractDataTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/ConfigTest.php](app/code/Magento/Eav/Test/Unit/Model/ConfigTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/AbstractEntityTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/AbstractEntityTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/GroupTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/GroupTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/SetTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/SetTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/Source/BooleanTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/Source/BooleanTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/UniqueValidatorTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/Attribute/UniqueValidatorTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/AttributeLoaderTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/AttributeLoaderTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/Collection/AbstractCollectionStub.php](app/code/Magento/Eav/Test/Unit/Model/Entity/Collection/AbstractCollectionStub.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/Collection/AbstractCollectionTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/Collection/AbstractCollectionTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/Collection/VersionControl/AbstractCollectionStub.php](app/code/Magento/Eav/Test/Unit/Model/Entity/Collection/VersionControl/AbstractCollectionStub.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/TypeTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/TypeTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/Entity/VersionControl/AbstractEntityTest.php](app/code/Magento/Eav/Test/Unit/Model/Entity/VersionControl/AbstractEntityTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/ResourceModel/Attribute/CollectionTest.php](app/code/Magento/Eav/Test/Unit/Model/ResourceModel/Attribute/CollectionTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/ResourceModel/Entity/Attribute/Option/CollectionTest.php](app/code/Magento/Eav/Test/Unit/Model/ResourceModel/Entity/Attribute/Option/CollectionTest.php)
- [app/code/Magento/Eav/Test/Unit/Model/ResourceModel/Entity/Attribute/SetTest.php](app/code/Magento/Eav/Test/Unit/Model/ResourceModel/Entity/Attribute/SetTest.php)
- [app/code/Magento/Eav/etc/db_schema.xml](app/code/Magento/Eav/etc/db_schema.xml)
- [app/code/Magento/Eav/etc/db_schema_whitelist.json](app/code/Magento/Eav/etc/db_schema_whitelist.json)
- [app/code/Magento/EncryptionKey/Console/Command/UpdateEncryptionKeyCommand.php](app/code/Magento/EncryptionKey/Console/Command/UpdateEncryptionKeyCommand.php)
- [app/code/Magento/Indexer/Model/Indexer/DependencyDecorator.php](app/code/Magento/Indexer/Model/Indexer/DependencyDecorator.php)
- [app/code/Magento/Integration/etc/db_schema.xml](app/code/Magento/Integration/etc/db_schema.xml)
- [app/code/Magento/Integration/etc/db_schema_whitelist.json](app/code/Magento/Integration/etc/db_schema_whitelist.json)
- [app/code/Magento/LoginAsCustomerAssistance/etc/db_schema.xml](app/code/Magento/LoginAsCustomerAssistance/etc/db_schema.xml)
- [app/code/Magento/LoginAsCustomerAssistance/etc/db_schema_whitelist.json](app/code/Magento/LoginAsCustomerAssistance/etc/db_schema_whitelist.json)
- [app/code/Magento/MediaContentSynchronization/Console/Command/Synchronize.php](app/code/Magento/MediaContentSynchronization/Console/Command/Synchronize.php)
- [app/code/Magento/MessageQueue/Console/RestartConsumerCommand.php](app/code/Magento/MessageQueue/Console/RestartConsumerCommand.php)
- [app/code/Magento/Paypal/etc/db_schema.xml](app/code/Magento/Paypal/etc/db_schema.xml)
- [app/code/Magento/ProductAlert/etc/db_schema.xml](app/code/Magento/ProductAlert/etc/db_schema.xml)
- [app/code/Magento/ProductAlert/etc/db_schema_whitelist.json](app/code/Magento/ProductAlert/etc/db_schema_whitelist.json)
- [app/code/Magento/ProductVideo/etc/db_schema.xml](app/code/Magento/ProductVideo/etc/db_schema.xml)
- [app/code/Magento/ProductVideo/etc/db_schema_whitelist.json](app/code/Magento/ProductVideo/etc/db_schema_whitelist.json)
- [app/code/Magento/Quote/Model/Quote/Address/Item.php](app/code/Magento/Quote/Model/Quote/Address/Item.php)
- [app/code/Magento/Quote/etc/db_schema.xml](app/code/Magento/Quote/etc/db_schema.xml)
- [app/code/Magento/Quote/etc/db_schema_whitelist.json](app/code/Magento/Quote/etc/db_schema_whitelist.json)
- [app/code/Magento/Reports/Model/ResourceModel/Event/Collection.php](app/code/Magento/Reports/Model/ResourceModel/Event/Collection.php)
- [app/code/Magento/Reports/Model/ResourceModel/Product/Sold/Collection.php](app/code/Magento/Reports/Model/ResourceModel/Product/Sold/Collection.php)
- [app/code/Magento/Reports/Model/ResourceModel/Report/Product/Viewed.php](app/code/Magento/Reports/Model/ResourceModel/Report/Product/Viewed.php)
- [app/code/Magento/Reports/Model/ResourceModel/Wishlist/Collection.php](app/code/Magento/Reports/Model/ResourceModel/Wishlist/Collection.php)
- [app/code/Magento/Reports/etc/db_schema_whitelist.json](app/code/Magento/Reports/etc/db_schema_whitelist.json)
- [app/code/Magento/Sales/Api/Data/OrderInterface.php](app/code/Magento/Sales/Api/Data/OrderInterface.php)
- [app/code/Magento/Sales/Api/Data/OrderItemInterface.php](app/code/Magento/Sales/Api/Data/OrderItemInterface.php)
- [app/code/Magento/Sales/Block/Adminhtml/Creditmemo.php](app/code/Magento/Sales/Block/Adminhtml/Creditmemo.php)
- [app/code/Magento/Sales/Block/Adminhtml/Items/Column/DefaultColumn.php](app/code/Magento/Sales/Block/Adminhtml/Items/Column/DefaultColumn.php)
- [app/code/Magento/Sales/Block/Adminhtml/Order/Comments/View.php](app/code/Magento/Sales/Block/Adminhtml/Order/Comments/View.php)
- [app/code/Magento/Sales/Block/Adminhtml/Order/Create.php](app/code/Magento/Sales/Block/Adminhtml/Order/Create.php)
- [app/code/Magento/Sales/Block/Adminhtml/Order/Create/AbstractCreate.php](app/code/Magento/Sales/Block/Adminhtml/Order/Create/AbstractCreate.php)
- [app/code/Magento/Sales/Block/Adminhtml/Order/Create/Billing/Method/Form.php](app/code/Magento/Sales/Block/Adminhtml/Order/Create/Billing/Method/Form.php)
- [app/code/Magento/Sales/Block/Adminhtml/Order/Totals.php](app/code/Magento/Sales/Block/Adminhtml/Order/Totals.php)
- [app/code/Magento/Sales/Controller/Adminhtml/Order/Creditmemo/Save.php](app/code/Magento/Sales/Controller/Adminhtml/Order/Creditmemo/Save.php)
- [app/code/Magento/Sales/Model/Order.php](app/code/Magento/Sales/Model/Order.php)
- [app/code/Magento/Sales/Model/Order/Creditmemo.php](app/code/Magento/Sales/Model/Order/Creditmemo.php)
- [app/code/Magento/Sales/Model/Order/CreditmemoDocumentFactory.php](app/code/Magento/Sales/Model/Order/CreditmemoDocumentFactory.php)
- [app/code/Magento/Sales/Model/Order/Item.php](app/code/Magento/Sales/Model/Order/Item.php)
- [app/code/Magento/Sales/Model/ResourceModel/Order/Handler/State.php](app/code/Magento/Sales/Model/ResourceModel/Order/Handler/State.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Items/AbstractItemsTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Items/AbstractItemsTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Items/AbstractTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Items/AbstractTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Items/Column/DefaultColumnTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Items/Column/DefaultColumnTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Comments/ViewTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Comments/ViewTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/AbstractCreateTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/AbstractCreateTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/Items/GridTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/Items/GridTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/Sidebar/AbstractSidebarTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/Sidebar/AbstractSidebarTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/TotalsTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Create/TotalsTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Creditmemo/Create/ItemsTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Creditmemo/Create/ItemsTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Invoice/ViewTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Invoice/ViewTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Status/Assign/FormTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Status/Assign/FormTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Totals/TaxTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/Totals/TaxTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/View/HistoryTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/View/HistoryTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/View/Tab/TransactionsTest.php](app/code/Magento/Sales/Test/Unit/Block/Adminhtml/Order/View/Tab/TransactionsTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Items/AbstractTest.php](app/code/Magento/Sales/Test/Unit/Block/Items/AbstractTest.php)
- [app/code/Magento/Sales/Test/Unit/Block/Order/Create/TotalsTest.php](app/code/Magento/Sales/Test/Unit/Block/Order/Create/TotalsTest.php)
- [app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Create/ProcessDataTest.php](app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Create/ProcessDataTest.php)
- [app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Creditmemo/SaveTest.php](app/code/Magento/Sales/Test/Unit/Controller/Adminhtml/Order/Creditmemo/SaveTest.php)
- [app/code/Magento/Sales/Test/Unit/Helper/AdminTest.php](app/code/Magento/Sales/Test/Unit/Helper/AdminTest.php)
- [app/code/Magento/Sales/Test/Unit/Model/Order/AddressRepositoryTest.php](app/code/Magento/Sales/Test/Unit/Model/Order/AddressRepositoryTest.php)
- [app/code/Magento/Sales/Test/Unit/Model/Order/CreditmemoDocumentFactoryTest.php](app/code/Magento/Sales/Test/Unit/Model/Order/CreditmemoDocumentFactoryTest.php)
- [app/code/Magento/Sales/Test/Unit/Model/Order/CreditmemoTest.php](app/code/Magento/Sales/Test/Unit/Model/Order/CreditmemoTest.php)
- [app/code/Magento/Sales/Test/Unit/Model/Order/ItemTest.php](app/code/Magento/Sales/Test/Unit/Model/Order/ItemTest.php)
- [app/code/Magento/Sales/Test/Unit/Model/Order/ShipmentRepositoryTest.php](app/code/Magento/Sales/Test/Unit/Model/Order/ShipmentRepositoryTest.php)
- [app/code/Magento/Sales/Test/Unit/Model/OrderTest.php](app/code/Magento/Sales/Test/Unit/Model/OrderTest.php)
- [app/code/Magento/Sales/Test/Unit/Model/ResourceModel/Order/Handler/StateTest.php](app/code/Magento/Sales/Test/Unit/Model/ResourceModel/Order/Handler/StateTest.php)
- [app/code/Magento/Sales/etc/db_schema.xml](app/code/Magento/Sales/etc/db_schema.xml)
- [app/code/Magento/SalesRule/etc/db_schema.xml](app/code/Magento/SalesRule/etc/db_schema.xml)
- [app/code/Magento/SalesSequence/etc/db_schema.xml](app/code/Magento/SalesSequence/etc/db_schema.xml)
- [app/code/Magento/Tax/etc/db_schema.xml](app/code/Magento/Tax/etc/db_schema.xml)
- [app/code/Magento/Theme/etc/db_schema.xml](app/code/Magento/Theme/etc/db_schema.xml)
- [app/code/Magento/Theme/etc/db_schema_whitelist.json](app/code/Magento/Theme/etc/db_schema_whitelist.json)
- [app/code/Magento/User/etc/db_schema.xml](app/code/Magento/User/etc/db_schema.xml)
- [app/code/Magento/Weee/etc/db_schema.xml](app/code/Magento/Weee/etc/db_schema.xml)
- [app/code/Magento/Weee/etc/db_schema_whitelist.json](app/code/Magento/Weee/etc/db_schema_whitelist.json)
- [app/code/Magento/Widget/etc/db_schema.xml](app/code/Magento/Widget/etc/db_schema.xml)
- [app/code/Magento/Widget/etc/db_schema_whitelist.json](app/code/Magento/Widget/etc/db_schema_whitelist.json)
- [app/code/Magento/Wishlist/etc/db_schema.xml](app/code/Magento/Wishlist/etc/db_schema.xml)
- [app/code/Magento/Wishlist/etc/db_schema_whitelist.json](app/code/Magento/Wishlist/etc/db_schema_whitelist.json)
- [dev/tests/api-functional/framework/Magento/TestFramework/Helper/CompareArraysRecursively.php](dev/tests/api-functional/framework/Magento/TestFramework/Helper/CompareArraysRecursively.php)
- [dev/tests/api-functional/testsuite/Magento/Catalog/Api/CategoryManagementTest.php](dev/tests/api-functional/testsuite/Magento/Catalog/Api/CategoryManagementTest.php)
- [dev/tests/api-functional/testsuite/Magento/Catalog/Api/CategoryRepositoryTest.php](dev/tests/api-functional/testsuite/Magento/Catalog/Api/CategoryRepositoryTest.php)
- [dev/tests/api-functional/testsuite/Magento/Sales/Service/V1/OrderItemGetListTest.php](dev/tests/api-functional/testsuite/Magento/Sales/Service/V1/OrderItemGetListTest.php)
- [dev/tests/integration/testsuite/Magento/Sales/Model/Order/ItemTest.php](dev/tests/integration/testsuite/Magento/Sales/Model/Order/ItemTest.php)
- [dev/tests/integration/testsuite/Magento/Sales/Model/OrderPrefixSuffixVisibilityTest.php](dev/tests/integration/testsuite/Magento/Sales/Model/OrderPrefixSuffixVisibilityTest.php)
- [dev/tests/static/testsuite/Magento/Test/Integrity/DBSchema/PrimaryKeyTest.php](dev/tests/static/testsuite/Magento/Test/Integrity/DBSchema/PrimaryKeyTest.php)
- [dev/tests/static/testsuite/Magento/Test/Integrity/DBSchema/_files/primary_key_exemption_list.txt](dev/tests/static/testsuite/Magento/Test/Integrity/DBSchema/_files/primary_key_exemption_list.txt)

</details>



## Purpose and Scope

This document introduces the core business domain models and operations that implement e-commerce functionality in Magento 2. The domain layer contains the business logic for managing products, categories, shopping carts, orders, and customer accounts. It sits between the API layer (GraphQL/REST) and the infrastructure/framework layers, enforcing business rules and orchestrating data transformations.

For GraphQL API interfaces to these domain models, see [GraphQL API Infrastructure](#2). For admin interface interactions with domain logic, see [Admin Interface Systems](#4). For infrastructure supporting domain operations (installation, message queues), see [Installation and Infrastructure](#5).

**Coverage:**
- Core domain entities: Product, Category, Quote (cart), Order, Customer
- Business rule validation and enforcement
- Domain model structure and patterns (EAV)
- Lifecycle management from product creation to order fulfillment

**Child Pages:**
- [Product Catalog Domain Model](#3.1) — EAV system, product types, and pricing.
- [Product Import and Export System](#3.2) — Bulk operations and validation.
- [Quote and Cart Management](#3.3) — Shopping cart lifecycle and totals calculation.
- [Order Management and Processing](#3.4) — Order lifecycle, invoices, and shipments.
- [Customer Account Management](#3.5) — Registration, authentication, and address management.

---

## Domain Architecture Overview

```mermaid
graph TB
    subgraph "API Layer"
        GraphQL["GraphQL Resolvers"]
        REST["REST Endpoints"]
        Admin["Admin Controllers"]
    end
    
    subgraph "Domain Layer"
        Catalog["Catalog Domain<br/>Product, Category"]
        Quote["Quote Domain<br/>Cart, Item"]
        Sales["Sales Domain<br/>Order, Invoice"]
        Customer["Customer Domain<br/>Account, Address"]
    end
    
    subgraph "Data Layer"
        ProductRepo["ProductRepositoryInterface"]
        QuoteRepo["CartRepositoryInterface"]
        OrderRepo["OrderRepositoryInterface"]
        ResourceModels["Resource Models<br/>EAV, Flat"]
    end
    
    GraphQL --> Catalog
    GraphQL --> Quote
    REST --> Catalog
    Admin --> Sales
    
    Catalog --> ProductRepo
    Quote --> QuoteRepo
    Sales --> OrderRepo
    
    ProductRepo --> ResourceModels
    QuoteRepo --> ResourceModels
    OrderRepo --> ResourceModels
    
    Quote -.->|converts to| Sales
```

**Diagram: Domain Layer Architecture**

The domain layer implements business logic independently of presentation (API/UI) and persistence mechanisms. Each domain area has specialized models, repositories, and resource models that handle the specific logic of that entity.

Sources: [app/code/Magento/Catalog/Model/Product.php:44-49](), [app/code/Magento/Sales/Model/Order.php:82](), [app/code/Magento/Catalog/Model/Category.php:42-46]()

---

## Core Domain Entities

```mermaid
graph LR
    Product["Product Entity<br/>catalog_product_entity<br/>SKU, Type, AttributeSet"]
    Category["Category Entity<br/>catalog_category_entity<br/>Path, Level"]
    
    Quote["Quote Entity<br/>quote<br/>Customer, Store"]
    QuoteItem["QuoteItem<br/>quote_item<br/>Product, Qty, Price"]
    
    Order["Order Entity<br/>sales_order<br/>Status, State"]
    OrderItem["OrderItem<br/>sales_order_item<br/>Product, Qty"]
    Invoice["Invoice<br/>sales_invoice"]
    Shipment["Shipment<br/>sales_shipment"]
    
    Customer["Customer Entity<br/>customer_entity<br/>Email, Group"]
    
    Product -->|"belongs to"| Category
    Quote -->|"contains"| QuoteItem
    QuoteItem -->|"references"| Product
    
    Quote -.->|"converts to"| Order
    QuoteItem -.->|"becomes"| OrderItem
    
    Order -->|"generates"| Invoice
    Order -->|"generates"| Shipment
    Order -->|"contains"| OrderItem
    Order -->|"belongs to"| Customer
```

**Diagram: Core Domain Entity Relationships**

Key entity characteristics:
- **Product**: EAV entity supporting multiple types (simple, configurable, bundle) [app/code/Magento/Catalog/Model/Product.php:98-102]().
- **Category**: Hierarchical entity managing product visibility and navigation [app/code/Magento/Catalog/Model/Category.php:64-71]().
- **Quote**: Temporary cart state used for price calculations and tax estimation before checkout [app/code/Magento/Quote/etc/db_schema.xml:10-20]().
- **Order**: Permanent record of a transaction, managing states from `new` to `complete` [app/code/Magento/Sales/Model/Order.php:87-101]().

---

## Entity-Attribute-Value (EAV) Pattern

Magento uses the EAV pattern for flexible attribute management of Products, Categories, and Customers. This allows the system to support thousands of custom attributes without changing the database schema.

| Table Type | Example Table | Description |
|------------|---------------|-------------|
| **Entity** | `catalog_product_entity` | Main table containing static attributes (ID, SKU, Type) [app/code/Magento/Catalog/etc/db_schema.xml:10-15](). |
| **Attribute** | `eav_attribute` | Definitions of all attributes (Name, Type, Backend Model). |
| **Value (Int)** | `catalog_product_entity_int` | Stores integer values for specific attributes [app/code/Magento/Catalog/etc/db_schema.xml:106-115](). |
| **Value (Decimal)** | `catalog_product_entity_decimal` | Stores prices and weights [app/code/Magento/Catalog/etc/db_schema.xml:70-81](). |
| **Value (Varchar)** | `catalog_product_entity_varchar` | Stores names and short descriptions. |

The `AbstractEntity` class handles the complex logic of loading and saving these distributed values [app/code/Magento/Eav/Model/Entity/AbstractEntity.php:38-42]().

Sources: [app/code/Magento/Catalog/etc/db_schema.xml:10-115](), [app/code/Magento/Eav/Model/Entity/AbstractEntity.php:63-90]()

---

## Domain Lifecycle Summaries

### Product Catalog
The Catalog domain manages the storage and retrieval of product data. It supports various product types (Simple, Configurable, etc.) through a type instance pattern [app/code/Magento/Catalog/Model/Product.php:98-102](). Resource models handle the mapping of EAV data into usable objects [app/code/Magento/Catalog/Model/ResourceModel/Product.php:30]().
For details, see [Product Catalog Domain Model](#3.1).

### Quote and Cart
A `Quote` is the domain representation of a shopping cart. It persists the selection of products, applied discounts (Sales Rules), and estimated shipping/tax totals. The `quote` table stores high-level cart data [app/code/Magento/Quote/etc/db_schema.xml:10](), while `quote_item` tracks individual product selections.
For details, see [Quote and Cart Management](#3.3).

### Order Processing
The Sales domain manages the transition from a `Quote` to a `sales_order` [app/code/Magento/Sales/etc/db_schema.xml:10](). The `State` handler is responsible for automatically adjusting the order's status (e.g., from `PROCESSING` to `COMPLETE`) based on whether items have been fully shipped and invoiced [app/code/Magento/Sales/Model/ResourceModel/Order/Handler/State.php:25-54]().
For details, see [Order Management and Processing](#3.4).

### Customer Management
The Customer domain handles identity and profile management. It includes logic for account creation, group-based pricing, and address books. Like products, customers are EAV-based entities allowing for custom profile fields.
For details, see [Customer Account Management](#3.5).

---

## Key Domain Logic Components

| Component | Role | File Reference |
|-----------|------|----------------|
| `Product` | Main catalog entity | [app/code/Magento/Catalog/Model/Product.php:44]() |
| `Category` | Hierarchy management | [app/code/Magento/Catalog/Model/Category.php:42]() |
| `Order` | Sales transaction record | [app/code/Magento/Sales/Model/Order.php:82]() |
| `Order\Handler\State` | Order state transitions | [app/code/Magento/Sales/Model/ResourceModel/Order/Handler/State.php:17]() |
| `AbstractEntity` | EAV persistence logic | [app/code/Magento/Eav/Model/Entity/AbstractEntity.php:38]() |

Sources: [app/code/Magento/Catalog/Model/Product.php:44](), [app/code/Magento/Sales/Model/Order.php:82](), [app/code/Magento/Sales/Model/ResourceModel/Order/Handler/State.php:17](), [app/code/Magento/Eav/Model/Entity/AbstractEntity.php:38]()

---

