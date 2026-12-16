<!-- source: DeepWiki mcp.deepwiki.com · repo nopSolutions/nopCommerce · page 4 Public Store Frontend · fetched 2026-11-17 -->

# Public Store Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs](src/Libraries/Nop.Core/Domain/Common/AdminAreaSettings.cs)
- [src/Libraries/Nop.Data/NopDataSettingsDefaults.cs](src/Libraries/Nop.Data/NopDataSettingsDefaults.cs)
- [src/Libraries/Nop.Services/Installation/InstallRequiredData.cs](src/Libraries/Nop.Services/Installation/InstallRequiredData.cs)
- [src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/IOrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/IShoppingCartService.cs](src/Libraries/Nop.Services/Orders/IShoppingCartService.cs)
- [src/Libraries/Nop.Services/Orders/OrderProcessingService.cs](src/Libraries/Nop.Services/Orders/OrderProcessingService.cs)
- [src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs](src/Libraries/Nop.Services/Orders/OrderTotalCalculationService.cs)
- [src/Libraries/Nop.Services/Orders/ShoppingCartService.cs](src/Libraries/Nop.Services/Orders/ShoppingCartService.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo490/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/LocalizationMigration.cs)
- [src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs](src/Presentation/Nop.Web.Framework/Migrations/UpgradeTo500/SettingMigration.cs)
- [src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs](src/Presentation/Nop.Web.Framework/TagHelpers/Admin/NopNestedSettingTagHelper.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs](src/Presentation/Nop.Web/Areas/Admin/Models/Settings/AppSettingsModel.cs)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/AppSettings.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Setting/_GeneralCommon.Sitemap.cshtml)
- [src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml](src/Presentation/Nop.Web/Areas/Admin/Views/Shared/EditorTemplates/RichEditor.cshtml)
- [src/Presentation/Nop.Web/Controllers/BlogController.cs](src/Presentation/Nop.Web/Controllers/BlogController.cs)
- [src/Presentation/Nop.Web/Controllers/CatalogController.cs](src/Presentation/Nop.Web/Controllers/CatalogController.cs)
- [src/Presentation/Nop.Web/Controllers/CheckoutController.cs](src/Presentation/Nop.Web/Controllers/CheckoutController.cs)
- [src/Presentation/Nop.Web/Controllers/CommonController.cs](src/Presentation/Nop.Web/Controllers/CommonController.cs)
- [src/Presentation/Nop.Web/Controllers/CustomerController.cs](src/Presentation/Nop.Web/Controllers/CustomerController.cs)
- [src/Presentation/Nop.Web/Controllers/ProductController.cs](src/Presentation/Nop.Web/Controllers/ProductController.cs)
- [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs](src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs)
- [src/Presentation/Nop.Web/Controllers/TopicController.cs](src/Presentation/Nop.Web/Controllers/TopicController.cs)
- [src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs](src/Presentation/Nop.Web/Factories/CatalogModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/CheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs](src/Presentation/Nop.Web/Factories/ICheckoutModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs](src/Presentation/Nop.Web/Factories/ProductModelFactory.cs)
- [src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs](src/Presentation/Nop.Web/Factories/ShoppingCartModelFactory.cs)
- [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs](src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs)
- [src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs](src/Presentation/Nop.Web/Models/Checkout/OnePageCheckoutModel.cs)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css)
- [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css](src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css)
- [src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml](src/Presentation/Nop.Web/Views/Product/_ProductAttributes.cshtml)

</details>



The Public Store Frontend represents the customer-facing interface of the nopCommerce e-commerce platform. This system handles all public website functionality including product browsing, catalog navigation, search capabilities, content management (blog/news), and user interactions. It implements a Model-View-Controller (MVC) architecture with sophisticated model factories for data preparation and a flexible theme system for content presentation.

For catalog-specific functionality like product and category management, see [Catalog and Product Display](#4.1). For shopping cart and checkout functionality, see [Shopping Cart and Checkout Process](#4.2). For customer registration and account management, see [Customer Account Management](#4.3).

## Architecture Overview

The Public Store Frontend follows a layered architecture where controllers handle HTTP requests, model factories prepare data for presentation, and Razor views render the final HTML output. The system heavily utilizes caching, localization, and a plugin-based widget system for extensibility.

### Frontend System Architecture

```mermaid
graph TB
    subgraph "HTTP Request Processing"
        Request[/"HTTP Request"/]
        Controller["BasePublicController<br/>CatalogController, ProductController"]
    end
    
    subgraph "Model Preparation Layer"
        ProductModelFactory["ProductModelFactory<br/>Product Data Preparation"]
        CatalogModelFactory["CatalogModelFactory<br/>Category & Search Preparation"] 
        ShoppingCartModelFactory["ShoppingCartModelFactory<br/>Cart & Wishlist Preparation"]
        CommonModelFactory["CommonModelFactory<br/>Shared Components"]
    end
    
    subgraph "Business Services Integration"
        ProductService["IProductService<br/>Product Data"]
        CategoryService["ICategoryService<br/>Category Hierarchy"]
        PriceCalculationService["IPriceCalculationService<br/>Pricing Logic"]
        LocalizationService["ILocalizationService<br/>Multi-language Support"]
    end
    
    subgraph "View Rendering System"
        DefaultClean["DefaultClean Theme<br/>CSS & Assets"]
        RazorViews["Razor Views<br/>.cshtml Templates"]
        PartialViews["Partial Views<br/>_ProductBox, _CheckoutAttributes"]
    end
    
    subgraph "Caching & Optimization"
        StaticCacheManager["IStaticCacheManager<br/>Performance Caching"]
        ModelCache["ModelCacheEventConsumer<br/>Cache Invalidation"]
    end
    
    Request --> Controller
    Controller --> ProductModelFactory
    Controller --> CatalogModelFactory
    Controller --> ShoppingCartModelFactory
    
    ProductModelFactory --> ProductService
    ProductModelFactory --> PriceCalculationService
    CatalogModelFactory --> CategoryService
    ProductModelFactory --> LocalizationService
    
    ProductModelFactory --> StaticCacheManager
    ModelCache --> StaticCacheManager
    
    Controller --> RazorViews
    RazorViews --> DefaultClean
    RazorViews --> PartialViews
    
    classDef request fill:#e3f2fd
    classDef model fill:#f3e5f5
    classDef business fill:#e8f5e8
    classDef view fill:#fff3e0
    classDef cache fill:#fce4ec
    
    class Request,Controller request
    class ProductModelFactory,CatalogModelFactory,ShoppingCartModelFactory,CommonModelFactory model
    class ProductService,CategoryService,PriceCalculationService,LocalizationService business
    class DefaultClean,RazorViews,PartialViews view
    class StaticCacheManager,ModelCache cache
```

**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:28-56](), [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs:42-90](), [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:22-88]()

### Request Processing Flow

The frontend controllers utilize `IWorkContext` and `IStoreContext` to ensure the correct language, currency, and store-specific data are served to the customer.

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant Controller as "ProductController"
    participant ModelFactory as "ProductModelFactory"
    participant Service as "ProductService"
    participant Cache as "IStaticCacheManager"
    participant View as "Razor View"
    
    Browser->>Controller: "GET /product-url"
    Controller->>Service: "GetProductByIdAsync(id)"
    Service-->>Controller: "Product Entity"
    
    Controller->>ModelFactory: "PrepareProductDetailsModelAsync(product)"
    ModelFactory->>Cache: "GetOrDefaultAsync(cacheKey)"
    alt Cache Miss
        ModelFactory->>ModelFactory: "Map Entity to ProductDetailsModel"
        ModelFactory->>Cache: "SetAsync(cacheKey, model)"
    end
    ModelFactory-->>Controller: "ProductDetailsModel"
    
    Controller->>View: "Return View(template, model)"
    View-->>Browser: "HTML Response"
```

**Sources:** [src/Presentation/Nop.Web/Controllers/ProductController.cs:129-170](), [src/Presentation/Nop.Web/Factories/ProductModelFactory.cs:371-450]()

## Core Frontend Controllers

The public interface is driven by several key controllers that inherit from `BasePublicController`. These controllers coordinate between the service layer and the view models.

| Controller | Responsibility | Key Actions |
|------------|----------------|-------------|
| `CatalogController` | Catalog navigation and search | `Category`, `Manufacturer`, `Search`, `GetCategoryProducts` |
| `ProductController` | Product details and reviews | `ProductDetails`, `ProductReviews`, `EstimateShipping` |
| `ShoppingCartController` | Cart and Wishlist management | `Cart`, `Wishlist`, `AddProductToCart_Details` |
| `CheckoutController` | Order placement workflow | `OnePageCheckout`, `BillingAddress`, `ConfirmOrder` |
| `CustomerController` | Account and profile management | `Login`, `Register`, `Info`, `Addresses` |
| `CommonController` | Shared site features | `SetLanguage`, `SetCurrency`, `ContactUs`, `Sitemap` |

**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:117-151](), [src/Presentation/Nop.Web/Controllers/ProductController.cs:129-160](), [src/Presentation/Nop.Web/Controllers/ShoppingCartController.cs:46-86](), [src/Presentation/Nop.Web/Controllers/CommonController.cs:112-177]()

## Theme and Styling: DefaultClean

The default frontend appearance is defined by the `DefaultClean` theme. It utilizes a CSS architecture that supports both Left-to-Right (LTR) and Right-to-Left (RTL) layouts.

*   **Global Styles:** Defined in `styles.css`, providing a reset and core variables for colors like `--accent-blue-color` and `--gray-color`. [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css:2-9]()
*   **Responsive Design:** The layout uses a `master-wrapper-content` container with a fluid width (90%). [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.css:162-167]()
*   **RTL Support:** `styles.rtl.css` overrides specific properties (e.g., `direction: rtl`) to support languages like Arabic or Hebrew. [src/Presentation/Nop.Web/Themes/DefaultClean/Content/css/styles.rtl.css:115-116]()

## Performance and Caching

Frontend performance is heavily optimized through the `IStaticCacheManager`. Presentation models are cached to reduce database load and CPU cycles spent on model mapping.

*   **Model Caching:** Models for manufacturers, categories, and products are cached with specific keys. [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:145-155]()
*   **Cache Invalidation:** The `ModelCacheEventConsumer` listens for entity changes (Inserted, Updated, Deleted) to clear relevant cache prefixes, ensuring customers see up-to-date information. [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:22-86]()

**Sources:** [src/Presentation/Nop.Web/Infrastructure/Cache/ModelCacheEventConsumer.cs:142-155]()

## Child Pages

The following pages provide deeper technical dives into specific frontend subsystems:

*   **[Catalog and Product Display](#4.1)**: Details on `CatalogModelFactory`, `ProductModelFactory`, product attributes, and the product box component.
*   **[Shopping Cart and Checkout Process](#4.2)**: Covers the `ShoppingCartService` logic, the `OnePageCheckout` workflow, and `OrderProcessingService`.
*   **[Customer Account Management](#4.3)**: Details on `CustomerController`, registration workflows, and profile management.

**Sources:** [src/Presentation/Nop.Web/Controllers/CatalogController.cs:28-34](), [src/Presentation/Nop.Web/Controllers/CheckoutController.cs:33-64](), [src/Presentation/Nop.Web/Controllers/CustomerController.cs:46-94]()

---

